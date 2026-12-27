# ClinicPilot

A responsive clinic-front-desk demo with a Vercel serverless chat endpoint.

## Deploy
- Vercel project root: `clinicpilot-demo`
- Static entry: `index.html`
- API endpoint: `/api/chat`

## AI provider
The API supports Google's Gemini Developer API using the server-side environment variable `GEMINI_API_KEY`. The selected model is `gemini-3.5-flash-lite`. Without the key, the endpoint runs a deterministic, fictional-clinic demo fallback and the UI displays DEMO MODE. No secret is included in source control.

Google AI Studio may offer a no-cost API tier with usage limits; availability and data-use terms can change. Check the current terms before enabling it. Free-tier content may be used to improve Google's products. Do not send real patient data through this demo.

## Safety and limitations
- Fictional clinic profile only; no real clinic is represented.
- No diagnosis, treatment, medication advice, report interpretation or clinical triage.
- Urgent phrases are directed to local emergency services.
- Personal data and health-related inputs are rejected by basic pattern checks.
- No patient chat or appointment information is stored.
- Appointment slot preview is local to the browser and never submits or books anything.
- A production clinic deployment requires clinic-approved content, a privacy/security review, a secure appointment integration and staff handover.
