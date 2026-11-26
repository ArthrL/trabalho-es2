from datetime import date
from decimal import Decimal

from sqlalchemy import delete, select

from app.database import SessionLocal
from app.models import Categoria, Despesa, Transacao
from app.schemas import TransacaoCreate
from app.services import motor
from app.services import transacoes as servico
from seed import CATEGORIAS

DEMO = [
    ("PAG*MCDONALDS", "32.90"),
    ("UBER *TRIP", "18.50"),
    ("UBER EATS SAO PAULO", "45.00"),
    ("SPOTIFY AB", "21.90"),
    ("NETFLIX.COM", "39.90"),
    ("LOJA XYZ 123", "500.00"),
]

db = SessionLocal()
try:
    # apaga as transações e despesas antigas (despesas primeiro, por causa da chave estrangeira)
    db.execute(delete(Despesa))
    db.execute(delete(Transacao))

    # devolve os tetos ao valor inicial (caso você tenha mexido nos limites)
    for nome, teto in CATEGORIAS.items():
        categoria = db.scalar(select(Categoria).where(Categoria.nome == nome))
        if categoria is not None:
            categoria.teto_mensal = teto
    db.commit()

    hoje = date.today()
    prefixo = hoje.strftime("%Y%m%d")
    for i, (descricao, valor) in enumerate(DEMO, start=1):
        transacao = servico.criar_transacao(
            db,
            TransacaoCreate(
                id_externo=f"demo-{prefixo}-{i:03d}",
                descricao_original=descricao,
                valor=Decimal(valor),
                data=hoje,
            ),
        )
        despesa = motor.processar_transacao(db, transacao.id)
        print(f"{descricao!r:26} -> {despesa.nome_traduzido!r:14} | {despesa.categoria.nome}")

    print(f"\nDemonstração recriada com a data de {hoje.isoformat()}.")
finally:
    db.close()