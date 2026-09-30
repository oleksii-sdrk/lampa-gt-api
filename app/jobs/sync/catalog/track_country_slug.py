# Separate from country_slug.py on purpose: cars fall back to "jp" for an
# unknown country, tracks must not -- a country missing here is a sync error.
_TRACK_COUNTRY_SLUGS = {
    "australia": "au",
    "austria": "at",
    "belgium": "be",
    "brazil": "br",
    "canada": "ca",
    "croatia": "hr",
    "france": "fr",
    "germany": "de",
    "italy": "it",
    "japan": "jp",
    "spain": "es",
    "switzerland": "ch",
    "uae": "ae",
    "united kingdom": "gb",
    "united states": "us",
}


class UnknownTrackCountryError(ValueError):
    pass


def to_track_country_slug(country_name: str) -> str:
    slug = _TRACK_COUNTRY_SLUGS.get(country_name.strip().lower())

    if slug is None:
        raise UnknownTrackCountryError(f"Unknown track country: {country_name!r}")

    return slug
