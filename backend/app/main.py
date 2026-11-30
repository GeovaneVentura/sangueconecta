"""Ponto de entrada da API FastAPI SangueConecta."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.error_handlers import registrar_error_handlers
from app.modules.auth.router import router as auth_router
from app.modules.bolsas.router import router as bolsas_router
from app.modules.doadores.router import router as doadores_router
from app.modules.estoque.router import router as estoque_router
from app.modules.health.router import router as health_router

app = FastAPI(
    title="SangueConecta API",
    version="1.0.0",
    description="API do protótipo SangueConecta (Monólito Modular).",
)

registrar_error_handlers(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", tags=["Root"])
def read_root() -> dict[str, str]:
    """Retorna metadados básicos da API."""
    return {
        "service": "SangueConecta API",
        "status": "running",
        "health": "/health",
    }


app.include_router(health_router)
app.include_router(auth_router)
app.include_router(doadores_router)
app.include_router(bolsas_router)
app.include_router(estoque_router)
