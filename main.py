import json
import os
import sys

from dotenv import load_dotenv
from groq import Groq

load_dotenv()
MODEL = "openai/gpt-oss-20b"

# Fake database
ORDERS = {
    "A123": {"status": "Shipped", "item": "Wireless Mouse", "eta": "2 days"},
    "A124": {"status": "Processing", "item": "Keyboard", "eta": "5 days"},
    "A125": {"status": "Delivered", "item": "USB Cable", "eta": None},
    "A126": {"status": "Cancelled", "item": "Headphones", "eta": None},
    "A127": {"status": "Out for delivery", "item": "Laptop Stand", "eta": "today"},
}


def lookup_order_status(order_id: str) -> dict:
    order_id = order_id.strip().upper()
    if order_id not in ORDERS:
        return {"order_id": order_id, "status": "not found"}
    return {"order_id": order_id, **ORDERS[order_id]}


# Tool schema: this tells the model what it can call
TOOLS = [{
    "type": "function",
    "function": {
        "name": "lookup_order_status",
        "description": "Get the current status of a customer order by its order ID.",
        "parameters": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string", "description": "Order ID, e.g. A123"}
            },
            "required": ["order_id"],
        },
    },
}]

AVAILABLE = {"lookup_order_status": lookup_order_status}


def ask(client, question: str) -> str:
    messages = [
        {"role": "system", "content": "You are an order support assistant. Use the tool "
         "for order status. Never guess. If the order is not found, say so."},
        {"role": "user", "content": question},
    ]

    # Request 1: the model decides whether to call the tool
    response = client.chat.completions.create(
        model=MODEL, messages=messages, tools=TOOLS, tool_choice="auto"
    )
    print("--- RAW RESPONSE 1 ---")
    print(response.model_dump_json(indent=2))

    reply = response.choices[0].message
    if not reply.tool_calls:
        return reply.content

    messages.append({
        "role": "assistant",
        "tool_calls": [call.model_dump() for call in reply.tool_calls],
    })

    # Glue code: run each requested function and send the result back
    for call in reply.tool_calls:
        name = call.function.name
        args = json.loads(call.function.arguments)
        result = AVAILABLE[name](**args)
        print(f"--- TOOL: {name}({args}) -> {result}")
        messages.append({
            "role": "tool",
            "tool_call_id": call.id,
            "content": json.dumps(result),
        })

    # Request 2: the model writes the final answer from the tool result
    final = client.chat.completions.create(model=MODEL, messages=messages, tools=TOOLS)
    return final.choices[0].message.content


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "What's the status of order A123?"
    client = Groq(api_key=os.environ["GROQ_API_KEY"])
    print("--- FINAL ANSWER ---")
    print(ask(client, question))
