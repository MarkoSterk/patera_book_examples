import os

from patera import BaseConfig
from patera.auth import AuthConfig
from patera.database.sql import SqlDatabaseConfig
from patera.mobile import MobileConfig


class Config(BaseConfig):
    BASE_PATH: str = os.path.dirname(__file__)
    APP_NAME: str = "Patera Mobile Hello"
    VERSION: str = "0.1.0"
    # On the phone, patera-mobile replaces it by a key made at the first start.
    SECRET_KEY: str = "only-for-development-on-this-computer"
    TOKEN_AUTH: AuthConfig = AuthConfig()
    NOTES_DB: SqlDatabaseConfig
    MOBILE: MobileConfig = MobileConfig()
