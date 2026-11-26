from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import models  # noqa: F401  (carrega as tabelas)
from app.database import Base, engine
from app.routers import alertas, categorias, dashboard, despesas, transacoes


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)  # cria as tabelas se ainda não existirem
    yield


app = FastAPI(
    title="API Sistema de Gestão de Gastos Fantasmas",
    lifespan=lifespan,
)

app.include_router(transacoes.router)
app.include_router(despesas.router)
app.include_router(alertas.router)
app.include_router(categorias.router)
app.include_router(dashboard.router)


@app.get("/", tags=["Status"])
def raiz():
    return {"mensagem": "API do Sistema de Gestão de Gastos Fantasmas no ar!"}