_COUNTRY_NAME_TO_SLUG = {
    "austria": "at",
    "china": "cn",
    "czech republic": "cz",
    "france": "fr",
    "germany": "de",
    "italy": "it",
    "japan": "jp",
    "korea": "kr",
    "sweden": "se",
    "united kingdom": "gb",
    "united states": "us",
}


def to_country_slug(country_name: str | None) -> str:
    if not country_name:
        return "jp"

    normalized = country_name.strip().lower()
    return _COUNTRY_NAME_TO_SLUG.get(normalized, "jp")
