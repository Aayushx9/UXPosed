"""Launch the UXPosed Gradio interface over the real rule-based scanner."""
from __future__ import annotations

import json
import os
from pathlib import Path

import gradio as gr
import pandas as pd

from src.darkpatterns import RULES, analyze_html, fetch_html


def analyze_submission(url: str | None, html_text: str | None):
    """Analyze a submitted URL or HTML text using the project rule engine."""
    try:
        if url and url.strip():
            source = fetch_html(url.strip())
            source_label = url.strip()
        elif html_text and html_text.strip():
            source = html_text
            source_label = "Pasted HTML"
        else:
            return {"error": "Enter a public URL or paste HTML first."}, pd.DataFrame()
        report = analyze_html(source)
        report["source"] = source_label
        rows = [{"pattern": f["title"], "severity": f["severity"],
                 "evidence": f["evidence"], "rule": f["rule"]}
                for f in report["findings"]]
        return report, pd.DataFrame(rows, columns=["pattern", "severity", "evidence", "rule"])
    except Exception as exc:
        return {"error": f"Analysis failed: {type(exc).__name__}: {exc}"}, pd.DataFrame()


def analyze_url(url: str | None):
    return analyze_submission(url, "")


def analyze_pasted_html(html_text: str | None):
    return analyze_submission("", html_text)


def build_demo():
    sample_path = Path(__file__).resolve().parents[1] / "data" / "sample_checkout.html"
    sample = sample_path.read_text(encoding="utf8")
    with gr.Blocks(title="UXPosed · Evidence-led interface review") as demo:
        gr.Markdown("# UXPosed\nSubmit a public page URL or HTML source. Results are rule matches with evidence snippets, not legal determinations.")
        with gr.Tabs():
            with gr.Tab("Analyze a URL"):
                url = gr.Textbox(label="Public webpage URL", placeholder="https://example.com/checkout")
                url_button = gr.Button("Fetch and analyze", variant="primary")
                url_json = gr.JSON(label="Rule analysis")
                url_table = gr.Dataframe(label="Evidence and severity")
                url_button.click(analyze_url, [url], [url_json, url_table])
            with gr.Tab("Analyze HTML"):
                html = gr.Textbox(label="HTML source", lines=12, value=sample)
                html_button = gr.Button("Analyze pasted HTML", variant="primary")
                html_json = gr.JSON(label="Rule analysis")
                html_table = gr.Dataframe(label="Evidence and severity")
                html_button.click(analyze_pasted_html, [html], [html_json, html_table])
        gr.Markdown(f"**Taxonomy:** {', '.join(rule.title for rule in RULES)}. A phrase match can be a false positive; review the context before drawing conclusions.")
    return demo


if __name__ == "__main__":
    build_demo().launch(server_name="127.0.0.1", server_port=7860, share=False)
