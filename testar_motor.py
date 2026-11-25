import uuid
from datetime import date
from decimal import Decimal

from app.database import SessionLocal
from app.models import Transacao
from app.services.motor import processar_transacao

EXEMPLOS = [
    ("PAG*MCDONALDS", Decimal("32.90")),
    ("UBER EATS SAO PAULO", Decimal("45.00")),
    ("LOJA XYZ 123", Decimal("19.90")),
]

db = SessionLocal()
criadas = []
try:
    for descricao, valor in EXEMPLOS:
        t = Transacao(
            id_externo=str(uuid.uuid4()),
            descricao_original=descricao,
            valor=valor,
            data=date.today(),
        )
        db.add(t)
        db.commit()
        criadas.append(t)

        d = processar_transacao(db, t.id)
        print(f"{descricao!r:28} -> {d.nome_traduzido!r:18} | {d.categoria.nome}")
finally:
    # limpa os dados de teste
    for t in criadas:
        if t.despesa:
            db.delete(t.despesa)
        db.delete(t)
    db.commit()
    db.close()