GT7_BASE_URL = "https://www.gran-turismo.com"
# The page only leads to the index bundle, which names the chunks of every
# locale, so the page's own locale does not matter. The trailing slash does:
# without it the site answers with a redirect.
GT7_CARLIST_PAGE_URL = f"{GT7_BASE_URL}/gb/gt7/carlist/"
GT7_CARLIST_ASSETS_URL = f"{GT7_BASE_URL}/common/dist/gt7/carlist/assets"
# ru states power in metric horsepower and torque in N·m, the units the
# database stores.
GT7_CATALOG_LOCALE = "ru"
