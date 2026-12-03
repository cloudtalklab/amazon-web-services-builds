"""
Tiny agent loop for Amazon Web Services (learning baseline, not production).

The loop:
  1. Load recent memory for the session (DynamoDB).
  2. Ask the model what to do next (Amazon Bedrock Converse API with tools).
  3. If the model asks for a SAFE tool, run it and loop again.
  4. If the model asks for a RISKY tool (anything that sends or posts),
     do NOT run it. Save a pending approval and notify a human (SNS).
  5. Only a separate, explicit "approve" call can execute the risky action.

Run locally with no cloud at all:
    python agent.py --local "Remind me what time it is and email Sam a hello"
"""

from __future__ import annotations

import argparse
import json
import os
import time
import uuid
from datetime import datetime, timezone

MAX_STEPS = 6  # hard stop so a confused model can't loop forever (cost control)

SYSTEM_PROMPT = (
    "You are a helpful assistant. Use tools when they help. "
    "You may propose sending a message, but a human must approve it first."
)

# ---------------------------------------------------------------------------
# Tools. Each tool is flagged safe or risky. Risky tools always need approval.
# ---------------------------------------------------------------------------


def get_current_time(_: dict) -> dict:
    return {"utc_time": datetime.now(timezone.utc).isoformat(timespec="seconds")}


def send_message(args: dict) -> dict:
    # In a real build this would call SES, Slack, etc. Here we just pretend.
    print(f"[SENT] to={args.get('to')} body={args.get('body')!r}")
    return {"status": "sent", "to": args.get("to")}


TOOLS = {
    "get_current_time": {
        "fn": get_current_time,
        "risky": False,
        "description": "Get the current UTC time.",
        "schema": {"type": "object", "properties": {}},
    },
    "send_message": {
        "fn": send_message,
        "risky": True,  # anything that sends, posts, buys or deletes is risky
        "description": "Send a short message to a person. Requires human approval.",
        "schema": {
            "type": "object",
            "properties": {
                "to": {"type": "string", "description": "Recipient address"},
                "body": {"type": "string", "description": "Message text"},
            },
            "required": ["to", "body"],
        },
    },
}


def bedrock_tool_config() -> dict:
    return {
        "tools": [
            {
                "toolSpec": {
                    "name": name,
                    "description": t["description"],
                    "inputSchema": {"json": t["schema"]},
                }
            }
            for name, t in TOOLS.items()
        ]
    }


# ---------------------------------------------------------------------------
# Memory and approvals. DynamoDB in the cloud, a dict when running locally.
# Single-table design: pk = SESSION#<id> or APPROVAL#<id>, sk = timestamp/meta.
# ---------------------------------------------------------------------------


class LocalStore:
    def __init__(self) -> None:
        self.items: dict[tuple[str, str], dict] = {}

    def put(self, item: dict) -> None:
        self.items[(item["pk"], item["sk"])] = item

    def get(self, pk: str, sk: str) -> dict | None:
        return self.items.get((pk, sk))

    def query(self, pk: str, limit: int = 20) -> list[dict]:
        rows = [v for (p, _), v in sorted(self.items.items()) if p == pk]
        return rows[-limit:]


class DynamoStore:
    def __init__(self, table_name: str) -> None:
        import boto3
        from boto3.dynamodb.conditions import Key

        self._key = Key
        self.table = boto3.resource("dynamodb").Table(table_name)

    def put(self, item: dict) -> None:
        item = dict(item, ttl=int(time.time()) + 30 * 24 * 3600)  # expire after 30 days
        self.table.put_item(Item=item)

    def get(self, pk: str, sk: str) -> dict | None:
        return self.table.get_item(Key={"pk": pk, "sk": sk}).get("Item")

    def query(self, pk: str, limit: int = 20) -> list[dict]:
        resp = self.table.query(
            KeyConditionExpression=self._key("pk").eq(pk),
            ScanIndexForward=False,
            Limit=limit,
        )
        return list(reversed(resp.get("Items", [])))


# ---------------------------------------------------------------------------
# Model clients. Bedrock in the cloud, a scripted fake model locally.
# ---------------------------------------------------------------------------


class BedrockModel:
    def __init__(self, model_id: str, guardrail_id: str = "", guardrail_version: str = "") -> None:
        import boto3

        self.client = boto3.client("bedrock-runtime")
        self.model_id = model_id
        self.guardrail = (
            {"guardrailIdentifier": guardrail_id, "guardrailVersion": guardrail_version or "DRAFT"}
            if guardrail_id
            else None
        )

    def converse(self, messages: list[dict]) -> dict:
        kwargs = {
            "modelId": self.model_id,
            "system": [{"text": SYSTEM_PROMPT}],
            "messages": messages,
            "toolConfig": bedrock_tool_config(),
            "inferenceConfig": {"maxTokens": 800, "temperature": 0.2},
        }
        if self.guardrail:
            kwargs["guardrailConfig"] = self.guardrail
        return self.client.converse(**kwargs)["output"]["message"]


class FakeModel:
    """Pretends to be a model so you can see the loop without any cloud account."""

    def converse(self, messages: list[dict]) -> dict:
        tool_results = [
            c for m in messages if m["role"] == "user" for c in m["content"] if "toolResult" in c
        ]
        if not tool_results:
            return {"role": "assistant", "content": [
                {"toolUse": {"toolUseId": "t1", "name": "get_current_time", "input": {}}}]}
        if len(tool_results) == 1:
            return {"role": "assistant", "content": [
                {"toolUse": {"toolUseId": "t2", "name": "send_message",
                             "input": {"to": "sam@example.com", "body": "Hello from my agent!"}}}]}
        return {"role": "assistant", "content": [{"text": "Done. The message is waiting for your approval."}]}


# ---------------------------------------------------------------------------
# Approval notifier. SNS in the cloud, print locally.
# ---------------------------------------------------------------------------


def notify_approver(approval: dict, topic_arn: str | None) -> None:
    text = (
        f"Approval needed ({approval['approval_id']}):\n"
        f"Tool: {approval['tool']}\nInput: {json.dumps(approval['input'])}\n"
        f"Approve by invoking the function with "
        f'{{"action": "approve", "approval_id": "{approval["approval_id"]}"}}'
    )
    if topic_arn:
        import boto3

        boto3.client("sns").publish(TopicArn=topic_arn, Subject="Agent approval needed", Message=text)
    else:
        print("[APPROVAL NEEDED]\n" + text)


# ---------------------------------------------------------------------------
# The loop itself.
# ---------------------------------------------------------------------------


def run_agent(user_text: str, session_id: str, model, store, topic_arn: str | None = None) -> str:
    pk = f"SESSION#{session_id}"
    history = [json.loads(r["message"]) for r in store.query(pk)]
    messages = history + [{"role": "user", "content": [{"text": user_text}]}]

    for _ in range(MAX_STEPS):
        reply = model.converse(messages)
        messages.append(reply)

        tool_calls = [c["toolUse"] for c in reply["content"] if "toolUse" in c]
        if not tool_calls:
            break  # model gave a final answer

        results = []
        for call in tool_calls:
            tool = TOOLS.get(call["name"])
            if tool is None:
                output = {"error": f"unknown tool {call['name']}"}
            elif tool["risky"]:
                approval = {
                    "approval_id": str(uuid.uuid4()),
                    "tool": call["name"],
                    "input": call["input"],
                }
                store.put({"pk": f"APPROVAL#{approval['approval_id']}", "sk": "META",
                           "status": "PENDING", **approval})
                notify_approver(approval, topic_arn)
                output = {"status": "pending_human_approval", "approval_id": approval["approval_id"]}
            else:
                output = tool["fn"](call["input"])
            results.append({"toolResult": {"toolUseId": call["toolUseId"], "content": [{"json": output}]}})
        messages.append({"role": "user", "content": results})
    else:
        messages.append({"role": "assistant", "content": [{"text": "Stopped: step limit reached."}]})

    # Save only the new turns to memory.
    for i, m in enumerate(messages[len(history):]):
        store.put({"pk": pk, "sk": f"{time.time_ns()}#{i:03d}", "message": json.dumps(m)})

    final = messages[-1]["content"]
    return " ".join(c.get("text", "") for c in final).strip()


def approve(approval_id: str, store) -> dict:
    item = store.get(f"APPROVAL#{approval_id}", "META")
    if not item or item["status"] != "PENDING":
        return {"error": "no pending approval with that id"}
    result = TOOLS[item["tool"]]["fn"](item["input"])
    store.put(dict(item, status="APPROVED", approved_at=datetime.now(timezone.utc).isoformat()))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--local", action="store_true", help="use a fake model and in-memory store")
    parser.add_argument("text", nargs="?", default="What time is it? Then say hello to Sam.")
    a = parser.parse_args()

    if a.local:
        store, model = LocalStore(), FakeModel()
    else:
        store = DynamoStore(os.environ["MEMORY_TABLE"])
        model = BedrockModel(os.environ["MODEL_ID"])

    print("Agent:", run_agent(a.text, "demo", model, store))
    pending = [v for (p, _), v in getattr(store, "items", {}).items() if p.startswith("APPROVAL#")]
    if a.local and pending:
        answer = input("Approve this send? [y/N] ").strip().lower()
        print(approve(pending[0]["approval_id"], store) if answer == "y" else "Not sent.")
