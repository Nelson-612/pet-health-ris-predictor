const API_URL = "http://127.0.0.1:8000";

const apiDot = document.getElementById("apiDot");
const apiText = document.getElementById("apiText");
const resultsEl = document.getElementById("results");
const disclaimerEl = document.getElementById("disclaimer");
const summaryEl = document.getElementById("summary");
const careBox = document.getElementById("careBox");
const copyBtn = document.getElementById("copyJson");

let lastResult = null;

function setApiStatus(ok, text) {
  apiText.textContent = text;
  if (ok) {
    apiDot.style.background = "rgba(0,214,165,1)";
    apiDot.style.boxShadow = "0 0 0 4px rgba(0,214,165,.16)";
  } else {
    apiDot.style.background = "rgba(255,99,132,1)";
    apiDot.style.boxShadow = "0 0 0 4px rgba(255,99,132,.14)";
  }
}

function levelEmoji(level) {
  if (level === "high") return "🔴";
  if (level === "medium") return "🟠";
  return "🟢";
}

function makeRiskCard(title, obj) {
  const pct = Math.max(0, Math.min(100, Number(obj.score || 0)));
  const reasons = (obj.reasons || []).map(r => `<li>${r}</li>`).join("");

  return `
    <div class="riskCard">
      <div class="riskTop">
        <h3>${levelEmoji(obj.level)} ${title}</h3>
        <span class="tag">${(obj.level || "").toUpperCase()} • ${pct}/100</span>
      </div>

      <div class="meta">Risk score (0–100)</div>
      <div class="bar"><div class="fill" style="width:${pct}%"></div></div>

      <div class="listTitle">Top reasons</div>
      <ul>${reasons || "<li>—</li>"}</ul>
    </div>
  `;
}

function buildSummary(data) {
  const items = [
    ["Obesity", data.obesity],
    ["Dental", data.dental],
    ["Joint", data.joint],
  ];

  const worst = items
    .map(([name, o]) => ({ name, level: o.level, score: o.score }))
    .sort((a, b) => b.score - a.score)[0];

  summaryEl.innerHTML = `
    <div class="summaryTitle">Highest risk area: ${worst.name} (${(worst.level || "").toUpperCase()} • ${worst.score}/100)</div>
    <div class="summarySub">Use the “Care actions” below as a practical next step list.</div>
  `;
}

function buildCareActions(data) {
  const actions = [];

  if (data.obesity.level === "high" || data.obesity.level === "medium") {
    actions.push("Measure daily food portions; reduce treats or switch to low-calorie treats.");
    actions.push("Increase daily activity gradually (short walks/play sessions).");
  }

  if (data.dental.level === "high" || data.dental.level === "medium") {
    actions.push("Consider daily brushing or dental chews approved by your vet.");
    actions.push("Ask your vet about a dental check at your next visit.");
  }

  if (data.joint.level === "high") {
    actions.push("Avoid high-impact jumping; use ramps/stairs if needed.");
    actions.push("If limping persists, consult a veterinarian promptly.");
  } else if (data.joint.level === "medium") {
    actions.push("Add low-impact exercise (walking, swimming if appropriate).");
  }

  if (actions.length === 0) {
    careBox.innerHTML = `
      <h4>Care actions</h4>
      <p>Your inputs indicate generally low risk. Keep a healthy routine and check in with your vet regularly.</p>
    `;
    return;
  }

  careBox.innerHTML = `
    <h4>Care actions</h4>
    <p>These are educational suggestions based on your inputs — not medical advice.</p>
    <ul>${actions.map(a => `<li>${a}</li>`).join("")}</ul>
  `;
}

function getPayloadFromForm() {
  const bcsVal = document.getElementById("bcs").value;
  const symptomsText = document.getElementById("symptoms").value || "";

  return {
    species: document.getElementById("species").value,
    age_years: Number(document.getElementById("age_years").value),
    weight_lbs: Number(document.getElementById("weight_lbs").value),
    size: document.getElementById("size").value || null,
    activity_level: document.getElementById("activity_level").value,
    diet_type: document.getElementById("diet_type").value,
    treats_frequency: document.getElementById("treats_frequency").value,
    bcs: bcsVal ? Number(bcsVal) : null,
    symptoms: symptomsText.split(",").map(s => s.trim()).filter(Boolean),
  };
}

async function pingHealth() {
  try {
    const res = await fetch(`${API_URL}/health`);
    if (!res.ok) throw new Error("Health failed");
    setApiStatus(true, "API connected");
  } catch {
    setApiStatus(false, "API not connected (start backend)");
  }
}

document.getElementById("petForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  resultsEl.innerHTML = "";
  disclaimerEl.textContent = "";
  careBox.innerHTML = "";
  copyBtn.disabled = true;
  lastResult = null;

  summaryEl.innerHTML = `
    <div class="summaryTitle">Predicting…</div>
    <div class="summarySub">Sending request to the API.</div>
  `;

  try {
    const res = await fetch(`${API_URL}/predict`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(getPayloadFromForm()),
    });

    if (!res.ok) throw new Error(await res.text());
    const data = await res.json();

    lastResult = data;
    copyBtn.disabled = false;

    resultsEl.innerHTML =
      makeRiskCard("Obesity Risk", data.obesity) +
      makeRiskCard("Dental Risk", data.dental) +
      makeRiskCard("Joint Risk", data.joint);

    buildSummary(data);
    buildCareActions(data);
    disclaimerEl.textContent = data.disclaimer || "";
    setApiStatus(true, "API connected");
  } catch (err) {
    setApiStatus(false, "Error talking to API");
    summaryEl.innerHTML = `
      <div class="summaryTitle">Request failed</div>
      <div class="summarySub">${String(err).slice(0, 220)}</div>
    `;
  }
});

document.getElementById("fillExample").addEventListener("click", () => {
  document.getElementById("species").value = "dog";
  document.getElementById("age_years").value = "9";
  document.getElementById("weight_lbs").value = "65";
  document.getElementById("size").value = "large";
  document.getElementById("activity_level").value = "low";
  document.getElementById("diet_type").value = "mixed";
  document.getElementById("treats_frequency").value = "high";
  document.getElementById("bcs").value = "7";
  document.getElementById("symptoms").value = "limping, lethargy";
});

document.getElementById("clearForm").addEventListener("click", () => {
  document.getElementById("petForm").reset();
  resultsEl.innerHTML = "";
  disclaimerEl.textContent = "";
  careBox.innerHTML = "";
  copyBtn.disabled = true;
  lastResult = null;

  summaryEl.innerHTML = `
    <div class="summaryTitle">No results yet</div>
    <div class="summarySub">Run a prediction to see a risk overview.</div>
  `;
});

copyBtn.addEventListener("click", async () => {
  if (!lastResult) return;
  try {
    await navigator.clipboard.writeText(JSON.stringify(lastResult, null, 2));
    copyBtn.textContent = "Copied ✅";
    setTimeout(() => (copyBtn.textContent = "Copy result JSON"), 1200);
  } catch {
    copyBtn.textContent = "Copy failed ❌";
    setTimeout(() => (copyBtn.textContent = "Copy result JSON"), 1200);
  }
});

pingHealth();
