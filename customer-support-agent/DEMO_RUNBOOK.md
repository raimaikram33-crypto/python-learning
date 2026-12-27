# Customer Demo Runbook

## Before the meeting
1. Use a copy of `business_config.json` populated only with facts the business has approved for demonstration.
2. Keep the Ollama service and `qwen2.5:7b` model running.
3. Start the browser demo with `python web_app.py`.
4. Open `http://127.0.0.1:8000` on the demo computer.
5. Verify that the displayed products and policies match the approved profile.
6. Use fictional sample questions only. Do not enter real customer records.

## Five-minute walkthrough
1. Show the business-branded product and support page.
2. Ask for a product's price and features.
3. Ask an ambiguous price question and show that it asks which product.
4. Ask about delivery and returns to demonstrate approved-policy answers.
5. Ask about live stock or an order status and show that the assistant does not pretend to have access.
6. Ask for human support and explain that a real handoff integration is a separate launch requirement.

## Say this clearly
"This is a working local prototype. It answers from your approved business information. It is not connected to your live orders, payments or inventory, and it is not yet installed on your public website. We would confirm your requirements and security arrangements before any live rollout."

## Do not claim
- Live order tracking, stock checking, refunds or payment processing
- Automatic ticket creation or email follow-up
- 24/7 availability or guaranteed response times
- Production deployment, compliance certification or guaranteed sales
