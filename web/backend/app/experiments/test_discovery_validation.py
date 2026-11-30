from unittest.mock import patch

from app.ai.agents import university_discovery as discovery


def make_source(name, domain):
    url = f"https://{domain}/biology"

    return {
        "title": f"{name} Biology Program",
        "url": url,
        "domain": domain,
        "content": (
            f"{name} offers a Bachelor of Science in Biology."
        ),
    }


def make_candidate(source, name, evidence=None):

    return discovery.DiscoveredUniversity(
        university_name=name,
        program_name="Bachelor of Science in Biology",
        country="United States",
        state=None,
        official_domain=source["domain"],
        program_source_url=source["url"],
        evidence_text=(
            source["content"] if evidence is None else evidence
        ),
        matched_major="Biology",
    )


source_a = make_source("University A", "a.edu")
source_b = make_source("University B", "b.edu")
source_c = make_source("University C", "c.edu")

sources = {
    source["url"]: source
    for source in [source_a, source_b, source_c]
}

candidate_a = make_candidate(source_a, "University A")
candidate_b = make_candidate(source_b, "University B")
candidate_c = make_candidate(source_c, "University C")

invalid_candidate = make_candidate(
    source_b,
    "University B",
    evidence="This evidence does not exist in the source.",
)


def run_discovery_test(
    initial_candidates,
    recovery_candidates,
    expected_names,
    expected_calls,
    available_sources=None,
):

    if available_sources is None:
        available_sources = sources

    with (
        patch.object(discovery, "discovery_cache") as cache,
        patch.object(
            discovery,
            "collect_sources",
            return_value=available_sources,
        ) as search_mock,
        patch.object(
            discovery,
            "generate_candidates",
            side_effect=[
                initial_candidates,
                recovery_candidates,
            ],
        ) as generation_mock,
    ):

        cache.get.return_value = None

        results = discovery.discover_universities(
            intended_majors=["Biology"],
            preferred_regions=[],
            max_universities=3,
        )

        actual_names = [
            university.university_name
            for university in results
        ]

        assert actual_names == expected_names, (
            f"Expected {expected_names}, got {actual_names}"
        )

        assert generation_mock.call_count == expected_calls

        # Recovery must not trigger another web search.
        assert search_mock.call_count == 1

        if expected_calls == 2:

            feedback = generation_mock.call_args.kwargs.get(
                "recovery_feedback"
            )

            assert feedback is not None

        if results:
            cache.set.assert_called_once()
        else:
            cache.set.assert_not_called()


def test_initial_success():

    run_discovery_test(
        initial_candidates=[
            candidate_a,
            candidate_b,
            candidate_c,
        ],
        recovery_candidates=[],
        expected_names=[
            "University A",
            "University B",
            "University C",
        ],
        expected_calls=1,
    )

    print("PASS: No recovery when target is reached")


def test_partial_success():

    run_discovery_test(
        initial_candidates=[
            candidate_a,
            invalid_candidate,
        ],
        recovery_candidates=[
            candidate_b,
            candidate_c,
        ],
        expected_names=[
            "University A",
            "University B",
            "University C",
        ],
        expected_calls=2,
    )

    print("PASS: Partial success recovered")


def test_complete_initial_rejection():

    run_discovery_test(
        initial_candidates=[invalid_candidate],
        recovery_candidates=[
            candidate_a,
            candidate_b,
            candidate_c,
        ],
        expected_names=[
            "University A",
            "University B",
            "University C",
        ],
        expected_calls=2,
    )

    print("PASS: Recovery after complete rejection")


def test_duplicate_candidates():

    run_discovery_test(
        initial_candidates=[candidate_a],
        recovery_candidates=[
            candidate_a,
            candidate_b,
            candidate_b,
        ],
        expected_names=[
            "University A",
            "University B",
        ],
        expected_calls=2,
    )

    print("PASS: Duplicate candidates removed")


def test_failed_recovery():

    run_discovery_test(
        initial_candidates=[candidate_a],
        recovery_candidates=[invalid_candidate],
        expected_names=["University A"],
        expected_calls=2,
    )

    print("PASS: Valid initial results preserved")


def test_all_candidates_invalid():

    run_discovery_test(
        initial_candidates=[invalid_candidate],
        recovery_candidates=[invalid_candidate],
        expected_names=[],
        expected_calls=2,
    )

    print("PASS: Unsupported candidates never returned")


def test_empty_sources():

    run_discovery_test(
        initial_candidates=[],
        recovery_candidates=[],
        expected_names=[],
        expected_calls=1,
        available_sources={},
    )

    print("PASS: No recovery when sources are unavailable")


def test_recommendation_limit():

    run_discovery_test(
        initial_candidates=[
            candidate_a,
            candidate_b,
            candidate_c,
        ],
        recovery_candidates=[candidate_a],
        expected_names=[
            "University A",
            "University B",
            "University C",
        ],
        expected_calls=1,
    )

    print("PASS: Recovery skipped at recommendation limit")


if __name__ == "__main__":

    test_initial_success()
    test_partial_success()
    test_complete_initial_rejection()
    test_duplicate_candidates()
    test_failed_recovery()
    test_all_candidates_invalid()
    test_empty_sources()
    test_recommendation_limit()

    print("\nAll 8 discovery tests passed.")