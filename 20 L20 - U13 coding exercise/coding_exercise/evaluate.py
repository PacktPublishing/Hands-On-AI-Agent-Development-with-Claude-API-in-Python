import copy
import json
import random
import string
import unittest

from exercise import TOOL_USE_BLOCK, build_error_message, build_tool_result_message, get_order


def random_block(order_id="A-1057"):
    tid = "toolu_" + "".join(random.choice(string.ascii_letters + string.digits) for _ in range(24))
    return {"type": "tool_use", "id": tid, "name": "get_order", "input": {"order_id": order_id}}


class Evaluate(unittest.TestCase):
    def ok_message(self, block=TOOL_USE_BLOCK):
        msg = build_tool_result_message(block, get_order(block["input"]["order_id"]))
        self.assertIsInstance(msg, dict, "build_tool_result_message must return a dict (the message).")
        return msg

    def only_block(self, msg):
        self.assertIsInstance(msg.get("content"), list, "'content' must be a LIST of blocks, e.g. [{...}].")
        self.assertEqual(len(msg["content"]), 1, "Send exactly one block: the tool_result. No text block.")
        block = msg["content"][0]
        self.assertIsInstance(block, dict, "Each content block must be a dict.")
        return block

    # ---------------------------------------------------------------- the success message
    def test_role_is_user(self):
        self.assertEqual(self.ok_message().get("role"), "user", "Tool results go back in a 'user' turn.")

    def test_single_tool_result_first(self):
        block = self.only_block(self.ok_message())
        self.assertEqual(block.get("type"), "tool_result", "The first (and only) block must be a tool_result.")

    def test_id_matches_exactly(self):
        block = self.only_block(self.ok_message())
        self.assertEqual(block.get("tool_use_id"), TOOL_USE_BLOCK["id"],
                         "tool_use_id must be copied exactly from the tool_use block's id.")

    def test_works_for_any_id(self):
        for _ in range(3):
            b = random_block(random.choice(["A-1042", "A-1057"]))
            block = self.only_block(self.ok_message(b))
            self.assertEqual(block.get("tool_use_id"), b["id"],
                             "Read the id from the tool_use block you're given; don't hardcode it.")

    def test_content_is_json_string_of_result(self):
        block = self.only_block(self.ok_message())
        self.assertIsInstance(block.get("content"), str, "The tool's output must be a string: use json.dumps(result).")
        data = json.loads(block["content"])
        self.assertEqual(data, get_order("A-1057"), "content should be the tool's result, JSON-encoded.")
        self.assertEqual(data["item"], "gooseneck electric kettle")
        self.assertEqual(data["total_usd"], 59.0)
        self.assertEqual(data["delivered_on"], "2026-10-28")
        self.assertEqual(data["days_since_delivery"], 18)

    def test_success_has_no_is_error(self):
        block = self.only_block(self.ok_message())
        self.assertFalse(block.get("is_error", False), "A successful result must not be marked is_error.")

    def test_does_not_modify_input_block(self):
        b = random_block()
        before = copy.deepcopy(b)
        build_tool_result_message(b, get_order("A-1057"))
        build_error_message(b, "oops")
        self.assertEqual(b, before, "Don't change the tool_use block you were given; build a new message.")

    # ---------------------------------------------------------------- the error message
    def test_error_message_shape(self):
        b = random_block("A-9999")
        text = "No order A-9999 on this customer's account. Ask the customer to check the ID, or call list_recent_orders."
        msg = build_error_message(b, text)
        self.assertIsInstance(msg, dict, "build_error_message must return a dict (the message).")
        self.assertEqual(msg.get("role"), "user", "Error results also go back in a 'user' turn.")
        block = self.only_block(msg)
        self.assertEqual(block.get("type"), "tool_result", "A failed tool still gets a tool_result block.")
        self.assertEqual(block.get("tool_use_id"), b["id"], "The error result must use the same tool_use_id.")
        self.assertIs(block.get("is_error"), True, "Mark the failed result with \"is_error\": True.")
        self.assertEqual(block.get("content"), text, "Pass error_text through unchanged as the content.")


if __name__ == "__main__":
    unittest.main()
