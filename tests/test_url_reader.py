import json
import socket

import pytest

from src.core.models import InputError
from src.parsers import url_reader
from src.parsers.url_reader import (
    BLOCKED_MESSAGE,
    check_url_is_public,
    extract_job_text_from_html,
    fetch_job_description,
    normalise_url,
)
from tests.helpers import make_pdf

JOB_SENTENCE = "We are hiring a data analyst with strong Python and SQL skills to build Power BI dashboards. "
LONG_JOB = JOB_SENTENCE * 6


class FakeResponse:
    def __init__(self, status_code=200, content=b"", content_type="text/html", headers=None):
        self.status_code = status_code
        self._content = content
        self.headers = {"Content-Type": content_type}
        self.headers.update(headers or {})

    def iter_content(self, chunk_size=65536):
        for index in range(0, len(self._content), chunk_size):
            yield self._content[index:index + chunk_size]

    def close(self):
        pass


@pytest.fixture
def public_dns(monkeypatch):
    """Pretend every host name resolves to a public address."""
    monkeypatch.setattr(url_reader.socket, "getaddrinfo",
                        lambda host, port: [(socket.AF_INET, 0, 0, "", ("93.184.216.34", 0))])


def fake_session(monkeypatch, responses):
    """Make requests.Session().get return the given responses in order."""
    calls = []

    def fake_get(self, url, **kwargs):
        calls.append(url)
        return responses.pop(0)

    monkeypatch.setattr(url_reader.requests.Session, "get", fake_get)
    return calls


# ---------------- URL checks ----------------

def test_normalise_adds_https():
    assert normalise_url("seek.com.au/job/123") == "https://seek.com.au/job/123"


def test_normalise_rejects_bad_links():
    with pytest.raises(InputError):
        normalise_url("")
    with pytest.raises(InputError):
        normalise_url("ftp://example.com/file")


@pytest.mark.parametrize("address", ["127.0.0.1", "10.0.0.5", "192.168.1.1", "169.254.169.254", "::1"])
def test_private_addresses_are_blocked(monkeypatch, address):
    family = socket.AF_INET6 if ":" in address else socket.AF_INET
    monkeypatch.setattr(url_reader.socket, "getaddrinfo", lambda host, port: [(family, 0, 0, "", (address, 0))])
    with pytest.raises(InputError, match="private or local"):
        check_url_is_public("https://internal.example")


def test_unknown_host(monkeypatch):
    def fail(host, port):
        raise socket.gaierror("not found")
    monkeypatch.setattr(url_reader.socket, "getaddrinfo", fail)
    with pytest.raises(InputError, match="Couldn't find"):
        check_url_is_public("https://no-such-site.example")


# ---------------- HTML extraction ----------------

def test_json_ld_job_posting_is_preferred():
    posting = {"@context": "https://schema.org", "@type": "JobPosting", "title": "Data Analyst",
               "hiringOrganization": {"name": "Acme"}, "description": "<p>" + LONG_JOB + "</p><ul><li>Excel</li></ul>"}
    html = f"<html><body><nav>Menu Login</nav><script type='application/ld+json'>{json.dumps(posting)}</script></body></html>"
    text = extract_job_text_from_html(html)
    assert text.startswith("Data Analyst\nAcme")
    assert "Power BI dashboards" in text
    assert "• Excel" in text
    assert "Menu Login" not in text


def test_json_ld_inside_graph():
    data = {"@graph": [{"@type": "WebPage"}, {"@type": "JobPosting", "title": "BI Developer", "description": LONG_JOB}]}
    html = f"<script type='application/ld+json'>{json.dumps(data)}</script>"
    assert "BI Developer" in extract_job_text_from_html(html)


def test_known_job_container():
    html = f"<html><body><header>Site header</header><div id='jobDescriptionText'><p>{LONG_JOB}</p></div><footer>Footer</footer></body></html>"
    text = extract_job_text_from_html(html)
    assert "Power BI dashboards" in text
    assert "Site header" not in text


def test_generic_page_fallback_removes_navigation():
    html = f"<html><body><nav>Home Jobs Login</nav><main><h1>Data Analyst</h1><p>{LONG_JOB}</p></main><script>var x=1;</script></body></html>"
    text = extract_job_text_from_html(html)
    assert "Data Analyst" in text
    assert "Home Jobs Login" not in text
    assert "var x" not in text


# ---------------- Full fetch ----------------

def test_fetch_html_page(monkeypatch, public_dns):
    html = f"<html><body><main><p>{LONG_JOB}</p></main></body></html>".encode()
    fake_session(monkeypatch, [FakeResponse(content=html)])
    job = fetch_job_description("https://jobs.example.com/123")
    assert "Python and SQL" in job.text
    assert job.source == "https://jobs.example.com/123"


def test_fetch_pdf_link(monkeypatch, public_dns):
    pdf = make_pdf([JOB_SENTENCE[i:i + 80] for i in range(0, len(JOB_SENTENCE), 80)] * 5)
    fake_session(monkeypatch, [FakeResponse(content=pdf, content_type="application/pdf")])
    job = fetch_job_description("https://example.com/job.pdf")
    assert "Python and SQL" in job.text


def test_follows_redirects(monkeypatch, public_dns):
    html = f"<main><p>{LONG_JOB}</p></main>".encode()
    calls = fake_session(monkeypatch, [
        FakeResponse(status_code=301, headers={"Location": "/jobs/new-url"}),
        FakeResponse(content=html),
    ])
    job = fetch_job_description("https://example.com/old-url")
    assert calls == ["https://example.com/old-url", "https://example.com/jobs/new-url"]
    assert job.source == "https://example.com/jobs/new-url"


def test_redirect_to_private_address_is_blocked(monkeypatch):
    def resolve(host, port):
        address = "10.0.0.1" if host == "internal" else "93.184.216.34"
        return [(socket.AF_INET, 0, 0, "", (address, 0))]

    monkeypatch.setattr(url_reader.socket, "getaddrinfo", resolve)
    fake_session(monkeypatch, [FakeResponse(status_code=302, headers={"Location": "http://internal/secret"})])
    with pytest.raises(InputError, match="private or local"):
        fetch_job_description("https://example.com/job")


def test_blocked_site_message(monkeypatch, public_dns):
    fake_session(monkeypatch, [FakeResponse(status_code=403)])
    with pytest.raises(InputError, match="Paste text"):
        fetch_job_description("https://www.indeed.com/viewjob?jk=1")


def test_closed_job_message(monkeypatch, public_dns):
    fake_session(monkeypatch, [FakeResponse(status_code=404)])
    with pytest.raises(InputError, match="wasn't found"):
        fetch_job_description("https://example.com/closed")


def test_javascript_only_page(monkeypatch, public_dns):
    html = b"<html><body><noscript>Please enable JavaScript to view this job.</noscript><div id='root'></div></body></html>"
    fake_session(monkeypatch, [FakeResponse(content=html)])
    with pytest.raises(InputError) as error:
        fetch_job_description("https://company.wd3.myworkdayjobs.com/job/1")
    assert str(error.value) == BLOCKED_MESSAGE


def test_timeout(monkeypatch, public_dns):
    def slow(self, url, **kwargs):
        raise url_reader.requests.exceptions.Timeout()
    monkeypatch.setattr(url_reader.requests.Session, "get", slow)
    with pytest.raises(InputError, match="too long"):
        fetch_job_description("https://slow.example.com")
