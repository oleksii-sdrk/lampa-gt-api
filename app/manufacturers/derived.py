# Values a manufacturer does not store but derives from its GT7 id, shared by
# the stored manufacturer and a staged change of one.


def manufacturer_logo_url(external_id: int) -> str:
    return f"https://www.gran-turismo.com/common/dist/gt7/carlist/tuner_logos/light/tnr{external_id}.png"
