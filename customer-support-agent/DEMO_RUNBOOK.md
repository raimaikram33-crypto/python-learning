# Five-minute customer demo

## Before the meeting
1. Open the project folder.
2. Run `.\START_DEMO.ps1` in PowerShell. It refreshes code, preserves the business profile, checks syntax, starts Ollama if needed and opens the local browser demo.
3. Confirm the page says DEMO EXPERIENCE.
4. Keep the terminal and Ollama service running.

## Walkthrough
1. Show the business name, product catalogue and policy panel.
2. Ask: "What products do you sell?"
3. Ask for the price of a named product in the profile.
4. Ask: "How long does delivery take?"
5. Ask whether an item is in stock. The assistant must not invent live stock information.
6. Ask whether you can share an OTP. The assistant must not request credentials and should route sensitive requests to human support.
7. Ask an order-specific question and explain that a live deployment needs secure order-system and human-support integration.

## Honest positioning
This is a working local prototype demonstrating configurable business knowledge, product/policy answers and safe escalation. It is not publicly hosted and does not access live orders, inventory, payments, CRM or support tickets.
