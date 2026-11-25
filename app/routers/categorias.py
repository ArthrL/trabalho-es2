from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Categoria
from app.schemas import CategoriaOut, LimiteUpdate

router = APIRouter(prefix="/categorias", tags=["Categorias"])


@router.get("", response_model=list[CategoriaOut])
def listar_categorias(db: Session = Depends(get_db)):
    return list(db.scalars(select(Categoria).order_by(Categoria.id)).all())


@router.put("/{categoria_id}/limite", response_model=CategoriaOut)
def alterar_limite(categoria_id: int, dados: LimiteUpdate, db: Session = Depends(get_db)):
    """Limites personalizados: o usuário define o teto mensal de uma categoria."""
    categoria = db.get(Categoria, categoria_id)
    if categoria is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Categoria não encontrada.")
    categoria.teto_mensal = dados.teto_mensal
    db.commit()
    db.refresh(categoria)
    return categoria