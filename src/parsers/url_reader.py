"""
Fetch a job description from a web link.

Works with normal job pages (LinkedIn, Seek, Greenhouse, Lever, company
career pages and so on) and with links that point straight to a PDF.

Some sites block automated access or only load the job with JavaScript.
For those we show a clear message asking the user to paste the text instead.
"""

import ipaddress
import json
import socket
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

from src.core.models import DocumentText, InputError
from src.utils.file_handler import decode_text, read_pdf
from src.utils.text_cleaner import clean_text, count_words

TIMEOUT_SECONDS = 15
MAX_DOWNLOAD_BYTES = 5 * 1024 * 1024
MAX_REDIRECTS = 5
MIN_JOB_WORDS = 40
MAX_JOB_WORDS = 4000

REQUEST_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/pdf;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-AU,en;q=0.9",
}

PASTE_INSTEAD = "Open the page, copy the job description and paste it into the “Paste text” tab instead."

BLOCKED_MESSAGE = (
    "We couldn't read a job description from that page. Some sites (such as Indeed, "
    "Glassdoor and Workday portals) block automated access or load the job with "
    "JavaScript. " + PASTE_INSTEAD
)

# Page sections that hold the job description on popular job sites.
JOB_CONTAINER_SELECTORS = [
    ".show-more-less-html__markup",          # LinkedIn
    ".description__text",                    # LinkedIn
    "[data-automation='jobAdDetails']",      # Seek
    "#jobDescriptionText",                   # Indeed
    ".job__description",                     # Greenhouse
    "#content .content-intro",               # Greenhouse (older pages)
    "[data-qa='job-description']",           # Lever
    ".posting-page",                         # Lever
    "[data-ui='job-description']",           # Workable
    "[itemprop='description']",              # schema.org markup
    "#job-description",
    ".job-description",
    "#jobDescription",
    ".jobDescription",
    "[class*='job-description']",
    "[class*='jobDescription']",
    "[id*='job-description']",
]

# Parts of a page that are never part of the job description.
NOISE_TAGS = ["script", "style", "noscript", "svg", "nav", "header", "footer", "aside", "form", "iframe", "button"]


# ----------------------------------------------------------------------
# URL checks
# ----------------------------------------------------------------------

def normalise_url(url):
    """Add https:// if missing and check the link looks valid."""
    url = (url or "").strip()
    if not url:
        raise InputError("Please paste a link to the job posting.")

    if "://" not in url:
        url = "https://" + url

    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise InputError("That doesn't look like a web link. It should start with https://")

    return url


def check_url_is_public(url):
    """
    Make sure the link points to the public internet.

    This stops the app from being used to reach private or internal
    addresses once it's deployed.
    """
    host = urlparse(url).hostname

    try:
        addresses = socket.getaddrinfo(host, None)
    except socket.gaierror:
        raise InputError(f"Couldn't find the website “{host}”. Check the link for typos.")

    for address in addresses:
        ip_text = str(address[4][0]).split("%")[0]     # drop IPv6 zone ids like "%eth0"
        ip = ipaddress.ip_address(ip_text)
        if not ip.is_global:
            raise InputError("That link points to a private or local address, which isn't allowed.")


# ----------------------------------------------------------------------
# Downloading
# ----------------------------------------------------------------------

def download(url):
    """
    Download a page, following redirects safely.

    Returns (final_url, content_type, content_bytes).
    """
    session = requests.Session()
    current_url = url

    try:
        for _ in range(MAX_REDIRECTS + 1):
            check_url_is_public(current_url)
            response = session.get(
                current_url,
                headers=REQUEST_HEADERS,
                timeout=TIMEOUT_SECONDS,
                allow_redirects=False,
                stream=True,
            )

            if response.status_code in (301, 302, 303, 307, 308) and "Location" in response.headers:
                current_url = urljoin(current_url, response.headers["Location"])
                response.close()
                continue
            break
        else:
            raise InputError("That link redirects too many times. " + PASTE_INSTEAD)

        check_status(response.status_code)

        content = b""
        for chunk in response.iter_content(chunk_size=65536):
            content += chunk
            if len(content) > MAX_DOWNLOAD_BYTES:
                raise InputError("That page is too large to read. " + PASTE_INSTEAD)

        content_type = response.headers.get("Content-Type", "").lower()
        response.close()
        return current_url, content_type, content

    except requests.exceptions.Timeout:
        raise InputError("The website took too long to respond. " + PASTE_INSTEAD)
    except requests.exceptions.SSLError:
        raise InputError("The website's security certificate couldn't be verified. " + PASTE_INSTEAD)
    except requests.exceptions.RequestException:
        raise InputError("Couldn't connect to that website. " + PASTE_INSTEAD)


def check_status(status_code):
    """Turn HTTP error codes into friendly messages."""
    if status_code < 400:
        return
    if status_code in (404, 410):
        raise InputError("That page wasn't found. The job may have closed, or the link may be wrong.")
    if status_code in (401, 403, 429, 999):
        raise InputError(BLOCKED_MESSAGE)
    raise InputError(f"The website returned an error (HTTP {status_code}). " + PASTE_INSTEAD)


# ----------------------------------------------------------------------
# Pulling the job description out of a web page
# ----------------------------------------------------------------------

BLOCK_TAGS = ["p", "div", "section", "article", "ul", "ol", "table", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "hr"]


def html_to_text(html):
    """Turn an HTML snippet into readable text, keeping paragraphs and bullets."""
    soup = BeautifulSoup(html, "html.parser")

    for tag in soup.find_all("br"):
        tag.replace_with("\n")
    for tag in soup.find_all("li"):
        tag.insert_before("\n• ")
        tag.insert_after("\n")
    for tag in soup.find_all(BLOCK_TAGS):
        tag.insert_before("\n")
        tag.insert_after("\n")

    return clean_text(soup.get_text())


def _find_job_postings(data):
    """Find every schema.org JobPosting object inside parsed JSON-LD."""
    found = []

    if isinstance(data, list):
        for item in data:
            found.extend(_find_job_postings(item))

    elif isinstance(data, dict):
        item_type = data.get("@type", "")
        types = item_type if isinstance(item_type, list) else [item_type]
        if "JobPosting" in types:
            found.append(data)
        if "@graph" in data:
            found.extend(_find_job_postings(data["@graph"]))

    return found


def extract_from_json_ld(soup):
    """
    Many job sites include the job in a hidden JSON block (schema.org
    JobPosting) for Google. It's the cleanest source when it's there.
    """
    for script in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(script.string or "")
        except (json.JSONDecodeError, TypeError):
            continue

        for posting in _find_job_postings(data):
            header_lines = []

            title = posting.get("title")
            if isinstance(title, str):
                header_lines.append(title.strip())

            company = posting.get("hiringOrganization")
            if isinstance(company, dict) and isinstance(company.get("name"), str):
                header_lines.append(company["name"].strip())

            parts = ["\n".join(header_lines)]
            for field_name in ["description", "responsibilities", "qualifications", "skills", "experienceRequirements"]:
                value = posting.get(field_name)
                if isinstance(value, str) and value.strip():
                    parts.append(html_to_text(value))

            text = clean_text("\n\n".join(parts))
            if count_words(text) >= MIN_JOB_WORDS:
                return text

    return ""


def extract_from_known_containers(soup):
    """Look for the job description section used by popular job sites."""
    for selector in JOB_CONTAINER_SELECTORS:
        element = soup.select_one(selector)
        if element is None:
            continue
        text = html_to_text(str(element))
        if count_words(text) >= MIN_JOB_WORDS:
            return text
    return ""


def extract_main_text(soup):
    """Fallback: the readable text of the page's main area."""
    for tag_name in NOISE_TAGS:
        for tag in soup.find_all(tag_name):
            tag.decompose()

    main = soup.find("main") or soup.find("article") or soup.find(attrs={"role": "main"}) or soup.body
    if main is None:
        return ""
    return html_to_text(str(main))


def extract_job_text_from_html(html):
    """Pull the job description out of a web page's HTML."""
    soup = BeautifulSoup(html, "html.parser")

    text = extract_from_json_ld(soup)
    if not text:
        text = extract_from_known_containers(soup)
    if not text:
        text = extract_main_text(soup)

    return text


def looks_blocked(text):
    """Detect sign-in walls and 'please enable JavaScript' pages."""
    lowered = text.lower()
    warning_signs = [
        "enable javascript",
        "javascript is disabled",
        "verify you are human",
        "are you a robot",
        "access denied",
        "sign in to view",
    ]
    if count_words(text) > 300:
        return False
    for sign in warning_signs:
        if sign in lowered:
            return True
    return False


def keep_first_words(text, max_words):
    """Limit very long pages to the first max_words words."""
    words_seen = 0
    kept_lines = []
    for line in text.split("\n"):
        words_in_line = len(line.split())
        if words_seen + words_in_line > max_words:
            break
        kept_lines.append(line)
        words_seen += words_in_line
    return "\n".join(kept_lines)


# ----------------------------------------------------------------------
# Main entry point
# ----------------------------------------------------------------------

def fetch_job_description(url):
    """
    Download a job posting and return its text as a DocumentText.

    Raises InputError with a helpful message when the page can't be read.
    """
    url = normalise_url(url)
    final_url, content_type, content = download(url)

    is_pdf = "application/pdf" in content_type or content[:5] == b"%PDF-"

    if is_pdf:
        document = read_pdf(content, file_name=final_url)
        text = document.text
    elif "text/plain" in content_type:
        text = clean_text(decode_text(content))
    else:
        text = extract_job_text_from_html(decode_text(content))

    if count_words(text) < MIN_JOB_WORDS or looks_blocked(text):
        raise InputError(BLOCKED_MESSAGE)

    text = keep_first_words(text, MAX_JOB_WORDS)
    return DocumentText(text=text, links=[], source=final_url)
