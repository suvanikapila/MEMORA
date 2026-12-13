
from langgraph.graph import StateGraph, START, END

from backend.app.agents.state import AgentState
from backend.app.agents.intent_router import intent_router
from backend.app.agents.tools import agent_tools
from backend.app.agents.action_planner import action_planner

def classify_intent(state: AgentState):
    return intent_router.classify(state)


def select_route(state: AgentState):

    if state.get("status") != "classified":
        return "stop"

    intent = state.get("intent")

    if intent in [
        "calendar_action",
        "task_action",
        "reminder"
    ]:
        return "action"

    if intent in [
        "recall",
        "extract",
        "general"
    ]:
        return "information"

    return "clarification"


def information_node(state: AgentState):

    tool_mapping = {
        "recall": "rag_service",
        "extract": "llm_service",
        "general": "general_response"
    }

    return {
        "selected_tool": tool_mapping.get(
            state.get("intent")
        ),
        "requires_approval": False,
        "status": "tool_selected"
    }


def execute_tool_node(state: AgentState):

    return agent_tools.execute(state)


def action_node(state: AgentState):

    tools = {
        "calendar_action": "google_calendar",
        "task_action": "google_tasks",
        "reminder": "reminder_service"
    }

    selected_tool = tools.get(state.get("intent"))

    planning_state = {
        **state,
        "selected_tool": selected_tool
    }

    result = action_planner.plan(planning_state)

    return {
        **result,
        "selected_tool": selected_tool
    }

def clarification_node(state: AgentState):

    if state.get("intent") == "unsupported":

        response = (
            "This request is currently outside "
            "MEMORA's supported capabilities."
        )

    else:

        response = (
            "Could you provide more details "
            "about what you would like me to do?"
        )

    return {
        "selected_tool": None,
        "requires_approval": False,
        "status": "needs_clarification",
        "response": response
    }


def build_graph():

    graph = StateGraph(AgentState)

    graph.add_node(
        "classify_intent",
        classify_intent
    )

    graph.add_node(
        "information",
        information_node
    )

    graph.add_node(
        "execute_tool",
        execute_tool_node
    )

    graph.add_node(
        "action",
        action_node
    )

    graph.add_node(
        "clarification",
        clarification_node
    )

    graph.add_edge(
        START,
        "classify_intent"
    )

    graph.add_conditional_edges(
        "classify_intent",
        select_route,
        {
            "information": "information",
            "action": "action",
            "clarification": "clarification",
            "stop": END
        }
    )

    graph.add_edge(
        "information",
        "execute_tool"
    )

    graph.add_edge(
        "execute_tool",
        END
    )

    graph.add_edge(
        "action",
        END
    )

    graph.add_edge(
        "clarification",
        END
    )

    return graph.compile()


memora_graph = build_graph()
