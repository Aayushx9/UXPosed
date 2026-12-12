# UXPosed · Evidence-led interface review

A Python web-text analysis pipeline for potentially manipulative interface patterns. `requests` and BeautifulSoup extract visible copy and controls; an explicit rule taxonomy returns category, severity cue, and a nearby evidence excerpt. The bundled HTML fixture runs offline and the test suite covers rule behavior. Fetching public URLs is an optional Python operation—not a GitHub Pages feature.

**Project site:** `docs/index.html` (not published) · **Repository:** not created · **Colab:** notebook is ready after entering the repository URL once it exists.

![Python rule matches from the offline sample page](assets/plots/darkpatterns-taxonomy-findings.png)

## Run

```bash
python -m pip install -r requirements.txt
python -m src.demo
python -m pytest -q
```

Edit `data/sample_checkout.html` to test additional copy locally. `analyze_html()` is deterministic and returns exact evidence snippets. `fetch_html()` restricts inputs to HTTP(S), bounds response size/time, and rejects obvious local hosts; it does not circumvent access controls or execute page scripts.

## Taxonomy and limits

The current rules cover confirmshaming, hidden opt-in, urgency cues, forced continuity, sneaking, cancellation friction, misleading button wording, and preselected consent. Severity is a transparent review priority, not a legal rating or model probability. Phrase matches are contextual clues; they can be false positives and cannot establish intent, regulatory status, or that a pattern is present in a rendered interface. The sample output detects six rule matches in one intentionally constructed fixture; this is not a prevalence result.

This is the UXPosed implementation requested for the portfolio. The earlier card claimed a 50-checkout-flow benchmark, but no supporting code or data was found; this implementation reports only the offline fixture. No license is selected pending confirmation of publication rights. See [`DEPLOYMENT.md`](DEPLOYMENT.md).
