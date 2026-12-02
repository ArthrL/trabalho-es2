from calendar import monthrange
from datetime import date
from decimal import Decimal

from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from app.models import Categoria, Despesa
from app.services.alertas import VALOR_MAXIMO_PEQUENA_DESPESA


def gerar_resumo(db: Session, ano: int, mes: int) -> dict:
    inicio = date(ano, mes, 1)
    fim = date(ano, mes, monthrange(ano, mes)[1])
    no_mes = Despesa.data.between(inicio, fim)
    eh_fantasma = Despesa.valor <= VALOR_MAXIMO_PEQUENA_DESPESA

    # totais por categoria (e quanto disso é gasto fantasma)
    linhas = db.execute(
        select(
            Categoria.nome,
            func.sum(Despesa.valor),
            func.coalesce(func.sum(case((eh_fantasma, Despesa.valor), else_=0)), 0),
            func.count(Despesa.id),
        )
        .join(Categoria, Categoria.id == Despesa.categoria_id)
        .where(no_mes)
        .group_by(Categoria.nome)
        .order_by(func.sum(Despesa.valor).desc())
    ).all()

    por_categoria = [
        {
            "categoria": nome,
            "total": Decimal(total),
            "total_fantasmas": Decimal(fantasmas),
            "quantidade": quantidade,
        }
        for nome, total, fantasmas, quantidade in linhas
    ]

    total_gasto = sum((c["total"] for c in por_categoria), Decimal("0.00"))
    total_fantasmas = sum((c["total_fantasmas"] for c in por_categoria), Decimal("0.00"))
    if total_gasto > 0:
        percentual = (total_fantasmas / total_gasto * 100).quantize(Decimal("0.1"))
    else:
        percentual = Decimal("0.0")

    # os 5 estabelecimentos onde mais se gastou
    maiores = db.execute(
        select(Despesa.nome_traduzido, func.sum(Despesa.valor), func.count(Despesa.id))
        .where(no_mes)
        .group_by(Despesa.nome_traduzido)
        .order_by(func.sum(Despesa.valor).desc())
        .limit(5)
    ).all()

    # total de gastos fantasmas de cada dia do mês (alimenta o gráfico diário)
    dias = db.execute(
        select(Despesa.data, func.sum(Despesa.valor), func.count(Despesa.id))
        .where(no_mes, eh_fantasma)
        .group_by(Despesa.data)
        .order_by(Despesa.data)
    ).all()

    return {
        "mes": f"{ano:04d}-{mes:02d}",
        "total_gasto": total_gasto,
        "total_fantasmas": total_fantasmas,
        "percentual_fantasmas": percentual,
        "por_categoria": por_categoria,
        "maiores_estabelecimentos": [
            {"nome": nome, "total": Decimal(total), "quantidade": quantidade}
            for nome, total, quantidade in maiores
        ],
        "por_dia": [
            {"data": data, "total_fantasmas": Decimal(total), "quantidade": quantidade}
            for data, total, quantidade in dias
        ],
    }