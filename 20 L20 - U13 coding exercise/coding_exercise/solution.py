"""U13 coding exercise: send the tool result back.

Claude never runs your code. It answers with stop_reason "tool_use" and a tool_use block like
TOOL_USE_BLOCK below. Your program runs the tool, then sends the result back in the next USER turn
as a tool_result block with the SAME id.

Everything here is self-contained: standard library only, no network, no Anthropic SDK.
"""
import json
from datetime import date

# ------------------------------------------------------------------ the (fake) Acme Home store
TODAY = date(2026, 11, 15)            # fixed so every run prints the same dates

ORDERS = {
    "A-1042": {"item": "countertop blender", "category": "small_appliance", "total_usd": 129.0,
               "status": "delivered", "delivered": date(2026, 10, 6)},
    "A-1057": {"item": "gooseneck electric kettle", "category": "small_appliance", "total_usd": 59.0,
               "status": "delivered", "delivered": date(2026, 10, 28)},
}


def get_order(order_id):
    """The tool. Your code runs this, not Claude. Raises KeyError for an unknown order."""
    o = ORDERS[order_id]
    days = (TODAY - o["delivered"]).days if o["delivered"] else None
    return {"order_id": order_id, "item": o["item"], "category": o["category"], "total_usd": o["total_usd"],
            "status": o["status"], "delivered_on": o["delivered"].isoformat() if o["delivered"] else None,
            "days_since_delivery": days}


# ------------------------------------------------------------------ what Claude sent (stop_reason: "tool_use")
TOOL_USE_BLOCK = {
    "type": "tool_use",
    "id": "toolu_01D7FLrfh4GYq7yT1ULFeyMV",
    "name": "get_order",
    "input": {"order_id": "A-1057"},
}


def build_tool_result_message(tool_use_block, result):
    """Return the user turn that answers tool_use_block with a successful result."""
    return {
        "role": "user",
        "content": [{
            "type": "tool_result",
            "tool_use_id": tool_use_block["id"],      # same id, never hardcoded
            "content": json.dumps(result),
        }],
    }


def build_error_message(tool_use_block, error_text):
    """Return the user turn for a FAILED tool call: same shape, content=error_text, plus "is_error": True."""
    return {
        "role": "user",
        "content": [{
            "type": "tool_result",
            "tool_use_id": tool_use_block["id"],
            "content": str(error_text),
            "is_error": True,
        }],
    }


if __name__ == "__main__":
    block = TOOL_USE_BLOCK
    print(json.dumps(build_tool_result_message(block, get_order(block["input"]["order_id"])), indent=2))
    print(json.dumps(build_error_message(block, "No order A-1057 on this customer's account. Ask the customer to "
                                                "check the ID, or call list_recent_orders."), indent=2))
