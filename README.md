# LaunchShield MCP Server (`launchshield-mcp`)

Zero-dependency Python stdio MCP server for **LaunchShield** ([https://audit.ii-x.com](https://audit.ii-x.com)) — run a 25-point deterministic website launch readiness audit right inside **Cursor, Claude Desktop, Windsurf, or any MCP agent**.

[![LaunchShield Live](https://audit.ii-x.com/api/v1/badge.svg?score=97&grade=A&label=LaunchShield)](https://audit.ii-x.com/r/d2a637757fd8)

<a href="https://glama.ai/mcp/servers/iix-ai/launchshield-mcp">
  <img width="380" height="200" src="https://glama.ai/mcp/servers/iix-ai/launchshield-mcp/badge" alt="LaunchShield MCP server" />
</a>

> **Live Dogfood Proof**: Auditing our own SaaS (`einvoice.ii-x.com`) caught 7 real bugs (missing CSP, missing `/terms` & `/refund`, 0 `<h1>` tags, 81-char title) — raising its live score from **[69/100 Grade C](https://audit.ii-x.com/r/1e564184f849)** to **[100/100 Grade A](https://audit.ii-x.com/r/74870d384c8c)** in 15 minutes.

## What It Checks (25 Deterministic Rules, 0 LLM Hallucinations)
1. **Security & Vibe-Code Leak Hygiene**: HTTPS, HSTS, CSP, `X-Content-Type-Options`, clickjacking protection, exposed `/.env` & `/.git/HEAD`, hardcoded Stripe/Creem/OpenAI/GitHub/AWS/Supabase secrets in HTML.
2. **Payment & Store Approval Readiness (Creem / Stripe / Paddle)**: Privacy Policy, Terms of Service, Refund Policy, visible Support contact, transparent Pricing signals.
3. **EAA / WCAG 2.1 Accessibility Basics**: `<html lang>`, zoom-friendly viewport, image `alt` coverage, single `<h1>`.
4. **AI Search / GEO Visibility**: `/llms.txt`, `/robots.txt` AI crawler permissions (`GPTBot`, `PerplexityBot`, `ClaudeBot`), JSON-LD structured data, OpenGraph tags, canonical URL.
5. **Core SEO & Speed**: `<title>` & `<meta description>` bounds, `/sitemap.xml`, initial TTFB latency.

## Quick Install

```bash
pip install "git+https://github.com/iix-ai/launchshield-mcp.git"
```

## MCP Configuration (Claude Desktop / Cursor)

```json
{
  "mcpServers": {
    "launchshield": {
      "command": "launchshield-mcp"
    }
  }
}
```

Works immediately **with no API key** for unlimited free 25-point scans (includes top 2 remediation snippets, shareable `/r/{id}` report URL, and live README SVG badge). Optional `$19` one-time Fix Pack or `$49` Agency 10-Audit Pack at [https://audit.ii-x.com/#pricing](https://audit.ii-x.com/#pricing) unlocks all 25 copy-paste remediation code snippets and printable white-label HTML/PDF client reports.

## Exposed MCP Tools
- `launchshield_audit_url(url, unlock_key?)` — Audit any public URL and return score (0–100), grade (A–F), 5-pillar breakdown, shareable report URL, and SVG badge Markdown.
- `launchshield_get_report(report_id, unlock_key?)` — Retrieve a previously generated report.

## Links
- Live Web Auditor: https://audit.ii-x.com
- API Docs: https://audit.ii-x.com/docs
- Partner Program (40% Affiliate): https://audit.ii-x.com/partners
- License: MIT
