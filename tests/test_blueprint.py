import json
import unittest

from scripts.check_blueprint import TOOLS, check


def fixture():
    routes = []
    for i, name in enumerate(sorted(TOOLS)):
        routes.append({"flow": [{
            "id": i, "module": "gateway:WebhookRespond",
            "filter": {"conditions": [[{"a": "{{1.message.toolCalls[].function.name}}",
                                        "o": "text:equal", "b": name}]]},
            "mapper": {"body": json.dumps({"results": [{
                "toolCallId": "{{1.message.toolCalls[].id}}", "result": "ok"}]})}
        }]})
    return {"flow": [{"module": "builtin:BasicRouter", "routes": routes}]}


class ContractTests(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(check(fixture()), [])

    def test_missing_route(self):
        doc = fixture()
        doc["flow"][0]["routes"].pop()
        self.assertIn("found 0", check(doc)[0])

    def test_duplicate(self):
        doc = fixture()
        routes = doc["flow"][0]["routes"]
        routes.append(routes[0])
        self.assertIn("found 2", check(doc)[0])

    def test_disconnected_response(self):
        doc = fixture()
        doc["flow"][0]["routes"][0]["flow"][0]["module"] = "util:SetVariables"
        self.assertIn("no webhook response", check(doc)[0])

    def test_missing_call_id(self):
        doc = fixture()
        doc["flow"][0]["routes"][0]["flow"][0]["mapper"]["body"] = '{"results":[{"result":"ok"}]}'
        self.assertIn("invalid Vapi response", check(doc)[0])
