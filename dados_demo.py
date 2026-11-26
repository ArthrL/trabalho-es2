from datetime import date
from decimal import Decimal

from app.database import SessionLocal
from app.schemas import TransacaoCreate
from app.services import motor
from app.services import transacoes as servico

DEMO = [
    ("demo-001", "UBER *TRIP", "18.50"),
    ("demo-002", "UBER EATS SAO PAULO", "45.00"),
    ("demo-003", "SPOTIFY AB", "21.90"),
    ("demo-004", "NETFLIX.COM", "39.90"),
    ("demo-005", "LOJA XYZ 123", "500.00"),
]

db = SessionLocal()
try:
    for id_externo, descricao, valor in DEMO:
        try:
            t = servico.criar_transacao(
                db,
                TransacaoCreate(
                    id_externo=id_externo,
                    descricao_original=descricao,
                    valor=Decimal(valor),
                    data=date.today(),
                ),
            )
            d = motor.processar_transacao(db, t.id)
            print(f"{descricao!r:26} -> {d.nome_traduzido!r:14} | {d.categoria.nome}")
        except servico.TransacaoDuplicada:
            print(f"{id_externo}: já existe, pulando")
finally:
    db.close()