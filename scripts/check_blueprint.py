"""Check the routing contract between the receptionist's Vapi tools and Make."""
import argparse
import json
import sys
from pathlib import Path

TOOLS = {"verifyVisitSlot", "reserveVisit", "modifyScheduledVisit",
         "VoidScheduledVisit", "ProcessClientPayment"}


def modules(flow):
    for module in flow:
        yield module
        for route in module.get("routes", []):
            yield from modules(route["flow"])


def check(document):
    errors = []
    found = []
    for module in modules(document["flow"]):
        for route in module.get("routes", []):
            branch = route["flow"]
            if not branch:
                continue
            groups = branch[0].get("filter", {}).get("conditions", [])
            names = {c.get("b") for group in groups for c in group
                     if c.get("a") == "{{1.message.toolCalls[].function.name}}"
                     and c.get("o") == "text:equal"}
            if not names:
                continue
            found.extend(names)
            responses = [m for m in modules(branch) if m["module"] == "gateway:WebhookRespond"]
            if not responses:
                errors.append(f"{sorted(names)} has no webhook response")
            for response in responses:
                try:
                    body = json.loads(response["mapper"]["body"])
                    results = body["results"]
                    valid = isinstance(results, list) and any(
                        isinstance(r, dict) and r.get("toolCallId") == "{{1.message.toolCalls[].id}}"
                        and isinstance(r.get("result"), str) and r["result"].strip()
                        for r in results)
                except (ValueError, TypeError, KeyError):
                    valid = False
                if not valid:
                    errors.append(f"Module {response['id']} has an invalid Vapi response template")
    for name in sorted(TOOLS | set(found)):
        expected = int(name in TOOLS)
        if found.count(name) != expected:
            errors.append(f"{name}: expected {expected} route(s), found {found.count(name)}")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("blueprint", nargs="?", type=Path,
                        default=Path("make/receptionist.blueprint.json"))
    args = parser.parse_args()
    try:
        errors = check(json.loads(args.blueprint.read_text(encoding="utf-8")))
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        errors = [f"Cannot validate {args.blueprint}: {exc}"]
    for error in errors:
        print(error, file=sys.stderr)
    if not errors:
        print("All five tool routes and their webhook response templates passed.")
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
