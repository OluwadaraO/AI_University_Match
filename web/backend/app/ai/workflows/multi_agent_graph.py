from langgraph.graph import StateGraph, START, END

from app.ai.workflows.multi_agent_state import (
    MultiAgentState,
)

from app.ai.workflows.multi_agent_nodes import (
    academic_agent,
    university_fit_agent,
    financial_aid_agent,
    finalize_recommendation,
)


def build_multi_agent_graph():

    graph = StateGraph(MultiAgentState)

    graph.add_node(
        "academic_agent",
        academic_agent,
    )

    graph.add_node(
        "university_fit_agent",
        university_fit_agent,
    )

    graph.add_node(
        "financial_aid_agent",
        financial_aid_agent,
    )

    graph.add_node(
        "finalize",
        finalize_recommendation,
    )

    graph.add_edge(
        START,
        "academic_agent",
    )

    graph.add_edge(
        "academic_agent",
        "university_fit_agent",
    )

    graph.add_edge(
        "university_fit_agent",
        "financial_aid_agent",
    )

    graph.add_edge(
        "financial_aid_agent",
        "finalize",
    )

    graph.add_edge(
        "finalize",
        END,
    )

    return graph.compile()


multi_agent_graph = build_multi_agent_graph()


def run_multi_agent_workflow(
    university,
    program,
    student_country,
    academic_results,
    preferences,
    recommendation,
    use_ai=True,
):

    initial_state: MultiAgentState = {
        "university": university,
        "program": program,
        "student_country": student_country,
        "academic_results": academic_results,
        "preferences": preferences,
        "recommendation": recommendation,
        "use_ai": use_ai,
        "executed_agents": [],
    }

    result = multi_agent_graph.invoke(
        initial_state
    )

    return result["recommendation"]