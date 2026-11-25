from calendar import monthrange
from datetime import date
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Categoria, Despesa

# Decisões do projeto: o que conta como "gasto fantasma" e quando avisar
VALOR_MAXIMO_PEQUENA_DESPESA = Decimal("50.00")
PERCENTUAL_ATENCAO = Decimal("0.8")


def calcular_alertas(db: Session, ano: int, mes: int) -> list[dict]:
    inicio = date(ano, mes, 1)
    fim = date(ano, mes, monthrange(ano, mes)[1])

    # soma das despesas pequenas do mês, por categoria
    totais = dict(
        db.execute(
            select(Despesa.categoria_id, func.sum(Despesa.valor))
            .where(
                Despesa.data.between(inicio, fim),
                Despesa.valor <= VALOR_MAXIMO_PEQUENA_DESPESA,
            )
            .group_by(Despesa.categoria_id)
        ).all()
    )

    resultado = []
    for categoria in db.scalars(select(Categoria).order_by(Categoria.id)).all():
        if categoria.teto_mensal <= 0:
            continue  # sem limite definido (ex.: categoria neutra "Outros")

        total = totais.get(categoria.id, Decimal("0.00"))
        percentual = (total / categoria.teto_mensal * 100).quantize(Decimal("0.1"))

        if total >= categoria.teto_mensal:
            status = "estourado"
        elif total >= categoria.teto_mensal * PERCENTUAL_ATENCAO:
            status = "atencao"
        else:
            status = "ok"

        resultado.append(
            {
                "categoria": categoria.nome,
                "teto_mensal": categoria.teto_mensal,
                "total_gasto": total,
                "percentual_usado": percentual,
                "status": status,
                "alerta": status != "ok",
            }
        )
    return resultado