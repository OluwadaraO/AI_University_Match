import time

from app.services.cache import TTLCache


def test_cache():

    cache = TTLCache(
        ttl_seconds=1,
        max_entries=2,
    )

    # Missing entry
    assert cache.get(("missing",)) is None

    # Store and retrieve
    cache.set(("university",), {"name": "Clemson"})

    assert cache.get(("university",)) == {
        "name": "Clemson"
    }

    # Prevent accidental mutation
    result = cache.get(("university",))
    result["name"] = "Changed"

    assert cache.get(("university",)) == {
        "name": "Clemson"
    }

    # Expiration
    time.sleep(1.1)

    assert cache.get(("university",)) is None

    # Maximum capacity
    cache.set(("first",), 1)
    cache.set(("second",), 2)
    cache.set(("third",), 3)

    assert len(cache) == 2
    assert cache.get(("first",)) is None

    # Clear
    cache.clear()

    assert len(cache) == 0

    print("All 6 cache tests passed.")


if __name__ == "__main__":
    test_cache()