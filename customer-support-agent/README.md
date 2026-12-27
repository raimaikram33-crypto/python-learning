# Configurable AI Customer Support Agent

A local-first customer-support demo powered by Ollama and Qwen 2.5. One codebase can be adapted to different businesses by editing a single business profile.

## Project links
- Public service website: https://supportpilot-site-raimaikram33-2589.vercel.app
- Website source: https://github.com/raimaikram33-crypto/python-learning/tree/main/customer-support-agent/site
- Repository folder: https://github.com/raimaikram33-crypto/python-learning/tree/main/customer-support-agent
- Main browser app: https://github.com/raimaikram33-crypto/python-learning/blob/main/customer-support-agent/web_app.py
- Business profile: https://github.com/raimaikram33-crypto/python-learning/blob/main/customer-support-agent/business_config.json

The public service website is live at https://supportpilot-site-raimaikram33-2589.vercel.app. It explains the service and its current limitations; it is not an interactive agent demo. The browser-based agent prototype still runs locally at `http://127.0.0.1:8000`.

## Features
- Business name, type, tagline, currency, products, prices and policies are read from `business_config.json`.
- Terminal and browser interfaces use the same validated configuration and answer-routing logic.
- Answers are grounded in the configured business information.
- Ambiguous product-price questions trigger clarification rather than a guess.
- Order, payment, complaint and sensitive-credential requests are directed to human support.
- Local Qwen inference through Ollama; no paid AI API subscription is required.

## Requirements
- Windows, Python 3.10 or newer
- Ollama
- Model `qwen2.5:7b` (the launcher downloads it if it is missing)

## Run the demo
1. Download the repository ZIP from https://github.com/raimaikram33-crypto/python-learning/archive/refs/heads/main.zip.
2. Extract it.
3. Open the `customer-support-agent` folder in PowerShell.
4. Run `powershell -ExecutionPolicy Bypass -File .\START_DEMO.ps1`.
5. The launcher updates the app files from GitHub, preserves your local business profile, checks Python syntax, starts Ollama if needed, downloads the model only if missing, and opens the local demo page.

Keep the PowerShell window open while demonstrating. Stop the web server with Ctrl+C.

## Configure a business
Edit `business_config.json` using information approved by that business:
- `business_name`, `business_type`, and `tagline`
- `currency`
- Product `name`, `price`, `category`, and `features`
- `delivery_policy`, `return_policy`, `support_policy`, and `privacy_policy`

Never put customer details, passwords, OTPs, payment-card data, API keys or other secrets in this file.

## Client preparation pack
- `CLIENT_ONBOARDING.md`: information to collect and client approval checklist.
- `DEMO_RUNBOOK.md`: five-minute demo walkthrough.
- `OUTREACH_TEMPLATES.md`: first-contact and follow-up messages.
- `SERVICE_SCOPE.md`: demonstrated features and honest limitations.
- `PROSPECTING_PLAYBOOK.md`: how to identify and qualify suitable prospects.
- `LEAD_TRACKER_TEMPLATE.csv`: starter tracker prefilled with nine Pakistan prospect candidates.
- `PROSPECTS_PAKISTAN.md`: researched first-prospect shortlist with official contact routes and fit notes.
- `site/`: public SupportPilot service website. A tailored agent demo is intentionally prepared only after a prospect responds and their workflow is understood.
- `START_DEMO.ps1`: one-command Windows demo launcher.
- `tests/`: automated checks for configuration and routing.

## Automated checks
Run from this folder:

```powershell
python -m py_compile app.py web_app.py
python -m unittest discover -s tests -v
```

GitHub Actions runs these checks automatically on relevant pushes and pull requests.

## Limitations before real client use
The customer-support agent remains a local prototype. The public website is informational only; it does not host the agent or expose a live demo. The agent is not connected to live inventory, orders, CRM, payments, email or a human-support ticketing system. The server binds to `127.0.0.1`. Before any real customer deployment, add authentication, deployment security, privacy controls, persistent conversations, monitoring, rate limits and a real human-handoff integration. Validate every client's profile and escalation rules before launch.
