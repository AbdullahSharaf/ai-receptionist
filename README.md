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

## Validate the blueprint

The [Python validator](scripts/check_blueprint.py) checks that each tool in the table above has exactly one matching route. It also checks that each route contains a webhook response and that each response template pairs a nonempty result with the incoming tool call ID. A change in capitalization, such as renaming `VoidScheduledVisit` to `voidScheduledVisit`, will fail validation.

Run both commands from the repository root with Python 3. They use the standard library and need no credentials or live services.

```sh
python3 -m unittest discover -s tests
python3 scripts/check_blueprint.py
```

The first command runs the [validator tests](tests/test_blueprint.py). The second checks the actual Make blueprint. The [GitHub Actions workflow](.github/workflows/check-blueprint.yml) runs both on pushes and pull requests. To verify live bookings, emails, and payment links, follow the [setup and test guide](docs/setup.md).

## Repository contents

- [Make scenario blueprint](make/receptionist.blueprint.json) — the five workflow routes, with account bindings removed.
- [Vapi system prompt](vapi/system-prompt.md) — Riley’s original demo persona, call flow, and example clinic policies.
- [Setup and test guide](docs/setup.md) — connection settings, tool inputs, and checks before enabling the scenario.

This is a portfolio demo. The prompt mentions reminders, provider selection, and nurse transfers. The supplied scenario does not implement those features. Vapi tool definitions, voice settings, and phone-number configuration were not included in the source materials.
