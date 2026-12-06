# Set up a test run

Use a test calendar, Stripe test mode, a mailbox you control, and fictional caller details. Keep the scenario disabled until its destinations and filters have been reviewed.

## Connect the accounts

1. Import [the blueprint](../make/receptionist.blueprint.json) into a new Make scenario. In module 1 create a new custom webhook. Keep its URL private. Account bindings and exported module setup metadata have been removed. Capture a synthetic tool call so Make can learn the incoming payload structure.
2. Connect the Cal.com HTTP modules (4, 13, 62, 26, 28, 31, 34) to your own API credential. In modules 13 and 62 replace the event type ID placeholder, `0`, with the same test event type ID. Module 62 embeds the ID as a number in the JSON body.
3. Connect OpenAI in modules 12 and 14, Gmail in 18, 29, 35 and 59, and Stripe in 57 and 58. Confirm the selected OpenAI model is available to your account.
4. Create a Vapi assistant and copy in [the system prompt](../vapi/system-prompt.md). Configure five function tools with the exact names below, point them to the private Make webhook, and attach them to the assistant. Configure and verify request authentication before exposing a live workflow.
5. Run the Make scenario once in test mode. Trigger each tool separately from Vapi. Inspect the inbound message and module 24 mappings. The export reads both `message.toolCalls[]` and `message.toolCallList[]`. Remap fields if your payload supplies only one array. Confirm the response contains a `results` entry with the incoming tool call ID.

## Inputs used by each route

These names are reconstructed from the blueprint. They describe what Make reads and are not an export of the original Vapi tool schemas.

| Tool | Arguments consumed downstream |
| --- | --- |
| `verifyVisitSlot` | `RequestedOriginalTime` |
| `reserveVisit` | `RequestedOriginalTime`, `CustomerName`, `CustomerEmail` |
| `modifyScheduledVisit` | `CustomerName`, `CustomerEmail`, `RequestedNewTime` |
| `VoidScheduledVisit` | `CustomerName`, `CustomerEmail` |
| `ProcessClientPayment` | `CustomerName`, `CustomerEmail`, `PaymentTotal`, `TransactionDescription` |

Use timestamps with an explicit UTC offset. PaymentTotal is a numeric amount in US dollars. Make multiplies it by 100 for Stripe. The remaining inputs are strings. Module 24 also captures CustomerPhone and ServiceCategory, but the booking request does not use them.

## Verify the demo before taking calls

- **Availability.** Try a free time, an occupied time, and a time outside business hours. An empty booking window does not prove the event is bookable. Verify against event-type availability before offering a slot. Module 13 contains a malformed API version (`2024-13-08`); check the slots endpoint, version and response mapping against the [Cal.com API reference](https://cal.com/docs/api-reference/v2/introduction) before testing alternatives. In module 14 align the requested JSON keys with the `firstChoice` and `secondChoice` mappings in module 15.
- **Booking.** Create one test appointment and confirm the calendar, spoken result and email all show the same time. The export mixes Los Angeles time with a fixed UTC−8 attendee zone. Choose the intended business timezone throughout and test a daylight-saving date. Also test a booking rejection and ensure Riley does not announce success.
- **Changes and cancellations.** Test with two bookings for the same fictional attendee. The exported routes iterate over accepted matches and do not select a unique appointment. Before live use, verify the caller and require a single confirmed booking UID before either write. Module 34 also requests cancellation of subsequent recurring bookings. Disable that option for single-visit cancellation.
- **Payments.** Use a test price and your own email. Confirm the amount, currency, description, and checkout destination. For live use, derive prices from a trusted service catalog. An emailed link does not establish that payment succeeded.
- **Clinic wording.** Review all demo policies, remove requests for unnecessary health details, and remove unsupported promises before using the prompt with callers. Specify what the assistant should say if a tool fails or a human handoff is unavailable.
