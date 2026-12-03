"""Lambda entry point for the orchestrator (learning baseline, not production).

Events it understands:
  {"text": "...", "session_id": "..."}              -> run the agent loop
  {"action": "approve", "approval_id": "..."}       -> execute an approved risky action
  EventBridge Scheduler sends {"text": "...", "session_id": "scheduled"} on a timer.
"""

import os

from agent import BedrockModel, DynamoStore, approve, run_agent

STORE = DynamoStore(os.environ["MEMORY_TABLE"])
MODEL = BedrockModel(
    os.environ["MODEL_ID"],
    os.environ.get("GUARDRAIL_ID", ""),
    os.environ.get("GUARDRAIL_VERSION", ""),
)


def lambda_handler(event, _context):
    if event.get("action") == "approve":
        return approve(event["approval_id"], STORE)

    # Third-party API keys (if any tool needs one) live in Secrets Manager.
    # Fetch them at call time with secretsmanager.get_secret_value(SecretId=os.environ["SECRET_ARN"]).
    answer = run_agent(
        event.get("text", "Give me a short daily summary."),
        event.get("session_id", "default"),
        MODEL,
        STORE,
        os.environ.get("APPROVAL_TOPIC_ARN"),
    )
    return {"answer": answer}
