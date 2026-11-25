from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Despesa
from app.schemas import DespesaOut

router = APIRouter(prefix="/despesas", tags=["Despesas"])


@router.get("", response_model=list[DespesaOut])
def listar_despesas(db: Session = Depends(get_db)):
    """RF05: histórico limpo, usado pelo dashboard."""
    return list(db.scalars(select(Despesa).order_by(Despesa.data.desc())).all())