from app.gt7_catalog.config import GT7_BASE_URL

# As for the car list, the page only leads to the index bundle.
GT7_TRACKLIST_PAGE_URL = f"{GT7_BASE_URL}/gb/gt7/tracklist/"
GT7_TRACKLIST_ASSETS_URL = f"{GT7_BASE_URL}/common/dist/gt7/tracklist/assets"
# ru states distances in metres; gb in miles, rounded to hundredths.
GT7_TRACKLIST_METRIC_LOCALE = "ru"
# gb names tracks and layouts and their countries in English; ru translates
# some of them.
GT7_TRACKLIST_NAMES_LOCALE = "gb"
