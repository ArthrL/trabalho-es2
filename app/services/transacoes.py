from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Transacao
from app.schemas import TransacaoCreate


class TransacaoDuplicada(Exception):
    pass


def criar_transacao(db: Session, dados: TransacaoCreate) -> Transacao:
    existente = db.scalar(
        select(Transacao).where(Transacao.id_externo == dados.id_externo)
    )
    if existente is not None:
        raise TransacaoDuplicada(
            f"Já existe uma transação com id_externo '{dados.id_externo}'."
        )

    transacao = Transacao(
        id_externo=dados.id_externo,
        descricao_original=dados.descricao_original,
        valor=dados.valor,
        data=dados.data,
    )
    db.add(transacao)
    db.commit()
    db.refresh(transacao)
    return transacao


def listar_transacoes(db: Session) -> list[Transacao]:
    return list(db.scalars(select(Transacao).order_by(Transacao.id)).all())