"""Build interactive glassmorphic GitHub Pages at / and docs/."""

from __future__ import annotations

import json
from pathlib import Path


def render_css(bg_url: str) -> str:
    return (
        '@import url("https://fonts.googleapis.com/css2?family=Cormorant+Garamond:'
        'wght@600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap");\n'
        ":root {\n"
        "  --ink: #22291D; --muted: #434E3B; --accent: #384031; --orchid: #CE9EC8;\n"
        "  --glass: rgba(255, 255, 255, 0.56); --glass-strong: rgba(255, 255, 255, 0.72);\n"
        "  --rim: rgba(255, 255, 255, 0.65); --scrim: rgba(244, 234, 243, 0.34);\n"
        "  --code-bg: rgba(34, 41, 29, 0.88); --code-fg: #FAF5FA;\n"
        "}\n"
        '[data-theme="dark"] {\n'
        "  --ink: #F4EAF3; --muted: #D5C4D4; --accent: #CE9EC8; --orchid: #CE9EC8;\n"
        "  --glass: rgba(26, 32, 22, 0.62); --glass-strong: rgba(34, 41, 29, 0.78);\n"
        "  --rim: rgba(206, 158, 200, 0.35); --scrim: rgba(18, 22, 16, 0.56);\n"
        "  --code-bg: rgba(14, 18, 12, 0.92); --code-fg: #F4EAF3;\n"
        "}\n"
        "* { box-sizing: border-box; }\n"
        "body {\n"
        "  margin: 0; font-family: 'Plus Jakarta Sans', system-ui, sans-serif;\n"
        "  color: var(--ink); line-height: 1.65; min-height: 100vh;\n"
        "  background-color: #22291D;\n"
        "  background-image: linear-gradient(var(--scrim), var(--scrim)),\n"
        f'    url("{bg_url}");\n'
        "  background-size: cover; background-attachment: fixed; background-position: center;\n"
        "  transition: color 0.25s ease;\n"
        "}\n"
        ".nav-wrap { position: sticky; top: 16px; z-index: 20; padding: 0 20px; }\n"
        ".glass-nav {\n"
        "  max-width: 1080px; margin: 0 auto; padding: 12px 22px; border-radius: 999px;\n"
        "  background: var(--glass-strong); border: 1px solid var(--rim);\n"
        "  backdrop-filter: blur(22px) saturate(160%);\n"
        "  -webkit-backdrop-filter: blur(22px) saturate(160%);\n"
        "  display: flex; align-items: center; justify-content: space-between; gap: 12px;\n"
        "  box-shadow: 0 12px 32px rgba(20, 24, 18, 0.16);\n"
        "}\n"
        ".brand { font-family: 'Cormorant Garamond', Georgia, serif; font-size: 1.3rem;\n"
        "  font-weight: 700; text-decoration: none; color: var(--ink); }\n"
        ".nav-links { display: flex; gap: 16px; align-items: center; flex-wrap: wrap; }\n"
        ".nav-links a { text-decoration: none; color: var(--muted); font-size: 0.88rem;\n"
        "  font-weight: 600; }\n"
        ".theme-btn {\n"
        "  border: 1px solid var(--rim); background: var(--glass); color: var(--ink);\n"
        "  padding: 6px 14px; border-radius: 999px; cursor: pointer; font-weight: 600;\n"
        "}\n"
        "main { max-width: 1080px; margin: 0 auto; padding: 34px 20px 72px; }\n"
        ".glass-card {\n"
        "  background: var(--glass); border: 1px solid var(--rim); border-radius: 24px;\n"
        "  backdrop-filter: blur(22px) saturate(155%);\n"
        "  -webkit-backdrop-filter: blur(22px) saturate(155%);\n"
        "  box-shadow: 0 20px 48px rgba(20, 24, 18, 0.16);\n"
        "  padding: 34px 38px; margin-bottom: 26px;\n"
        "  transition: transform 0.25s ease, box-shadow 0.25s ease;\n"
        "}\n"
        ".glass-card:hover { transform: translateY(-2px); }\n"
        ".eyebrow { text-transform: uppercase; letter-spacing: 0.14em; font-size: 0.76rem;\n"
        "  font-weight: 700; color: var(--accent); margin: 0 0 8px; }\n"
        "h1 { font-family: 'Cormorant Garamond', Georgia, serif; font-size: 2.9rem;\n"
        "  line-height: 1.08; margin: 0 0 12px; }\n"
        "h2 { font-family: 'Cormorant Garamond', Georgia, serif; font-size: 1.85rem;\n"
        "  margin: 0 0 14px; }\n"
        ".lead { font-size: 1.06rem; color: var(--muted); max-width: 780px; margin: 0 0 22px; }\n"
        ".cta-row { display: flex; gap: 12px; flex-wrap: wrap; }\n"
        ".btn { padding: 11px 20px; border-radius: 12px; text-decoration: none;\n"
        "  font-weight: 600; font-size: 0.92rem; display: inline-block; }\n"
        ".btn-primary { background: var(--accent); color: #FFFFFF; }\n"
        '[data-theme="dark"] .btn-primary { color: #22291D; }\n'
        ".btn-ghost { background: var(--glass-strong); color: var(--ink);\n"
        "  border: 1px solid var(--rim); }\n"
        ".kpi-grid { display: grid; gap: 16px; margin-bottom: 26px;\n"
        "  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); }\n"
        ".kpi { background: var(--glass-strong); border: 1px solid var(--rim);\n"
        "  border-radius: 18px; padding: 20px 22px; backdrop-filter: blur(18px); }\n"
        ".kpi-lbl { font-size: 0.76rem; text-transform: uppercase; letter-spacing: 0.08em;\n"
        "  color: var(--muted); font-weight: 700; }\n"
        ".kpi-val { font-family: 'Cormorant Garamond', Georgia, serif; font-size: 2.1rem;\n"
        "  font-weight: 700; color: var(--accent); margin: 4px 0; }\n"
        ".sim-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));\n"
        "  gap: 18px; margin-top: 16px; }\n"
        ".sim-ctrl label { display: flex; justify-content: space-between; font-weight: 600;\n"
        "  font-size: 0.9rem; margin-bottom: 6px; }\n"
        "input[type='range'] { width: 100%; accent-color: var(--accent); }\n"
        ".sim-out { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));\n"
        "  gap: 12px; margin-top: 18px; }\n"
        ".sim-pill { background: var(--glass-strong); border: 1px solid var(--rim);\n"
        "  border-radius: 14px; padding: 14px 16px; }\n"
        ".tabs { display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 16px; }\n"
        ".tab-btn { border: 1px solid var(--rim); background: var(--glass); color: var(--ink);\n"
        "  padding: 8px 16px; border-radius: 999px; cursor: pointer; font-weight: 600; }\n"
        ".tab-btn.active { background: var(--accent); color: #FFFFFF; }\n"
        '[data-theme="dark"] .tab-btn.active { color: #22291D; }\n'
        ".tab-panel { display: none; } .tab-panel.active { display: block; }\n"
        "table { width: 100%; border-collapse: collapse; font-size: 0.92rem; }\n"
        "th, td { text-align: left; padding: 10px 12px;\n"
        "  border-bottom: 1px solid rgba(128,128,128,0.22); }\n"
        "img.evidence { width: 100%; border-radius: 16px; border: 1px solid var(--rim); }\n"
        ".code-wrap { position: relative; }\n"
        "pre { background: var(--code-bg); color: var(--code-fg); padding: 18px 22px;\n"
        "  border-radius: 14px; overflow-x: auto; font-size: 0.88rem; margin: 0; }\n"
        ".copy-btn { position: absolute; top: 10px; right: 10px; border: 1px solid var(--rim);\n"
        "  background: rgba(255,255,255,0.16); color: #FFFFFF; padding: 5px 12px;\n"
        "  border-radius: 8px; cursor: pointer; font-size: 0.8rem; }\n"
        "footer { text-align: center; color: var(--ink); font-size: 0.86rem;\n"
        "  background: var(--glass); border: 1px solid var(--rim); border-radius: 999px;\n"
        "  padding: 12px 20px; backdrop-filter: blur(16px); }\n"
    )


def render_html(m: dict[str, object], asset_prefix: str, css_href: str) -> str:
    repo_url = "https://github.com/NavyasriAmand/zapier-webhook-idempotency-lab"
    metrics_url = f"{repo_url}/blob/main/docs/metrics.json"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>zapier-webhook-idempotency-lab | Interactive Explorer</title>
  <link rel="stylesheet" href="{css_href}" />
</head>
<body>
  <div class="nav-wrap">
    <nav class="glass-nav">
      <a class="brand" href="#">zapier-webhook-idempotency-lab</a>
      <div class="nav-links">
        <a href="#simulator">Simulator</a>
        <a href="#claims">Claims</a>
        <a href="#evidence">Evidence</a>
        <button class="theme-btn" id="themeToggle" type="button">Dark Glass</button>
      </div>
    </nav>
  </div>
  <main>
    <header class="glass-card">
      <p class="eyebrow">Workflow Automation Reliability</p>
      <h1>zapier-webhook-idempotency-lab</h1>
      <p class="lead">
        Deterministic webhook idempotency ledger, SHA-256 payload-hash conflict detector,
        and retry-storm simulator built in zero-dependency Python.
      </p>
      <div class="cta-row">
        <a class="btn btn-primary" href="{repo_url}">View Repository</a>
        <a class="btn btn-ghost" href="{metrics_url}">Verified Receipts JSON</a>
      </div>
    </header>

    <div class="kpi-grid">
      <div class="kpi">
        <div class="kpi-lbl">Duplicate Suppression</div>
        <div class="kpi-val">{m['duplicate_suppression_rate_pct']}%</div>
        <div>{m['duplicates_suppressed']} retries suppressed cleanly</div>
      </div>
      <div class="kpi">
        <div class="kpi-lbl">Zero-Leak TTL Floor</div>
        <div class="kpi-val">{m['zero_leak_ttl_floor_min']} min</div>
        <div>{m['ttl_60m_leaks']} leaks at 60m retention</div>
      </div>
      <div class="kpi">
        <div class="kpi-lbl">Conflicts &amp; Stale Blocked</div>
        <div class="kpi-val">{m['payload_conflicts']} / {m['stale_ignored']}</div>
        <div>Payload mutations &amp; stale versions</div>
      </div>
      <div class="kpi">
        <div class="kpi-lbl">Verified Line Coverage</div>
        <div class="kpi-val">{m['coverage_line_pct']:.2f}%</div>
        <div>{m['tests_total']} property-named tests</div>
      </div>
    </div>

    <section class="glass-card" id="simulator">
      <h2>Interactive Retry-Storm &amp; TTL Simulator</h2>
      <p>Adjust webhook volume, retry multiplier, and cache TTL to see live leakage risk.</p>
      <div class="sim-grid">
        <div class="sim-ctrl">
          <label>Unique Events <span id="evVal">60</span></label>
          <input id="evSlider" type="range" min="20" max="500" step="10" value="60" />
        </div>
        <div class="sim-ctrl">
          <label>Retry Storm Ratio (%) <span id="retVal">80%</span></label>
          <input id="retSlider" type="range" min="10" max="200" step="10" value="80" />
        </div>
        <div class="sim-ctrl">
          <label>Idempotency TTL (min) <span id="ttlVal">180 min</span></label>
          <input id="ttlSlider" type="range" min="5" max="1440" step="5" value="180" />
        </div>
      </div>
      <div class="sim-out">
        <div class="sim-pill"><div class="kpi-lbl">Duplicates Prevented</div>
          <div class="kpi-val" id="outPrev">48</div></div>
        <div class="sim-pill"><div class="kpi-lbl">Estimated TTL Leaks</div>
          <div class="kpi-val" id="outLeaks">0</div></div>
        <div class="sim-pill"><div class="kpi-lbl">Effective Suppression</div>
          <div class="kpi-val" id="outRate">100.0%</div></div>
      </div>
    </section>

    <section class="glass-card" id="claims">
      <h2>Interactive Experiment Claims</h2>
      <div class="tabs">
        <button class="tab-btn active" data-tab="c1" type="button">Claim 1: Retry Storm</button>
        <button class="tab-btn" data-tab="c2" type="button">Claim 2: TTL Floor</button>
        <button class="tab-btn" data-tab="c3" type="button">Claim 3: Version Guard</button>
      </div>
      <div class="tab-panel active" id="c1">
        <table>
          <tr><th>Metric</th><th>Unprotected Handler</th><th>Idempotent Ledger</th></tr>
          <tr><td>Duplicate Side-Effects</td>
            <td>{m['unprotected_duplicate_side_effects']}</td><td>0</td></tr>
          <tr><td>Payload Conflicts Caught</td>
            <td>0 (silent corruption)</td><td>{m['payload_conflicts']}</td></tr>
          <tr><td>Stale State Regressions</td>
            <td>{m['unprotected_state_regressions']}</td>
            <td>0 ({m['stale_ignored']} blocked)</td></tr>
        </table>
      </div>
      <div class="tab-panel" id="c2">
        <table>
          <tr><th>TTL Window</th><th>Leaked Duplicates</th><th>Status</th></tr>
          <tr><td>5 minutes</td><td>{m['ttl_5m_leaks']}</td><td>High Leakage</td></tr>
          <tr><td>60 minutes</td><td>{m['ttl_60m_leaks']}</td><td>Delayed Retry Leakage</td></tr>
          <tr><td>{m['zero_leak_ttl_floor_min']} minutes</td>
            <td>0</td><td>Zero-Leakage Floor</td></tr>
        </table>
      </div>
      <div class="tab-panel" id="c3">
        <table>
          <tr><th>Configuration</th><th>Stale Regressions Leaked</th><th>Applied Count</th></tr>
          <tr><td>Version Guard Disabled</td>
            <td>{m['stale_leaked_without_guard']}</td><td>68 (corrupted)</td></tr>
          <tr><td>Version Guard Enabled</td><td>0</td><td>{m['applied_count']} (exact)</td></tr>
        </table>
      </div>
    </section>

    <section class="glass-card" id="evidence">
      <h2>Verified Evidence &amp; Architecture</h2>
      <img class="evidence" src="{asset_prefix}evidence/webhook_idempotency_overview.png"
           alt="Webhook Idempotency Evidence" />
      <div style="height:18px"></div>
      <img class="evidence" src="{asset_prefix}architecture.svg"
           alt="Webhook Idempotency Architecture" />
    </section>

    <section class="glass-card">
      <h2>Reproduce Locally</h2>
      <div class="code-wrap">
        <button class="copy-btn" id="copyBtn" type="button">Copy</button>
        <pre id="cliCmd">make verify
PYTHONPATH=src python3 -m zapier_webhook_idempotency_lab.cli --json --allow-faults</pre>
      </div>
    </section>

    <footer>Built by Navyasri Amand &middot; Zero-dependency Python 3.11-3.13</footer>
  </main>
  <script>
    const root = document.documentElement;
    const tBtn = document.getElementById("themeToggle");
    tBtn.addEventListener("click", () => {{
      const dark = root.getAttribute("data-theme") === "dark";
      root.setAttribute("data-theme", dark ? "light" : "dark");
      tBtn.textContent = dark ? "Dark Glass" : "Light Glass";
    }});
    document.querySelectorAll(".tab-btn").forEach((b) => {{
      b.addEventListener("click", () => {{
        document.querySelectorAll(".tab-btn,.tab-panel")
          .forEach((e) => e.classList.remove("active"));
        b.classList.add("active");
        document.getElementById(b.dataset.tab).classList.add("active");
      }});
    }});
    function updateSim() {{
      const ev = Number(document.getElementById("evSlider").value);
      const ret = Number(document.getElementById("retSlider").value);
      const ttl = Number(document.getElementById("ttlSlider").value);
      document.getElementById("evVal").textContent = ev;
      document.getElementById("retVal").textContent = ret + "%";
      document.getElementById("ttlVal").textContent = ttl + " min";
      const dupes = Math.round(ev * (ret / 100));
      const leakRatio = ttl < 15 ? 0.92 : ttl < 60 ? 0.45 : ttl < 180 ? 0.25 : 0.0;
      const leaks = Math.round(dupes * leakRatio);
      const prevented = dupes - leaks;
      const rate = dupes > 0 ? ((prevented / dupes) * 100).toFixed(1) : "100.0";
      document.getElementById("outPrev").textContent = prevented;
      document.getElementById("outLeaks").textContent = leaks;
      document.getElementById("outRate").textContent = rate + "%";
    }}
    ["evSlider", "retSlider", "ttlSlider"].forEach((id) => {{
      document.getElementById(id).addEventListener("input", updateSim);
    }});
    updateSim();
    document.getElementById("copyBtn").addEventListener("click", () => {{
      navigator.clipboard.writeText(document.getElementById("cliCmd").textContent);
      const b = document.getElementById("copyBtn");
      b.textContent = "Copied!";
      setTimeout(() => {{ b.textContent = "Copy"; }}, 1400);
    }});
  </script>
</body>
</html>
"""


def main() -> None:
    repo = Path(__file__).resolve().parents[1]
    m = json.loads((repo / "docs/metrics.json").read_text(encoding="utf-8"))
    (repo / "styles.css").write_text(render_css("docs/bg-orchid-moss.jpg"), encoding="utf-8")
    (repo / "index.html").write_text(render_html(m, "docs/", "styles.css"), encoding="utf-8")
    (repo / "docs/styles.css").write_text(render_css("bg-orchid-moss.jpg"), encoding="utf-8")
    (repo / "docs/index.html").write_text(render_html(m, "", "styles.css"), encoding="utf-8")
    print("Built interactive glassmorphic GitHub Pages at / and docs/.")


if __name__ == "__main__":
    main()
