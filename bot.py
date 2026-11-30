
from src.agent import agent


BUSINESS_TOOLS = {
    "inventory_search",
    "product_detail",
    "stock_live_check",
    "order_lookup",
    "workshop_search",
    "repair_cost_lookup",
}


def chat(session_id: str, user_message: str) -> dict:

    config = {
        "configurable": {
            "thread_id": session_id
        },
        "recursion_limit": 30,
    }

    # Retrieve previous conversation state
    previous_state = agent.get_state(config)

    previous_count = len(
        previous_state.values.get("messages", [])
    ) if previous_state is not None else 0

    # Send the new message to the agent
    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": user_message,
                }
            ]
        },
        config=config,
    )

    # Retrieve messages generated during this turn
    new_messages = result["messages"][previous_count:]

    # Collect tools called during this turn
    tools_called = []

    for msg in new_messages:
        if (
            getattr(msg, "type", None) == "tool"
            and getattr(msg, "name", None) in BUSINESS_TOOLS
        ):
            tools_called.append(msg.name)

    # Get the agent's structured response
    structured = result["structured_response"]

    # Return the actual decisions made by the agent
    return {
        "reply": structured.reply,
        "escalated": structured.escalated,
        "escalation_reason": structured.escalation_reason,
        "refused": structured.refused,
        "recommendation": structured.recommendation,
        "warranty_decision": structured.warranty_decision,
        "tools_called": tools_called,
        "case_facts": structured.case_facts,
    }
