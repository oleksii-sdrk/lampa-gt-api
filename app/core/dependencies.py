from typing import Annotated

from fastapi import Depends

from app.core.config import Settings, make_settings

SettingsDep = Annotated[Settings, Depends(make_settings)]
