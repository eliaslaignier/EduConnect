import os
import secrets

from fastapi import HTTPException, Security, Request
from fastapi.security import APIKeyHeader


API_KEY = os.getenv("API_KEY", "").strip()

api_key_header = APIKeyHeader(
    name="X-API-Key",
    auto_error=False
)


def verificar_api_key(
    chave: str | None = Security(api_key_header)
):
    if not API_KEY:
        raise HTTPException(
            status_code=503,
            detail="Autenticacao indisponivel"
        )

    if not chave or not secrets.compare_digest(
        chave.encode("utf-8"),
        API_KEY.encode("utf-8")
    ):
        raise HTTPException(
            status_code=401,
            detail="Acesso nao autorizado"
        )


async def cabecalhos_seguranca(
    request: Request,
    call_next
):
    response = await call_next(request)

    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Cache-Control"] = "no-store"
    response.headers["Permissions-Policy"] = (
        "camera=(), microphone=(), geolocation=()"
    )

    return response