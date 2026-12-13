# UXPosed — Evidence-Led Interface Review

> **Project website: [UXPosed on GitHub Pages](https://aayushx9.github.io/UXPosed/)** — verified live (HTTP 200; title matched on 2026-12-12).  
> Repository: [Aayushx9/UXPosed](https://github.com/Aayushx9/UXPosed)

UXPosed scans webpage copy and controls for phrases or attributes associated with potentially manipulative interface patterns. It addresses the need for transparent, reviewable evidence: each result includes a rule, severity cue, and nearby evidence excerpt rather than an opaque model confidence.

![UXPosed Gradio app with findings from user-submitted HTML](assets/screenshots/interactive-demo.png)

## Features and workflow

- Submit a public webpage URL or paste HTML source.
- Parse page text and controls with Requests and BeautifulSoup.
- Apply eight explicit rules covering confirmshaming, hidden opt-in, urgency, forced continuity, sneaking, cancellation friction, misleading button wording, and preselected consent.
- Display severity, exact evidence context, and rule category in the interactive app.
- Use the bundled offline checkout fixture for repeatable analysis.

## Run locally

```bash
python -m venv .venv
# Activate the environment, then:
python -m pip install -r requirements.txt
python -m src.demo                 # analyze the offline HTML fixture
python -m src.app                  # launch at http://127.0.0.1:7860
python -m pytest -q
```

URL analysis is optional; it fetches public HTTP(S) pages under size/time bounds. The scanner does not run page JavaScript, bypass access controls, or represent the rendered behavior of a dynamic site.

## Notebook

- Full executable notebook: [`notebooks/FULL_NOTEBOOK_UXPosed.ipynb`](notebooks/FULL_NOTEBOOK_UXPosed.ipynb)
- [Google Colab link — pending upload of this notebook to the repository](https://colab.research.google.com/github/Aayushx9/UXPosed/blob/main/notebooks/FULL_NOTEBOOK_UXPosed.ipynb)

The notebook installs project requirements, runs offline and user-supplied HTML through the same rule engine, and launches the app. Colab sharing creates a temporary session URL only.

## Results and limitations

The intentionally constructed offline fixture returns six rule matches. This is a fixture check, not a benchmark or prevalence estimate. Phrase rules may miss paraphrases and produce false positives; severity is a transparent review priority, not a legal rating, model probability, or conclusion about intent. No evidence supporting a prior 50-checkout benchmark was found, so that claim is not carried forward.

## Credits and license

There is no external training dataset; the included checkout HTML is a constructed fixture. No project license has been selected. The Pages website is a static presentation and does not run the Python scanner.
