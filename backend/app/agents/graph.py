
from langgraph.graph import StateGraph, START, END

from backend.app.agents.state import AgentState

from backend.app.agents.intent_router import (
    intent_router,
)


def classify_intent(state: AgentState):

    return intent_router.classify(state)


def select_route(state: AgentState):

    if state.get("status") != "classified":
        return "stop"

    intent = state.get("intent")

    if intent in {
        "calendar_action",
        "task_action",
        "reminder",
    }:
        return "action"

    if intent in {
        "recall",
        "extract",
        "general",
    }:
        return "information"

    return "clarification"


def information_node(state: AgentState):

    tools = {
        "recall": "rag_service",
        "extract": "llm_service",
        "general": "general_response",
    }

    tool = tools.get(state["intent"])

    return {
        "selected_tool": tool,
        "requires_approval": False,
        "status": "routed",
        "response": (
            f"Instruction understood. "
            f"Selected tool: {tool}. "
            "Tool execution will be enabled "
            "in the next module."
        ),
    }


def action_node(state: AgentState):

    tools = {
        "calendar_action": "google_calendar",
        "task_action": "google_tasks",
        "reminder": "reminder_service",
    }

    tool = tools.get(state["intent"])

    return {
        "selected_tool": tool,
        "requires_approval": True,
        "approved": False,
        "status": "routed",
        "response": (
            f"Action identified. Selected tool: {tool}. "
            "Action planning and approval are not "
            "yet enabled. No action was executed."
        ),
    }


def clarification_node(state: AgentState):

    if state.get("intent") == "unsupported":

        response = (
            "This capability is not currently "
            "supported by MEMORA."
        )

    else:

        response = (
            "Please provide more specific details "
            "about what you would like MEMORA to do."
        )

    return {
        "selected_tool": None,
        "requires_approval": False,
        "status": "needs_clarification",
        "response": response,
    }


def build_graph():

    workflow = StateGraph(AgentState)

    workflow.add_node(
        "classify_intent",
        classify_intent,
    )

    workflow.add_node(
        "information",
        information_node,
    )

    workflow.add_node(
        "action",
        action_node,
    )

    workflow.add_node(
        "clarification",
        clarification_node,
    )

    workflow.add_edge(
        START,
        "classify_intent",
    )

    workflow.add_conditional_edges(
        "classify_intent",
        select_route,
        {
            "information": "information",
            "action": "action",
            "clarification": "clarification",
            "stop": END,
        },
    )

    workflow.add_edge("information", END)
    workflow.add_edge("action", END)
    workflow.add_edge("clarification", END)

    return workflow.compile()


memora_graph = build_graph()
