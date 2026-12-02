<div align="center">

<img src="static/logo.svg" width="56" alt="CareerAI logo">

# CareerAI

**See how well your resume fits a job, and what to change before you apply.**

[**Try the live app**](https://careerai-fitcheck.streamlit.app)

[![Tests](https://github.com/Tejashwita-18/CareerAI/actions/workflows/tests.yml/badge.svg)](https://github.com/Tejashwita-18/CareerAI/actions/workflows/tests.yml)
![Python 3.13](https://img.shields.io/badge/python-3.13-blue)
![Streamlit](https://img.shields.io/badge/built%20with-Streamlit-ff4b4b)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

</div>

![CareerAI home page](assets/screenshots/home.png)

## What it does

You add your resume and a job ad. CareerAI then:

- **Reads the job ad from wherever it lives.** Paste the text, upload a PDF, Word or text file, or paste a link to the posting (LinkedIn, Seek, Greenhouse, Lever, most company career pages, or a direct PDF link).
- **Finds the skills the job asks for** and splits them into *required* and *nice to have*, based on the ad's own headings ("Requirements", "Nice to have", "Desirable" and so on).
- **Checks which of those skills your resume shows**, using whole-word matching across 160+ skills and their common spellings ("Power BI", "PowerBI", "Power-BI").
- **Scores your resume for ATS readiness** (contact details, LinkedIn, standard sections, length, and whether you use numbers to show results).
- **Shows everything on one dashboard:** score cards (match score, must-haves, nice-to-haves, ATS score), a chart of the job's skills by area, an ATS breakdown chart, the summary and next steps, and a details panel with the full skills table, bullet rewrites, a learning plan and the job ad.
- **Highlights the skills in the job ad itself:** green for skills on your resume, red for missing must-haves and amber for missing nice-to-haves.
- **Writes personalised feedback with Google Gemini:** strengths, gaps, rewritten resume bullets, keywords to add and what to learn next.
- **Lets you download a report** of everything as a Markdown file.

You add your files in the side panel. It has a Light/Dark switch at the top (your choice is remembered), works on desktop and mobile, and has a **Try with a sample resume** button so anyone can see it in action without uploading anything.

| Results | Results (dark mode) |
|---|---|
| ![Results with skill match and ATS scores](assets/screenshots/results.png) | ![Results in dark mode](assets/screenshots/results-dark.png) |

## How the match score works

Required skills count fully and nice-to-have skills count half:

```
score = (required found + 0.5 × nice-to-have found)
        ÷ (required total + 0.5 × nice-to-have total) × 100
```

For the sample resume, 7 of 10 required skills and 1 of 4 nice-to-have skills are found:

```
(7 + 0.5 × 1) ÷ (10 + 0.5 × 4) = 7.5 ÷ 12 = 62.5%  →  63%
```

Scores are rounded half up (62.5 becomes 63, not 62 as Python's `round()` would give).

A few rules keep the score fair:

- **Related skills count.** If your resume mentions MySQL, you're credited with SQL; Tableau counts as data visualisation.
- **"Either/or" skills only need one.** If the ad says "Power BI or Tableau" and you have Tableau, Power BI isn't counted against you, unless the ad also asks for Power BI somewhere else.
- **Perks aren't requirements.** Skills mentioned under "What we offer", "Benefits" or "About us" are ignored.

## Tech stack

| Part | Tools |
|---|---|
| App | Python 3.13, Streamlit |
| AI feedback | Google Gemini (`google-genai`) with structured JSON output |
| Reading files | pdfplumber, pypdfium2, python-docx |
| Reading web pages | requests, Beautiful Soup |
| Testing | pytest, GitHub Actions |

## Run it on your computer

**1. Get the code**

```bash
git clone https://github.com/Tejashwita-18/CareerAI.git
cd CareerAI
```

**2. Create a virtual environment and install the packages**

Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**3. Add your Gemini API key (optional but recommended)**

Get a free key from [Google AI Studio](https://aistudio.google.com/apikey), then copy `.env.example` to `.env` and paste your key in:

```env
GEMINI_API_KEY=your-key-here
```

Without a key, the app still works: you get the skill match, ATS check and built-in feedback, just not the AI-written parts.

**4. Start the app**

```bash
streamlit run app.py
```

To check that your key works, see which models it can use and what happened on each try, run `python scripts/check_gemini.py`.

## Why Gemini sometimes says it's busy, and how the app handles it

Gemini has three kinds of temporary problems:

- **503 (model overloaded):** Google's servers are busy. This happens to everyone, even on paid plans.
- **Too slow to reply:** an overloaded model sometimes doesn't answer in time. Gemini then returns **504 (DEADLINE_EXCEEDED)**, or no reply arrives at all.
- **429 (quota used up):** the free tier has per-minute and per-day limits for each model.

CareerAI handles all three:

1. A model that returns 503 is retried once after a short wait.
2. A model that's too slow (504, or no reply within 30 seconds) or out of quota is skipped straight away, with no second try, and the app moves on to the next model in the list: `gemini-3.6-flash`, then `gemini-3.8-flash`, `gemini-3.5-flash-lite` and `gemini-3.1-flash-lite`.
3. All tries together are capped at 75 seconds, so the app never hangs.
4. Problems retrying can't fix, like a wrong API key, stop straight away with a clear message.
5. If every model fails, you still get CareerAI's built-in feedback, with a note explaining the real reason.
6. Successful replies are cached, so checking the same resume and job twice doesn't use your quota again.

`gemini-3.6-flash` goes first because it answered reliably in testing, while `gemini-3.8-flash` often timed out on the free tier. You can change the order with the `GEMINI_MODELS` setting (see `.env.example`).

To see exactly what happens, run `python scripts/check_gemini.py`. It shows each try as it happens and ends with a summary like this:

```text
  Trying gemini-3.6-flash (attempt 1, waiting up to 30s)...

Worked with gemini-3.6-flash: Hello to you my friend

What happened on each try:
  - gemini-3.6-flash: ok
```

## Deploy it for free (Streamlit Community Cloud)

1. Push this project to your GitHub account.
2. Go to [share.streamlit.io](https://share.streamlit.io), sign in with GitHub and select **Create app**.
3. Choose this repository, the `main` branch and `app.py` as the main file. Under **Advanced settings**, pick Python 3.13.
4. In **Secrets**, add your key (see `.streamlit/secrets.toml.example`):

   ```toml
   GEMINI_API_KEY = "your-key-here"
   ```

5. Choose a custom address (for example `careerai-fitcheck.streamlit.app`) and select **Deploy**.

Then update the "Try the live app" link at the top of this README with your app's address.

## Run the tests

```bash
pip install -r requirements-dev.txt
pytest
```

The tests don't need an internet connection or an API key. Gemini and web requests are replaced with fakes, so the tests check the retry and fallback logic without calling the real services. One test runs the real Gemini library against a small local fake server where one model never replies, to check that the app gives up on it in time and moves to the next model.

GitHub runs the same tests on every push (see the badge at the top).

## Project structure

```text
CareerAI/
├── app.py                     # Streamlit entry point
├── requirements.txt           # packages the app needs
├── requirements-dev.txt       # extra packages for tests
├── pytest.ini                 # test settings
├── .env.example               # template for your local API key
├── .github/workflows/
│   └── tests.yml              # runs the tests on GitHub
├── .streamlit/
│   ├── config.toml            # theme, fonts and upload limit
│   └── secrets.toml.example   # template for deployment secrets
├── assets/
│   ├── samples/               # fictional sample resume and job ad
│   └── screenshots/
├── scripts/
│   ├── check_gemini.py        # test your API key and models
│   └── make_sample_resume.py  # rebuild the sample resume PDF
├── static/                    # logo, favicon and self-hosted fonts
├── src/
│   ├── config.py              # settings in one place
│   ├── ai/                    # Gemini client, prompt, schema, fallback feedback
│   ├── analysis/              # skill scoring and ATS checks
│   ├── core/                  # pipeline, data models, report builder
│   ├── extractors/            # skills catalogue and matching
│   ├── parsers/               # resume, job description and URL reading
│   ├── ui/                    # page sections and styles
│   └── utils/                 # file reading and text cleaning
└── tests/                     # pytest suite
```

## Limitations

- The skill match uses a catalogue of known skills, so very niche tools won't be scored. The AI feedback still reads the whole ad and covers what the catalogue misses.
- Some job sites (such as Indeed, Glassdoor and Workday portals) block automated reading. When that happens, the app asks you to paste the text instead.
- Scanned (image-only) PDFs have no text to read. Export a text-based PDF instead.
- AI feedback can be wrong. Treat it as suggestions, and only add skills you really have.

## Ideas for later

- Cover letter drafts based on the analysis
- Interview questions for the job
- Comparing one resume against several jobs at once
- Exporting the report as a PDF

## Privacy

Files are read in memory and never saved. When AI feedback is on, the text of the resume and job ad is sent to Google Gemini to write the feedback.

## Author

**Tejashwita Priya**, Master of Data Science, Monash University

[GitHub](https://github.com/Tejashwita-18) · [LinkedIn](https://www.linkedin.com/in/tejashwita-priya-4302311b9/)

## License

MIT. See [LICENSE](LICENSE). The font (IBM Plex Sans) is under the SIL Open Font License; its licence file is in `static/fonts/`.
