from sqlalchemy import select

from app.database import SessionLocal
from app.models import Categoria, RegraTraducao

# Categoria -> teto mensal (valores de exemplo, o usuário poderá alterar depois)
CATEGORIAS = {
    "Alimentação": 300,
    "Transporte": 200,
    "Assinaturas": 150,
    "Outros": 0,  # categoria neutra para o que o sistema não reconhece
}

# (palavra-chave na fatura, nome real do estabelecimento, categoria)
REGRAS = [
    ("MCDONALDS", "McDonald's", "Alimentação"),
    ("BURGER KING", "Burger King", "Alimentação"),
    ("IFOOD", "iFood", "Alimentação"),
    ("UBER EATS", "Uber Eats", "Alimentação"),
    ("UBER", "Uber", "Transporte"),
    ("99APP", "99", "Transporte"),
    ("NETFLIX", "Netflix", "Assinaturas"),
    ("SPOTIFY", "Spotify", "Assinaturas"),
    ("AMAZON PRIME", "Amazon Prime", "Assinaturas"),
    ("DISNEY PLUS", "Disney+", "Assinaturas"),
]


def popular():
    db = SessionLocal()
    try:
        categorias = {}
        for nome, teto in CATEGORIAS.items():
            categoria = db.scalar(select(Categoria).where(Categoria.nome == nome))
            if categoria is None:
                categoria = Categoria(nome=nome, teto_mensal=teto)
                db.add(categoria)
                db.flush()  # gera o id sem finalizar a transação
            categorias[nome] = categoria

        for palavra, estabelecimento, nome_categoria in REGRAS:
            existe = db.scalar(
                select(RegraTraducao).where(RegraTraducao.palavra_chave == palavra)
            )
            if existe is None:
                db.add(
                    RegraTraducao(
                        palavra_chave=palavra,
                        nome_estabelecimento=estabelecimento,
                        categoria_id=categorias[nome_categoria].id,
                    )
                )

        db.commit()
        print("Dados iniciais cadastrados com sucesso!")
    finally:
        db.close()


if __name__ == "__main__":
    popular()