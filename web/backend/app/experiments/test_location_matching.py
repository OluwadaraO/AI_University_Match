from app.services.discovery_recommendation_service import (
    normalize_state,
    get_region,
    STATE_ABBREVIATIONS,
)


def test_location_normalization():

    cases = [
        ("NY", "New York", "Northeast"),
        ("CA", "California", "West"),
        ("TX", "Texas", "South"),
        ("IL", "Illinois", "Midwest"),
        ("nh", "New Hampshire", "Northeast"),
        (" new york ", "New York", "Northeast"),
        ("north   carolina", "North Carolina", "South"),
        ("Tennessee", "Tennessee", "South"),
        ("WA", "Washington", "West"),
        ("DC", "District of Columbia", "South"),
        ("Washington, D.C.", "District of Columbia", "South"),
        ("Unknown", None, None),
        ("London", None, None),
        ("", None, None),
        ("   ", None, None),
        (None, None, None),
    ]

    for raw_state, expected_state, expected_region in cases:

        actual_state = normalize_state(raw_state)
        actual_region = get_region(raw_state)

        assert actual_state == expected_state, (
            f"State normalization failed for {raw_state!r}"
        )

        assert actual_region == expected_region, (
            f"Region matching failed for {raw_state!r}"
        )

        print(
            f"PASS: {raw_state!r} -> "
            f"{actual_state} -> {actual_region}"
        )

    print("\nAll location normalization tests passed.")


def test_all_states_have_regions():

    assert len(STATE_ABBREVIATIONS) == 51

    for abbreviation, state in STATE_ABBREVIATIONS.items():

        assert normalize_state(abbreviation) == state
        assert get_region(abbreviation) is not None

    print("PASS: All 50 states and DC have assigned regions")


if __name__ == "__main__":
    test_location_normalization()
    test_all_states_have_regions()