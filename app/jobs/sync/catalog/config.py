GT7_BASE_URL = "https://www.gran-turismo.com"
GT7_ASSETS_BASE_URL = f"{GT7_BASE_URL}/common/dist/gt7/carlist/assets"
GT7_TRACKLIST_ASSETS_BASE_URL = f"{GT7_BASE_URL}/common/dist/gt7/tracklist/assets"
GT7_DEFAULT_LOCALE = "gb"
# The gb track chunks carry length/straight/elevation in miles, so the numbers
# come from the de chunk (metres, identical to ru) while names and country come
# from gb (English, like the cars catalog).
GT7_TRACKS_METRIC_LOCALE = "de"
GT7_TRACKS_TEXT_LOCALE = "gb"


def get_sync_locale(locale: str | None = None) -> str:
    return (locale or GT7_DEFAULT_LOCALE).strip().lower()
