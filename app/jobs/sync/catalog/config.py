GT7_BASE_URL = "https://www.gran-turismo.com"
GT7_ASSETS_BASE_URL = f"{GT7_BASE_URL}/common/dist/gt7/carlist/assets"
GT7_DEFAULT_LOCALE = "gb"


def get_sync_locale(locale: str | None = None) -> str:
    return (locale or GT7_DEFAULT_LOCALE).strip().lower()
