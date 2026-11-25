from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import DespesaOut, TransacaoCreate, TransacaoOut
from app.services import motor
from app.services import transacoes as servico

router = APIRouter(prefix="/transacoes", tags=["Transações"])


@router.post("", response_model=TransacaoOut, status_code=status.HTTP_201_CREATED)
def cadastrar_transacao(dados: TransacaoCreate, db: Session = Depends(get_db)):
    """RF01: recebe uma transação bruta (simula a leitura do Open Finance)."""
    try:
        return servico.criar_transacao(db, dados)
    except servico.TransacaoDuplicada as erro:
        raise HTTPException(status.HTTP_409_CONFLICT, detail=str(erro))


@router.get("", response_model=list[TransacaoOut])
def listar_transacoes(db: Session = Depends(get_db)):
    """RF01: lista as transações brutas já recebidas."""
    return servico.listar_transacoes(db)


@router.post(
    "/{transacao_id}/processar",
    response_model=DespesaOut,
    status_code=status.HTTP_201_CREATED,
)
def processar_transacao(transacao_id: int, db: Session = Depends(get_db)):
    """RF02 e RF03: traduz o nome, categoriza e gera a despesa limpa."""
    try:
        return motor.processar_transacao(db, transacao_id)
    except motor.TransacaoNaoEncontrada as erro:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=str(erro))
    except motor.TransacaoJaProcessada as erro:
        raise HTTPException(status.HTTP_409_CONFLICT, detail=str(erro))
    except motor.CategoriaNeutraAusente as erro:
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(erro))