"""
Talk to Google Gemini, with retries and backup models.

Why the old version often said "high demand":
- Gemini returns 503 ("model overloaded") when Google's servers are busy,
  and 429 when the free-tier quota for a model runs out.
- The old code retried the same model 3 times and then gave up, and it showed
  the "high demand" message for *every* error, even a missing API key.

What this version does:
- Retries a busy model with a short, growing wait.
- If a model is still busy, out of quota or unavailable, it moves on to the
  next model in the list (each model has its own quota).
- If a model doesn't reply in time (it's overloaded), it moves straight on
  to the next model instead of waiting again.
- Stops straight away for problems retrying can't fix (like a wrong API key)
  and explains the real reason.
- Every request gets a time limit, and all requests together share a total
  time limit, so the app never hangs.
"""

import json
import time

import httpx
from google import genai
from google.genai import errors, types

from src.config import DEFAULT_GEMINI_MODELS, GEMINI_TIMEOUT_SECONDS, GEMINI_TOTAL_SECONDS

ATTEMPTS_PER_MODEL = 2
FIRST_RETRY_WAIT_SECONDS = 2
MIN_SECONDS_FOR_A_TRY = 5     # don't start a request with less time than this left


class GeminiError(Exception):
    """Gemini couldn't produce feedback. `message` is safe to show the user."""

    def __init__(self, message, reason):
        super().__init__(message)
        self.message = message
        self.reason = reason    # "no_key", "invalid_key", "busy", "quota", "network", "bad_response"


def classify_error(error):
    """
    Sort a Gemini API error into one of:
    "invalid_key", "quota", "timeout", "busy", "model_unavailable" or "bad_request".
    """
    code = getattr(error, "code", None) or 0
    text = f"{getattr(error, 'status', '')} {getattr(error, 'message', '')}".lower()

    if "api key" in text or "api_key" in text or code in (401, 403):
        return "invalid_key"
    if code == 429 or "resource_exhausted" in text or "quota" in text:
        return "quota"
    # 504 DEADLINE_EXCEEDED: Gemini couldn't answer within our time limit.
    if code == 504 or "deadline" in text:
        return "timeout"
    if code in (500, 502, 503) or "unavailable" in text or "overloaded" in text:
        return "busy"
    if code == 404 or "not found" in text:
        return "model_unavailable"
    return "bad_request"


def _wait_time(attempt):
    """2s, then 4s, then 8s ..."""
    return FIRST_RETRY_WAIT_SECONDS * (2 ** (attempt - 1))


class GeminiClient:
    """Small wrapper around the google-genai client."""

    def __init__(
        self,
        api_key,
        models=None,
        client=None,
        sleep=time.sleep,
        clock=time.monotonic,
        timeout_seconds=GEMINI_TIMEOUT_SECONDS,
        total_seconds=GEMINI_TOTAL_SECONDS,
        log=None,
    ):
        if not api_key:
            raise GeminiError("No Gemini API key is set.", "no_key")

        self.models = list(models or DEFAULT_GEMINI_MODELS)
        self.sleep = sleep
        self.clock = clock
        self.timeout_seconds = timeout_seconds
        self.total_seconds = total_seconds
        self.log = log or (lambda message: None)

        # What happened on each try, e.g. ("gemini-3.8-flash", "timeout", "no reply within 30s").
        # Handy for debugging; scripts/check_gemini.py prints it.
        self.attempts = []

        if client is None:
            client = genai.Client(api_key=api_key)
        self.client = client

    def _request(self, model, system_instruction, prompt, schema, timeout_seconds):
        """Send one request and return the reply as a dict."""
        config = types.GenerateContentConfig(
            system_instruction=system_instruction,
            response_mime_type="application/json",
            response_schema=schema,
            # The SDK expects milliseconds.
            http_options=types.HttpOptions(timeout=int(timeout_seconds * 1000)),
        )
        response = self.client.models.generate_content(model=model, contents=prompt, config=config)

        parsed = getattr(response, "parsed", None)
        if parsed is not None:
            if hasattr(parsed, "model_dump"):
                return parsed.model_dump()
            if isinstance(parsed, dict):
                return schema.model_validate(parsed).model_dump()

        text = getattr(response, "text", None) or ""
        if not text.strip():
            raise ValueError("Gemini returned an empty reply.")
        return schema.model_validate(json.loads(text)).model_dump()

    def generate_json(self, system_instruction, prompt, schema):
        """
        Ask Gemini for JSON that matches `schema` (a pydantic model).

        Returns (reply_as_dict, model_name). Raises GeminiError if every
        model fails.
        """
        start_time = self.clock()
        problems = []

        for model in self.models:
            for attempt in range(1, ATTEMPTS_PER_MODEL + 1):
                seconds_left = self.total_seconds - (self.clock() - start_time)
                if seconds_left < MIN_SECONDS_FOR_A_TRY:
                    raise self._final_error(problems, timed_out=True)

                # Never let one request run past the total time limit.
                timeout = min(self.timeout_seconds, seconds_left)
                self.log(f"Trying {model} (attempt {attempt}, waiting up to {timeout:.0f}s)...")

                try:
                    reply = self._request(model, system_instruction, prompt, schema, timeout)
                    self.attempts.append((model, "ok", ""))
                    return reply, model

                except errors.APIError as error:
                    kind = classify_error(error)
                    problems.append(kind)
                    self.attempts.append((model, kind, f"{error.code} {error.status}: {error.message}"))

                    if kind == "invalid_key":
                        raise GeminiError(
                            "Gemini rejected the API key. Check that the key is correct "
                            "and that the Gemini API is enabled for it.",
                            "invalid_key",
                        )

                    # A quick "busy" reply is worth one more try after a short wait.
                    if kind == "busy" and attempt < ATTEMPTS_PER_MODEL:
                        self.sleep(_wait_time(attempt))
                        continue

                    # Too slow, out of quota, still busy, missing or request not
                    # supported: try the next model.
                    break

                except (ValueError, TypeError) as error:
                    # Reply wasn't valid JSON for our schema.
                    problems.append("bad_response")
                    self.attempts.append((model, "bad_response", str(error)[:200]))
                    break

                except (httpx.TimeoutException, TimeoutError):
                    # No reply in time: the model is overloaded. Waiting again
                    # would just waste time, so go straight to the next model.
                    problems.append("timeout")
                    self.attempts.append((model, "timeout", f"no reply within {timeout:.0f}s"))
                    break

                except (httpx.HTTPError, ConnectionError, OSError) as error:
                    # Other network problems, such as a dropped connection.
                    problems.append("network")
                    self.attempts.append((model, "network", str(error)[:200]))
                    if attempt < ATTEMPTS_PER_MODEL:
                        self.sleep(_wait_time(attempt))
                        continue
                    break

        raise self._final_error(problems)

    def _final_error(self, problems, timed_out=False):
        """Explain the most likely reason every attempt failed."""
        if "quota" in problems and "busy" not in problems and "timeout" not in problems:
            return GeminiError(
                "The Gemini API quota for this key has been used up for now. "
                "Free-tier limits reset over time (daily limits reset at midnight Pacific time).",
                "quota",
            )
        if "busy" in problems or "timeout" in problems or timed_out:
            return GeminiError(
                "Gemini's servers are busy or slow to reply right now. This is temporary "
                "on Google's side, so try again in a minute.",
                "busy",
            )
        if "network" in problems:
            return GeminiError("Couldn't reach Gemini. Check your internet connection and try again.", "network")
        if "model_unavailable" in problems and len(set(problems)) == 1:
            return GeminiError(
                "None of the configured Gemini models are available to this API key. "
                "Check the GEMINI_MODELS setting.",
                "model_unavailable",
            )
        return GeminiError("Gemini didn't return usable feedback this time. Please try again.", "bad_response")
