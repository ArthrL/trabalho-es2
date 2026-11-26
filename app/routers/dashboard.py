from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import DashboardOut
from app.services import dashboard as servico

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/resumo", response_model=DashboardOut)
def resumo_do_mes(
    mes: str | None = Query(
        default=None,
        pattern=r"^\d{4}-(0[1-9]|1[0-2])$",
        description="Mês no formato AAAA-MM. Se omitido, usa o mês atual.",
    ),
    db: Session = Depends(get_db),
):
    """RF05: resumo do impacto dos gastos fantasmas no mês, para o painel."""
    if mes is None:
        hoje = date.today()
        ano, numero_mes = hoje.year, hoje.month
    else:
        ano, numero_mes = int(mes[:4]), int(mes[5:])
    return servico.gerar_resumo(db, ano, numero_mes)