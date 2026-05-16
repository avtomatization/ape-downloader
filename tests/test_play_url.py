import pytest

from app.play_url import PlayUrlError, extract_package_id, validate_package_id


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        (
            "https://play.google.com/store/apps/details?id=com.example.app",
            "com.example.app",
        ),
        (
            "https://www.play.google.com/store/apps/details?id=org.example_1.app2&hl=en",
            "org.example_1.app2",
        ),
    ],
)
def test_extract_package_id(url: str, expected: str):
    assert extract_package_id(url) == expected


@pytest.mark.parametrize(
    "url",
    [
        "https://example.com/store/apps/details?id=com.example.app",
        "ftp://play.google.com/store/apps/details?id=com.example.app",
        "https://play.google.com/store/apps/details",
        "https://play.google.com/store/apps/details?id=not-valid",
    ],
)
def test_extract_package_id_rejects_invalid_urls(url: str):
    with pytest.raises(PlayUrlError):
        extract_package_id(url)


def test_validate_package_id_requires_multiple_segments():
    with pytest.raises(PlayUrlError):
        validate_package_id("example")
