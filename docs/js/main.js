(() => {
  const MAX_BYTES = 1_000_000;
  const weights = { low: 1, medium: 2, high: 3 };
  const rules = [
    { key: "confirmshaming", title: "Confirmshaming", severity: "medium", description: "Guilt- or shame-framed opt-out language.", patterns: [/no thanks,? i (?:don.t|do not) want/i, /i prefer to miss out/i, /no,? i hate saving/i, /i don't care about savings/i] },
    { key: "hidden_opt_in", title: "Hidden opt-in", severity: "high", description: "Consent language appears preselected or bundled with another action.", patterns: [/type\s*=\s*hidden[^\n]{0,80}(?:marketing|newsletter|opt[_-]?in)/i, /by continuing.{0,80}receive marketing/is, /automatically enroll/i] },
    { key: "misleading_urgency", title: "Misleading urgency cue", severity: "medium", description: "Copy creates urgency; the scan cannot verify whether a deadline is genuine.", patterns: [/only \d+ (?:minutes?|hours?) left/i, /last chance/i, /offer expires today/i, /only \d+ left/i] },
    { key: "forced_continuity", title: "Forced continuity cue", severity: "high", description: "Trial or renewal wording may make future billing easy to miss.", patterns: [/free trial[\s\S]*(?:automatically|auto-?renew|then \$)/i, /auto-?renew/i, /charged automatically/i, /cancel at any time[\s\S]*billing/i] },
    { key: "sneaking", title: "Possible sneaking", severity: "high", description: "Copy suggests an add-on or recurring charge may be bundled into checkout.", patterns: [/added to your order/i, /pre-?checked add-?on/i, /bundle[\s\S]*selected/i, /recurring add-?on/i] },
    { key: "obstruction", title: "Cancellation friction cue", severity: "medium", description: "The text hints that cancellation requires extra steps or contact.", patterns: [/call us to cancel/i, /cancel by phone only/i, /visit a store to cancel/i, /contact support to cancel/i] },
    { key: "misleading_button", title: "Misleading button wording", severity: "low", description: "A primary action may obscure what happens next.", patterns: [/continue[\s\S]*(?:without|skip)[\s\S]*price/i, /submit[\s\S]*(?:subscribe|purchase)/i, /get started[\s\S]*(?:payment|billing)/i] },
    { key: "preselected_consent", title: "Preselected consent choice", severity: "high", description: "Consent controls may start in an affirmative state.", patterns: [/checked\s*=\s*['"]?checked/i, /selected\s*=\s*['"]?selected/i, /agree by default/i, /consent is selected/i] },
  ];

  const input = document.querySelector("#html-input");
  const scanButton = document.querySelector("#analyze-button");
  const fileInput = document.querySelector("#html-file");
  const findingsRoot = document.querySelector("#findings");
  let latestReport = null;

  function textNodes(root) {
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    const found = [];
    let node;
    while ((node = walker.nextNode())) {
      const value = node.nodeValue.trim();
      if (value) found.push(value);
    }
    return found;
  }

  function controlsFrom(documentNode) {
    return [...documentNode.querySelectorAll("button,input,a,label")].map((element) => {
      const labelText = textNodes(element).join(" ");
      const label = labelText || element.getAttribute("aria-label") || element.getAttribute("value") || "";
      const attributes = [...element.attributes].map((attribute) => {
        const bool = ["checked", "selected", "disabled", "multiple", "required", "autofocus"].includes(attribute.name);
        return `${attribute.name}=${attribute.value || (bool ? attribute.name : "")}`;
      }).join(" ");
      return { tag: element.tagName.toLowerCase(), label: String(label), attributes };
    }).filter((control) => control.label || control.attributes);
  }

  function analyze(source) {
    if (!source.trim()) throw new Error("Paste HTML or load the fixture before scanning.");
    if (new Blob([source]).size > MAX_BYTES) throw new Error("Input exceeds the 1 MB local analysis limit.");
    const parsed = new DOMParser().parseFromString(source, "text/html");
    parsed.querySelectorAll("script,style,noscript").forEach((element) => element.remove());
    const pageText = textNodes(parsed.documentElement).join("\n");
    const controls = controlsFrom(parsed);
    const searchable = `${pageText}\n${controls.map((control) => `${control.label} ${control.attributes}`).join("\n")}`;
    const findings = [];
    for (const rule of rules) {
      let match = null;
      let matchedPattern = "";
      for (const expression of rule.patterns) {
        expression.lastIndex = 0;
        match = expression.exec(searchable);
        if (match) { matchedPattern = expression.source; break; }
      }
      if (!match) continue;
      const start = Math.max(0, match.index - 58);
      const end = Math.min(searchable.length, match.index + match[0].length + 90);
      findings.push({ category: rule.key, title: rule.title, severity: rule.severity, description: rule.description,
        evidence: searchable.slice(start, end).replace(/\s+/g, " ").trim(), rule: matchedPattern });
    }
    findings.sort((a, b) => weights[b.severity] - weights[a.severity] || a.category.localeCompare(b.category));
    return {
      page_title: parsed.querySelector("title")?.textContent.trim() || "",
      control_count: controls.length,
      findings,
      review_priority: Math.min(100, findings.reduce((sum, item) => sum + weights[item.severity], 0) * 12),
      method: "Transparent phrase / attribute rules; no model confidence or legal determination.",
      source: "Browser-local HTML input",
    };
  }

  function render(report) {
    findingsRoot.replaceChildren();
    document.querySelector("#priority-value").textContent = String(report.review_priority);
    document.querySelector("#match-count").textContent = String(report.findings.length);
    document.querySelector("#match-label").textContent = report.findings.length === 1 ? "rule match" : "rule matches";
    document.querySelector("#control-count").textContent = String(report.control_count);
    document.querySelector("#result-source").textContent = report.page_title || report.source;
    document.querySelector("#result-state").classList.remove("is-error");
    document.querySelector("#result-state").textContent = report.findings.length
      ? "Review each cue in context. A matched phrase is not proof of intent or a violation."
      : "No rules matched this input. This does not establish that an interface is free of dark patterns.";
    for (const finding of report.findings) {
      const card = document.createElement("article"); card.className = "finding";
      const head = document.createElement("div"); head.className = "finding-head";
      const title = document.createElement("h4"); title.textContent = finding.title;
      const severity = document.createElement("span"); severity.className = `severity ${finding.severity}`; severity.textContent = finding.severity.toUpperCase();
      head.append(title, severity);
      const evidence = document.createElement("p"); evidence.textContent = `“${finding.evidence}”`;
      const explanation = document.createElement("small"); explanation.textContent = `Rule: ${finding.rule}`;
      card.append(head, evidence, explanation); findingsRoot.append(card);
    }
    latestReport = report;
    document.querySelector("#download-report").disabled = false;
  }

  function showError(error) {
    const state = document.querySelector("#result-state");
    state.classList.add("is-error");
    state.textContent = error.message || "Could not analyze this HTML input.";
    findingsRoot.replaceChildren();
    document.querySelector("#priority-value").textContent = "—";
    document.querySelector("#match-count").textContent = "0";
    document.querySelector("#match-label").textContent = "rule matches";
    document.querySelector("#control-count").textContent = "—";
    latestReport = null;
    document.querySelector("#download-report").disabled = true;
  }

  async function loadFixture() {
    const button = document.querySelector("#load-fixture");
    button.disabled = true; button.textContent = "Loading local fixture…";
    try {
      const response = await fetch("./data/sample_checkout.html");
      if (!response.ok) throw new Error("The bundled checkout fixture is unavailable.");
      input.value = await response.text(); updateCharCount();
      document.querySelector("#result-source").textContent = "Bundled offline checkout fixture";
    } catch (error) { showError(error); }
    finally { button.disabled = false; button.innerHTML = 'Load checkout fixture <span aria-hidden="true">↙</span>'; }
  }

  function updateCharCount() {
    const bytes = new Blob([input.value]).size;
    document.querySelector("#char-count").textContent = `${bytes.toLocaleString()} / 1 MB`;
  }

  scanButton.addEventListener("click", () => {
    scanButton.disabled = true; scanButton.textContent = "Reading local markup…";
    try { render(analyze(input.value)); }
    catch (error) { showError(error); }
    finally { scanButton.disabled = false; scanButton.innerHTML = 'Analyze supplied HTML <span aria-hidden="true">→</span>'; }
  });
  document.querySelector("#load-fixture").addEventListener("click", loadFixture);
  document.querySelector("#clear-button").addEventListener("click", () => {
    input.value = ""; updateCharCount(); showError(new Error("Input cleared. Paste HTML or load the fixture to begin.")); input.focus();
  });
  input.addEventListener("input", updateCharCount);
  fileInput.addEventListener("change", async () => {
    const file = fileInput.files?.[0];
    if (!file) return;
    if (file.size > MAX_BYTES) { showError(new Error("Selected file exceeds the 1 MB local analysis limit.")); fileInput.value = ""; return; }
    try { input.value = await file.text(); updateCharCount(); document.querySelector("#result-source").textContent = file.name; }
    catch { showError(new Error("Could not read the selected HTML file.")); }
  });
  document.querySelector("#download-report").addEventListener("click", () => {
    if (!latestReport) return;
    const blob = new Blob([JSON.stringify(latestReport, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob); const link = document.createElement("a");
    link.href = url; link.download = "uxposed-evidence-report.json"; link.click(); URL.revokeObjectURL(url);
  });
  loadFixture();
})();
