"""設定は環境変数から読む。秘密情報(API_TOKEN, JOURNIV_PASSWORD)はログに出さない。"""
import os
from dataclasses import dataclass
from zoneinfo import ZoneInfo


@dataclass(frozen=True)
class Settings:
    api_token: str
    db_path: str
    timezone: ZoneInfo

    @classmethod
    def from_env(cls) -> "Settings":
        token = os.environ.get("API_TOKEN", "")
        if not token:
            raise RuntimeError("環境変数 API_TOKEN が設定されていません")
        return cls(
            api_token=token,
            db_path=os.environ.get("DB_PATH", "/data/screenlog.db"),
            timezone=ZoneInfo(os.environ.get("TIMEZONE", "Asia/Tokyo")),
        )
