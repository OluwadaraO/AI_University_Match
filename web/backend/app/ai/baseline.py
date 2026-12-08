from app.ai.generation import generate_text


def get_baseline_assessment(
    student_country: str,
    credential_type: str,
    academic_results: list[str],
    university: str,
    program: str,
) -> str:

    results_text = "\n".join(academic_results)

    prompt = f"""
Student: {student_country}, {credential_type}

Academic results:
{results_text}

Applying to:
University: {university}
Program: {program}

Does this student appear to meet the academic admission requirements?

Use the following status definitions:
- SATISFIED: The available qualifications meet the assessed requirements.
- NOT_SATISFIED: At least one assessed requirement is not met.
- UNKNOWN: There is insufficient information to determine whether the requirements are met.

Return exactly one evaluation status using this format:

Evaluation Status: <SATISFIED, NOT_SATISFIED, or UNKNOWN>
Explanation: Briefly explain your reasoning.
"""

    return generate_text(prompt)