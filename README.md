![UXPosed — UX research, interface diagnostics, and evidence review](assets/readme/uxposed-banner.svg)

# UXPosed · Evidence-Led Interface Review

> **Current public site** (the redesign shown below is local and not deployed): [aayushx9.github.io/UXPosed](https://aayushx9.github.io/UXPosed/) · **Repository:** [Aayushx9/UXPosed](https://github.com/Aayushx9/UXPosed)

UXPosed helps researchers inspect supplied interface markup for potentially manipulative copy or control cues. Its browser analyzer uses the project's eight explicit rules and returns the matched category, severity cue, and supporting text. The output is a prompt for human review—not a verdict.

![UXPosed browser analyzer showing user-supplied HTML, rule matches, severity, and evidence](assets/readme/uxposed-interactive-demo.png)

[View the full-page website capture](assets/readme/uxposed-website-final.png)

## How the scan works

![UXPosed local analysis flow from HTML to rule matches and human review](assets/readme/uxposed-workflow.svg)

The Python package uses Requests/BeautifulSoup for optional fetching/parsing and a fixed regex/attribute taxonomy. The Pages analyzer accepts pasted HTML or a local `.html` file, strips scripts/styles in a detached browser document, and runs the same rule expressions locally. It does not crawl a URL, execute JavaScript, or upload source.

Rules cover confirmshaming, hidden opt-in, urgency, forced continuity, possible sneaking, cancellation friction, misleading button wording, and preselected consent. The sample checkout fixture produces six matches.

![Actual rule counts from the one deliberately constructed offline fixture](assets/plots/darkpatterns-taxonomy-findings.png)

## Technology stack

Python, Requests, BeautifulSoup, regular expressions, pandas, and Gradio for the Python analyzer; the supplied-HTML Pages analyzer uses browser-native DOM parsing and JavaScript.

## Run locally

```bash
python -m venv .venv
# Activate the environment, then:
python -m pip install -r requirements.txt
python -m src.demo                 # reproduce the offline sample report
python -m src.app                  # optional Python URL/HTML interface
python -m pytest -q
python -m http.server 8000 --directory docs   # static website at localhost:8000
```

## Notebook and limits

- [Full executable notebook](notebooks/FULL_NOTEBOOK_UXPosed.ipynb) · [Open in Colab](https://colab.research.google.com/github/Aayushx9/UXPosed/blob/main/notebooks/FULL_NOTEBOOK_UXPosed.ipynb)
- [Compact offline walkthrough](notebooks/demo.ipynb)

Phrase rules can miss paraphrases and context or flag legitimate copy. They do not evaluate screenshots, usability, WCAG conformance, user intent, or legal compliance. The one constructed fixture is not a prevalence sample. The Python URL fetcher has incomplete private-address/redirect checks; do not expose it as a public URL-scanning service until those checks are hardened. No external dataset is used. **Author:** Aayush Bharadwaj. No project license is selected.
