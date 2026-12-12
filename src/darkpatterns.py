"""Transparent heuristic detection for potentially manipulative interface copy."""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup


@dataclass(frozen=True)
class PatternRule:
    key: str
    title: str
    severity: str
    description: str
    expressions: tuple[str, ...]


RULES = (
    PatternRule("confirmshaming", "Confirmshaming", "medium", "Guilt- or shame-framed opt-out language.",
        (r"no thanks,? i (?:don.t|do not) want", r"i prefer to miss out", r"no,? i hate saving", r"i don't care about savings")),
    PatternRule("hidden_opt_in", "Hidden opt-in", "high", "Consent language appears preselected or bundled with another action.",
        (r"type\s*=\s*hidden[^\n]{0,80}(?:marketing|newsletter|opt[_-]?in)",
         r"by continuing.{0,80}receive marketing", r"automatically enroll")),
    PatternRule("misleading_urgency", "Misleading urgency cue", "medium", "Copy creates urgency; the scan cannot verify whether a deadline is genuine.",
        (r"only \d+ (?:minutes?|hours?) left", r"last chance", r"offer expires today", r"only \d+ left")),
    PatternRule("forced_continuity", "Forced continuity cue", "high", "Trial or renewal wording may make future billing easy to miss.",
        (r"free trial.*(?:automatically|auto-?renew|then \$)", r"auto-?renew", r"charged automatically", r"cancel at any time.*billing")),
    PatternRule("sneaking", "Possible sneaking", "high", "Copy suggests an add-on or recurring charge may be bundled into checkout.",
        (r"added to your order", r"pre-?checked add-?on", r"bundle.*selected", r"recurring add-?on")),
    PatternRule("obstruction", "Cancellation friction cue", "medium", "The text hints that cancellation requires extra steps or contact.",
        (r"call us to cancel", r"cancel by phone only", r"visit a store to cancel", r"contact support to cancel")),
    PatternRule("misleading_button", "Misleading button wording", "low", "A primary action may obscure what happens next.",
        (r"continue.*(?:without|skip).*price", r"submit.*(?:subscribe|purchase)", r"get started.*(?:payment|billing)")),
    PatternRule("preselected_consent", "Preselected consent choice", "high", "Consent controls may start in an affirmative state.",
        (r"checked\s*=\s*['\"]?checked", r"selected\s*=\s*['\"]?selected", r"agree by default", r"consent is selected")),
)

SEVERITY_WEIGHT = {"low": 1, "medium": 2, "high": 3}


def parse_html(html: str) -> dict:
    if not isinstance(html, str) or not html.strip():
        raise ValueError("HTML content must be a non-empty string")
    soup = BeautifulSoup(html, "html.parser")
    for element in soup(["script", "style", "noscript"]):
        element.decompose()
    text_nodes = [node.strip() for node in soup.stripped_strings if node.strip()]
    controls = []
    for element in soup.find_all(["button", "input", "a", "label"]):
        label = element.get_text(" ", strip=True) or element.get("aria-label") or element.get("value") or ""
        attrs = " ".join(f"{key}={value}" for key, value in element.attrs.items())
        if label or attrs:
            controls.append({"tag": element.name, "label": str(label), "attributes": attrs})
    return {"text": "\n".join(text_nodes), "controls": controls, "title": soup.title.get_text(strip=True) if soup.title else ""}


def analyze_html(html: str) -> dict:
    """Return rule hits with page-text evidence; findings are review cues, not violations."""
    page = parse_html(html)
    searchable = page["text"] + "\n" + "\n".join(
        f"{c['label']} {c['attributes']}" for c in page["controls"])
    findings = []
    for rule in RULES:
        match = None
        for expression in rule.expressions:
            match = re.search(expression, searchable, re.I | re.S)
            if match:
                break
        if not match:
            continue
        start, end = max(0, match.start() - 58), min(len(searchable), match.end() + 90)
        findings.append({"category": rule.key, "title": rule.title, "severity": rule.severity,
                         "description": rule.description,
                         "evidence": re.sub(r"\s+", " ", searchable[start:end]).strip(),
                         "rule": match.re.pattern})
    findings.sort(key=lambda f: (-SEVERITY_WEIGHT[f["severity"]], f["category"]))
    score = min(100, sum(SEVERITY_WEIGHT[f["severity"]] for f in findings) * 12)
    return {"page_title": page["title"], "control_count": len(page["controls"]),
            "findings": findings, "review_priority": score,
            "method": "Transparent phrase / attribute rules; no model confidence or legal determination."}


def fetch_html(url: str, timeout: float = 8.0, max_bytes: int = 1_000_000) -> str:
    """Fetch a public HTTP(S) page with bounded time and size; private hosts are rejected."""
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("URL must use http or https")
    host = parsed.hostname.lower()
    if host in {"localhost", "127.0.0.1", "::1"} or host.endswith(".local"):
        raise ValueError("Local network hosts are not accepted")
    response = requests.get(url, timeout=timeout, headers={"User-Agent": "DarkPatternsTracker/1.0 research"},
                            stream=True, allow_redirects=True)
    response.raise_for_status()
    chunks, size = [], 0
    for chunk in response.iter_content(16_384):
        size += len(chunk)
        if size > max_bytes:
            raise ValueError(f"Page exceeds {max_bytes} byte limit")
        chunks.append(chunk)
    response.close()
    return b"".join(chunks).decode(response.encoding or "utf-8", errors="replace")
