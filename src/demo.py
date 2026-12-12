"""Analyze the bundled offline checkout copy and export true rule hits."""
from pathlib import Path
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src.darkpatterns import analyze_html


def main():
    root = Path(__file__).resolve().parents[1]
    html = (root / "data" / "sample_checkout.html").read_text(encoding="utf8")
    report = analyze_html(html)
    (root / "results").mkdir(exist_ok=True)
    (root / "results" / "sample-analysis.json").write_text(json.dumps(report, indent=2), encoding="utf8")
    counts = {rule: sum(f["category"] == rule for f in report["findings"]) for rule in
        ["confirmshaming", "hidden_opt_in", "misleading_urgency", "forced_continuity", "sneaking", "obstruction", "misleading_button", "preselected_consent"]}
    (root / "results" / "taxonomy-counts.json").write_text(json.dumps(counts, indent=2), encoding="utf8")
    plots = root / "assets" / "plots"; plots.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(9.2, 4.8))
    keys, values = list(counts), list(counts.values())
    ax.barh(keys[::-1], values[::-1], color=["#c85646" if v else "#c9c1b2" for v in values[::-1]])
    ax.set(xlabel="Rule matches in this one offline fixture", title="Detected cues · example checkout copy")
    ax.spines[["top", "right", "left"]].set_visible(False); ax.grid(axis="x", alpha=.18); fig.tight_layout()
    fig.savefig(plots / "darkpatterns-taxonomy-findings.png", dpi=170); plt.close(fig)
    print(json.dumps(report, indent=2))


if __name__ == "__main__": main()
