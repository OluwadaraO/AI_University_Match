from app.models.student_preference import StudentPreference
from app.models.university import University
from app.models.program import Program

from app.schemas.recommendation import UniversityFitResponse


def evaluate_university_fit(
    university: University,
    program: Program,
    preferences: StudentPreference | None,
) -> UniversityFitResponse:

    if preferences is None:

        return UniversityFitResponse(
            explanation=(
                "No university preferences have been provided."
            )
        )

    major_match = None
    region_match = None

    explanations = []

    matched = 0
    evaluated = 0
    requested = 0

    # Evaluate intended majors.

    intended_majors = {
        major.strip().casefold()
        for major in preferences.intended_majors
    }

    if intended_majors:

        requested += 1

        major_match = (
            program.name.strip().casefold()
            in intended_majors
        )

        evaluated += 1

        if major_match:

            matched += 1

            explanations.append(
                f"{program.name} matches one of your intended majors."
            )

        else:

            explanations.append(
                f"{program.name} is not among your intended majors."
            )

    # Evaluate preferred locations.

    preferred_regions = {
        region.strip().casefold()
        for region in preferences.preferred_regions
    }

    if preferred_regions:

        requested += 1

        if university.region:

            region_match = (
                university.region.strip().casefold()
                in preferred_regions
            )

            evaluated += 1

            if region_match:

                matched += 1

                explanations.append(
                    f"The university is located in the "
                    f"{university.region}, one of your preferred regions."
                )

            else:

                explanations.append(
                    f"The university is located in the "
                    f"{university.region}, outside your preferred regions."
                )

        else:

            explanations.append(
                "The university's region is not available."
            )

    fit_score = (
        round(matched / requested * 100, 2)
        if requested > 0 and evaluated == requested
        else None
    )

    if requested > evaluated:

        explanations.append(
            f"{evaluated} of {requested} requested preference "
            "categories could be evaluated. An overall preference "
            "score cannot be calculated until the remaining "
            "information is available."
        )

    return UniversityFitResponse(
        major_match=major_match,
        region_match=region_match,
        matched_preferences=matched,
        evaluated_preferences=evaluated,
        fit_score=fit_score,
        explanation=(
            " ".join(explanations)
            if explanations
            else "No specific major or location preferences were provided."
        ),
    )