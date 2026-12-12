import pytest

from src.darkpatterns import analyze_html, fetch_html


def test_offline_fixture_matches_evidence_not_legal_conclusions():
    report = analyze_html('''<title>Checkout</title><p>Only 2 minutes left.</p>
    <p>Free trial auto-renews at $9 per month.</p>
    <input type="checkbox" checked="checked"><input type="hidden" name="newsletter_opt_in">''')
    categories = {finding["category"] for finding in report["findings"]}
    assert {"misleading_urgency", "forced_continuity", "preselected_consent", "hidden_opt_in"} <= categories
    assert all(f["evidence"] for f in report["findings"])
    assert "no model confidence" in report["method"]


def test_non_http_and_local_urls_are_rejected():
    with pytest.raises(ValueError): fetch_html("file:///etc/passwd")
    with pytest.raises(ValueError): fetch_html("http://localhost/admin")
