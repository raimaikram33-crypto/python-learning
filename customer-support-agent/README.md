# NovaStore Customer Support Agent

A local-first AI customer-support demo powered by Ollama and Qwen 2.5.

## Features
- Answers product and policy questions using the approved business guide in `knowledge.txt`.
- Uses a local Qwen 2.5 model through Ollama; no paid AI API key is required.
- Asks customers to clarify which product they mean when a price question is ambiguous.
- Does not guess stock levels or other information missing from the business guide.
- Routes order, payment, complaint and sensitive-credential requests to a human-support message.
- Includes both a terminal version and a browser-based chat interface.

## Requirements
- Python 3.10 or newer
- Ollama for local AI responses
- Download the Ollama model once:

```powershell
ollama pull qwen2.5:7b
```

## Run the terminal version
Open PowerShell in this folder:

```powershell
python app.py
```

## Run the browser version
1. Keep Ollama running. If needed, open a separate PowerShell window and run:

```powershell
ollama run qwen2.5:7b
```

2. Open another PowerShell window in this folder and run:

```powershell
python web_app.py
```

3. Open this address in your browser:

```
http://127.0.0.1:8000
```

4. To stop the web server, return to its PowerShell window and press `Ctrl+C`.

## Customize the demo business
Edit `knowledge.txt` with the business's verified product details, prices and policies. Do not add customer passwords, OTPs, payment-card data or other secrets.

## Important limitations
- NovaStore is fictional sample data.
- This is a local demonstration, not a production deployment.
- It is not connected to a real store catalogue, stock system, CRM, order database, payment provider, email inbox or human-support ticketing system.
- The browser server binds to `127.0.0.1` so it is only available on this computer by default.
- Before serving real customers, the project needs authentication, deployment security, privacy controls, persistent conversation storage, monitoring, rate limits, a real human handoff integration and client-specific testing.
