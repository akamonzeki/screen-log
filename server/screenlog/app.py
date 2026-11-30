"""受信 API。仕様は docs/api.md。"""
import hmac
from collections.abc import Callable

from fastapi import FastAPI, Header, HTTPException

from .config import Settings


def token_checker(settings: Settings) -> Callable[..., None]:
    """Bearer トークンを確かめる依存関数を返す。認証が要るエンドポイントに Depends で付ける。"""
    expected = f"Bearer {settings.api_token}".encode()

    def check(authorization: str = Header(default="")) -> None:
        if not hmac.compare_digest(authorization.encode(), expected):
            raise HTTPException(status_code=401, detail="invalid token",
                                headers={"WWW-Authenticate": "Bearer"})

    return check


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings.from_env()
    app = FastAPI(title="screen-log", docs_url=None, redoc_url=None, openapi_url=None)

    @app.get("/api/health")
    def health() -> dict:
        return {"status": "ok"}

    # POST /api/usage はマイルストーン 4 で実装する(dependencies=[Depends(token_checker(settings))])
    return app
