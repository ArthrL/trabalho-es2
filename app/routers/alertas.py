from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import AlertaOut
from app.services import alertas as servico

router = APIRouter(prefix="/alertas", tags=["Alertas"])


@router.get("", response_model=list[AlertaOut])
def listar_alertas(
    mes: str | None = Query(
        default=None,
        pattern=r"^\d{4}-(0[1-9]|1[0-2])$",
        description="Mês no formato AAAA-MM. Se omitido, usa o mês atual.",
    ),
    db: Session = Depends(get_db),
):
    """RF04: acúmulo de pequenas despesas do mês comparado ao teto de cada categoria."""
    if mes is None:
        hoje = date.today()
        ano, numero_mes = hoje.year, hoje.month
    else:
        ano, numero_mes = int(mes[:4]), int(mes[5:])
    return servico.calcular_alertas(db, ano, numero_mes)