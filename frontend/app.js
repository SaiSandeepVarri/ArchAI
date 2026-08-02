const form = document.getElementById("promptForm");
const result = document.getElementById("result");
const emptyState = document.getElementById("emptyState");
const errorBox = document.getElementById("error");
const button = document.getElementById("submitButton");
const badge = document.getElementById("modeBadge");
const config = window.ARCHAI_CONFIG || { apiUrl: "", demoMode: true };

badge.textContent = config.apiUrl && !config.demoMode ? "Connected to AWS" : "Demo mode";

const escapeHtml = (value) =>
  String(value).replace(/[&<>"']/g, (char) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#039;"
  }[char]));

function demoBlueprint(prompt, region) {
  return {
    request_id: crypto.randomUUID ? crypto.randomUUID() : String(Date.now()),
    mode: "browser-demo",
    latency_ms: 18,
    blueprint: {
      title: "Secure Serverless Document Platform",
      summary: "A managed, event-driven design for secure uploads, asynchronous processing and global delivery.",
      services: [
        { name: "CloudFront + S3", purpose: "Host and globally deliver the frontend.", configuration: ["Private S3 origin", "HTTPS-only viewer policy"] },
        { name: "API Gateway", purpose: "Provide a controlled public API.", configuration: ["Request throttling", "CORS restricted to frontend"] },
        { name: "AWS Lambda", purpose: "Validate requests and orchestrate workflows.", configuration: ["Python runtime", "Least-privilege IAM role"] },
        { name: "Amazon Bedrock", purpose: "Generate structured architecture recommendations.", configuration: [`Bedrock region: ${region}`, "Configurable model failover"] }
      ],
      data_flow: [
        "The browser loads static assets through CloudFront.",
        "The browser sends requirements to API Gateway.",
        "Lambda validates the request and invokes Amazon Bedrock.",
        "The structured blueprint is returned to the browser."
      ],
      security: ["Private S3 origin", "Least-privilege IAM", "Secrets stored outside source control", "API throttling and optional AWS WAF"],
      reliability: ["Model failover", "CloudWatch alarms", "Multi-AZ managed services"],
      observability: ["Structured request logs", "Latency and error metrics", "CloudWatch dashboard"],
      cost_notes: ["Serverless request-based pricing", "Token and log-retention limits", "AWS Budgets alerts"],
      assumptions: [`Prompt received: ${prompt.slice(0, 150)}`]
    }
  };
}

function list(items) {
  return `<ul>${(items || []).map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ul>`;
}

function render(data) {
  const bp = data.blueprint;
  result.innerHTML = `
    <p class="meta">${escapeHtml(data.mode)} · ${escapeHtml(data.latency_ms ?? "—")} ms · request ${escapeHtml(data.request_id)}</p>
    <h2>${escapeHtml(bp.title)}</h2>
    <p>${escapeHtml(bp.summary)}</p>
    <h3>Recommended services</h3>
    <div class="service-grid">
      ${(bp.services || []).map((service) => `
        <article class="card">
          <h3>${escapeHtml(service.name)}</h3>
          <p>${escapeHtml(service.purpose)}</p>
          ${list(service.configuration)}
        </article>`).join("")}
    </div>
    <article class="card"><h3>Data flow</h3>${list(bp.data_flow)}</article>
    <article class="card"><h3>Security</h3>${list(bp.security)}</article>
    <article class="card"><h3>Reliability</h3>${list(bp.reliability)}</article>
    <article class="card"><h3>Observability</h3>${list(bp.observability)}</article>
    <article class="card"><h3>Cost considerations</h3>${list(bp.cost_notes)}</article>
  `;
  emptyState.hidden = true;
  result.hidden = false;
}

async function requestBlueprint(payload) {
  if (!config.apiUrl || config.demoMode) {
    await new Promise((resolve) => setTimeout(resolve, 450));
    return demoBlueprint(payload.prompt, payload.preferences.region);
  }

  const response = await fetch(`${config.apiUrl.replace(/\/$/, "")}/blueprints`, {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-Request-Id": String(Date.now()) },
    body: JSON.stringify(payload)
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "Request failed.");
  return data;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  errorBox.textContent = "";
  button.disabled = true;
  button.textContent = "Generating…";

  const payload = {
    prompt: document.getElementById("prompt").value.trim(),
    preferences: {
      cloud: "AWS",
      region: document.getElementById("region").value,
      priority: document.getElementById("priority").value
    }
  };

  try {
    render(await requestBlueprint(payload));
  } catch (error) {
    errorBox.textContent = error.message || "Unable to generate a blueprint.";
  } finally {
    button.disabled = false;
    button.textContent = "Generate blueprint";
  }
});
