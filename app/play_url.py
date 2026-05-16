import re
from urllib.parse import parse_qs, urlparse


PACKAGE_ID_PATTERN = re.compile(
    r"^(?=.{3,255}$)[A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z][A-Za-z0-9_]*)+$"
)


class PlayUrlError(ValueError):
    pass


def validate_package_id(package_id: str) -> str:
    if not PACKAGE_ID_PATTERN.fullmatch(package_id):
        raise PlayUrlError("Invalid Android package id")
    return package_id


def extract_package_id(play_url: str) -> str:
    parsed = urlparse(play_url)

    if parsed.scheme not in {"http", "https"}:
        raise PlayUrlError("Google Play URL must use http or https")

    if parsed.netloc.lower() not in {"play.google.com", "www.play.google.com"}:
        raise PlayUrlError("URL host must be play.google.com")

    if parsed.path != "/store/apps/details":
        raise PlayUrlError("URL path must be /store/apps/details")

    ids = parse_qs(parsed.query).get("id")
    if not ids or not ids[0]:
        raise PlayUrlError("Google Play URL must include an id query parameter")

    return validate_package_id(ids[0])
