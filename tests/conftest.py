import os

# Garante que os testes nunca usem o PostgreSQL de verdade.
os.environ["DATABASE_URL"] = "sqlite://"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402

from app import models  # noqa: E402, F401
from app.database import Base, get_db  # noqa: E402
from app.models import Categoria, RegraTraducao  # noqa: E402
from main import app  # noqa: E402
from seed import CATEGORIAS, REGRAS  # noqa: E402


@pytest.fixture()
def client():
    """Cliente de teste com um banco novo e já populado, para cada teste."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    Sessao = sessionmaker(bind=engine, autoflush=False)

    with Sessao() as db:
        categorias = {}
        for nome, teto in CATEGORIAS.items():
            categoria = Categoria(nome=nome, teto_mensal=teto)
            db.add(categoria)
            db.flush()
            categorias[nome] = categoria
        for palavra, estabelecimento, nome_categoria in REGRAS:
            db.add(
                RegraTraducao(
                    palavra_chave=palavra,
                    nome_estabelecimento=estabelecimento,
                    categoria_id=categorias[nome_categoria].id,
                )
            )
        db.commit()

    def usar_banco_de_teste():
        db = Sessao()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = usar_banco_de_teste
    yield TestClient(app)
    app.dependency_overrides.clear()
    engine.dispose()