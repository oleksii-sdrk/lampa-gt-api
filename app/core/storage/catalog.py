from app.core.config import settings

# The public bucket of the catalog's images: cars/, manufacturers/, tracks/
# and track_layouts/, each image under its entity's GT7 id. Every
# environment reads the bucket of its own Supabase project.
CATALOG_BUCKET = "catalog"


def catalog_image_url(path: str) -> str:
    return (
        f"{settings.supabase_url}/storage/v1/object/public/"
        f"{CATALOG_BUCKET}/{path}"
    )
