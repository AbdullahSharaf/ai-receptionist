# AI Receptionist
A voice scheduling demo for Wellness Partners, a fictional clinic. Riley handles the conversation in Vapi. A Make scenario connects appointment requests to Cal.com, emails confirmations through Gmail, and creates Stripe payment links on request.

[Set up a test run](docs/setup.md)

## How a call works

Vapi sends a function call to a Make webhook. Make reads the function name, runs the matching route, and sends a result back to Vapi with the original tool call ID.

| Function called by Vapi | What the Make route does |
| --- | --- |
| `verifyVisitSlot` | Checks accepted bookings in a 30-minute window. If occupied, queries nearby slots and uses OpenAI to select alternatives. |
