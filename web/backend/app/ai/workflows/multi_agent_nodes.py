from app.ai.workflows.multi_agent_state import (
    MultiAgentState,
)

from app.services.ai_recommendation_service import (
    enhance_recommendation,
)

from app.ai.agents.university_fit import (
    evaluate_university_fit,
)

from app.ai.agents.financial_aid import (
    evaluate_financial_aid,
    enhance_financial_assessment,
)


def academic_agent(state: MultiAgentState):

    recommendation = state["recommendation"]

    if state["use_ai"]:

        recommendation = enhance_recommendation(
            recommendation=recommendation,
            student_country=state["student_country"],
            academic_results=state["academic_results"],
        )

    return {
        "recommendation": recommendation,
        "executed_agents": [
            *state["executed_agents"],
            "academic_matching",
        ],
    }


def university_fit_agent(state: MultiAgentState):

    recommendation = state["recommendation"]

    recommendation.university_fit = evaluate_university_fit(
        university=state["university"],
        program=state["program"],
        preferences=state["preferences"],
    )

    return {
        "recommendation": recommendation,
        "executed_agents": [
            *state["executed_agents"],
            "university_fit",
        ],
    }


def financial_aid_agent(state: MultiAgentState):

    recommendation = state["recommendation"]

    recommendation.financial_aid = evaluate_financial_aid(
        university=state["university"],
        preferences=state["preferences"],
    )

    preferences = state["preferences"]

    needs_financial_reasoning = (
        preferences is not None
        and (
            preferences.annual_tuition_budget is not None
            or preferences.scholarship_preference in [
                "full",
                "partial",
                "preferred",
            ]
        )
    )

    if state["use_ai"] and needs_financial_reasoning:

        recommendation.financial_aid = (
            enhance_financial_assessment(
                financial_aid=recommendation.financial_aid,
                university_name=state["university"].name,
                program_name=state["program"].name,
                student_country=state["student_country"],
                academic_results=state["academic_results"],
            )
        )

    return {
        "recommendation": recommendation,
        "executed_agents": [
            *state["executed_agents"],
            "financial_aid",
        ],
    }


def finalize_recommendation(state: MultiAgentState):

    recommendation = state["recommendation"]

    recommendation.executed_agents = (
        state["executed_agents"]
    )

    return {
        "recommendation": recommendation,
    }