const auditButton = document.querySelector("#load-audit");
if (auditButton) {
  auditButton.addEventListener("click", async () => {
    auditButton.disabled = true;
    auditButton.textContent = "Loading saved Python findings…";
    try {
      const response = await fetch("./data/sample-analysis.json");
      if (!response.ok) throw new Error("Sample analysis output could not be loaded");
      const result = await response.json();
      const list = document.querySelector("#findings");
      list.replaceChildren();
      for (const finding of result.findings) {
        const article = document.createElement("article");
        article.className = "finding";
        const title = document.createElement("h3");
        title.textContent = finding.title;
        const evidence = document.createElement("p");
        evidence.textContent = `“${finding.evidence}”`;
        const severity = document.createElement("small");
        severity.textContent = `${finding.severity.toUpperCase()} · ${finding.description}`;
        article.append(title, evidence, severity);
        list.append(article);
      }
      document.querySelector("#finding-count").textContent = `${result.findings.length} rule matches`;
    } catch (error) {
      document.querySelector("#findings").textContent = error.message;
    } finally {
      auditButton.disabled = false;
      auditButton.textContent = "Load Python sample analysis";
    }
  });
}
