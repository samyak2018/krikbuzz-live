
from pathlib import Path
from functools import lru_cache

from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict,
)


class PushSettings(BaseSettings):

    PUSH_ENABLED: bool = False

    VAPID_PUBLIC_KEY: str = ""
    VAPID_PRIVATE_KEY: str = ""
    VAPID_SUBJECT: str = ""

    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[2] / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def ready(self) -> bool:
        return bool(
            self.PUSH_ENABLED
            and self.VAPID_PUBLIC_KEY
            and self.VAPID_PRIVATE_KEY
            and self.VAPID_SUBJECT
        )


@lru_cache
def get_push_settings() -> PushSettings:
    return PushSettings()


push_settings = get_push_settings()
