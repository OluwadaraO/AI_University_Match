from app.ai.generation import generate_text


def get_grounded_assessment(
    student_country: str,
    credential_type: str,
    academic_results: list[str],
    university: str,
    program: str,
    verified_requirements: str,
) -> str:

    results_text = "\n".join(academic_results)

    prompt = f"""
You are evaluating a student's academic preparation
for a university program.

STUDENT:
Country: {student_country}
Credential: {credential_type}
Academic results:
{results_text}

UNIVERSITY:
{university}
Program: {program}

VERIFIED ADMISSION REQUIREMENTS:
{verified_requirements}

Instructions:
- Use only the verified requirements provided above.
- Do not invent additional admission requirements.
- Do not invent credential equivalencies.
- Do not assume that WAEC grades are equivalent to US coursework years.
- Explain which requirements can and cannot be verified.
- Do not confuse academic matching with an admission guarantee.

Use the following status definitions:
- SATISFIED: The available qualifications meet the assessed requirements.
- NOT_SATISFIED: At least one assessed requirement is not met.
- UNKNOWN: There is insufficient information to determine whether the requirements are met.

Return exactly one evaluation status using this format:

Evaluation Status: <SATISFIED, NOT_SATISFIED, or UNKNOWN>
Explanation: Briefly explain the decision.
"""

    return generate_text(prompt)