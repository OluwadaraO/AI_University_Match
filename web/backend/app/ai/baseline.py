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
Briefly explain your reasoning.
"""

    return generate_text(prompt)