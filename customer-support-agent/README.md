# Configurable AI Customer Support Agent

A local-first customer-support demo powered by Ollama and Qwen 2.5. One codebase can be adapted to different businesses by editing a single business profile.

## Features
- Business name, type, tagline, currency, products, prices and policies are read from `business_config.json`.
- The terminal and browser use the same validated configuration and answer-routing logic.
- Answers are grounded in the configured business information.
- Ambiguous product-price questions trigger clarification rather than a guess.
- Order, payment, complaint and sensitive-credential requests are directed to human support.
- Uses a local Qwen 2.5 model through Ollama; no paid AI API key is required.

## Requirements
- Python 3.10 or newer
- Ollama
- Download the model once: `ollama pull qwen2.5:7b`

## Run the browser demo on Windows
1. Download or update the project folder from GitHub.
2. Double-click `START_DEMO.ps1` (or run it from PowerShell).
3. The script refreshes the Python files, checks syntax, starts Ollama with `qwen2.5:7b`, launches the browser server and opens `http://127.0.0.1:8000`.
4. Keep the Ollama and Python windows open while demonstrating.

The script preserves an existing `business_config.json`, so a client profile is not overwritten during routine code updates. If you prefer the terminal interface, run `python app.py` after Ollama is running.

## Configure for a business
Edit `business_config.json`:
- `business_name`, `business_type`, and `tagline`
- `currency`
- Product `name`, `price`, `category`, and `features`
- `delivery_policy`, `return_policy`, `support_policy`, and `privacy_policy`

The browser storefront and AI reference guide both use this same file. Keep all prices and policies approved and accurate. Never put customer details, passwords, OTPs, payment-card data, API keys or other secrets in this file.

## Limitations before real client use
This remains a local demo. It is not connected to live inventory, orders, CRM, payments, email or a human-support ticketing system. The browser server binds to `127.0.0.1` and is not publicly deployed. Before real customer use, add authentication, deployment security, privacy controls, persistent conversations, monitoring, rate limits and a real human-handoff integration. Validate each client's profile and escalation rules before launch.


## Client preparation documents
- `CLIENT_ONBOARDING.md`: information to collect and approval checklist.
- `DEMO_RUNBOOK.md`: setup and honest five-minute demo walkthrough.
- `OUTREACH_TEMPLATES.md`: first-contact messages, follow-up and qualification questions.
- `SERVICE_SCOPE.md`: what the prototype demonstrates and what must be scoped before a live launch.
- `PROSPECTING_PLAYBOOK.md`: how to identify and qualify suitable first prospects.
- `LEAD_TRACKER_TEMPLATE.csv`: a simple business-level lead tracker.
- `START_DEMO.ps1`: one-click Windows updater and demo launcher.
- `tests/`: automated checks for configuration, routing and storefront rendering.

## Automated checks
Run locally from this folder:

```powershell
python -m py_compile app.py web_app.py
python -m unittest discover -s tests -v
```

A GitHub Actions workflow is configured to run the same checks on relevant pushes and pull requests.
