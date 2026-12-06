# AI Receptionist
A voice scheduling demo for Wellness Partners, a fictional clinic. Riley handles the conversation in Vapi. A Make scenario connects appointment requests to Cal.com, emails confirmations through Gmail, and creates Stripe payment links on request.

[Set up a test run](docs/setup.md)

## How a call works

Vapi sends a function call to a Make webhook. Make reads the function name, runs the matching route, and sends a result back to Vapi with the original tool call ID.

| Function called by Vapi | What the Make route does |
| --- | --- |
| `verifyVisitSlot` | Checks accepted bookings in a 30-minute window. If occupied, queries nearby slots and uses OpenAI to select alternatives. |
| `reserveVisit` | Creates a Cal.com booking and emails the attendee. |
| `modifyScheduledVisit` | Looks up bookings by name and email, reschedules accepted matches, and emails an update. |
| `VoidScheduledVisit` | Looks up bookings by name and email, cancels accepted matches, and emails confirmation. |
| `ProcessClientPayment` | Creates a Stripe price and payment link, then emails the link. The caller completes checkout separately. |

## Repository contents

- [Make scenario blueprint](make/receptionist.blueprint.json) — the five workflow routes, with account bindings removed.
- [Vapi system prompt](vapi/system-prompt.md) — Riley’s original demo persona, call flow, and example clinic policies.
- [Setup and test guide](docs/setup.md) — connection settings, tool inputs, and checks before enabling the scenario.

This is a portfolio demo. The prompt mentions reminders, provider selection, and nurse transfers. The supplied scenario does not implement those features. Vapi tool definitions, voice settings, and phone-number configuration were not included in the source materials.
