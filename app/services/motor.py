from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Categoria, Despesa, RegraTraducao, Transacao

CATEGORIA_NEUTRA = "Outros"


class TransacaoNaoEncontrada(Exception):
    pass


class TransacaoJaProcessada(Exception):
    pass


class CategoriaNeutraAusente(Exception):
    pass


# ---------- Filtro 1: tradução ----------
def traduzir(db: Session, descricao_original: str) -> RegraTraducao | None:
    """Acha a regra que casa com a descrição da fatura.

    Se mais de uma regra casar (ex.: "UBER" e "UBER EATS"),
    vence a mais específica, isto é, a de palavra-chave mais longa.
    """
    texto = descricao_original.upper()
    regras = db.scalars(select(RegraTraducao)).all()
    candidatas = [r for r in regras if r.palavra_chave in texto]
    if not candidatas:
        return None
    return max(candidatas, key=lambda r: len(r.palavra_chave))


# ---------- Filtro 2: categorização ----------
def categorizar(db: Session, regra: RegraTraducao | None) -> Categoria:
    """Usa a categoria da regra; sem regra, cai na categoria neutra."""
    if regra is not None:
        return regra.categoria

    neutra = db.scalar(select(Categoria).where(Categoria.nome == CATEGORIA_NEUTRA))
    if neutra is None:
        raise CategoriaNeutraAusente("Categoria 'Outros' não cadastrada. Rode o seed.py.")
    return neutra


# ---------- Filtro 3: geração da despesa limpa ----------
def gerar_despesa(transacao: Transacao, regra: RegraTraducao | None, categoria: Categoria) -> Despesa:
    nome = regra.nome_estabelecimento if regra else transacao.descricao_original
    return Despesa(
        transacao_id=transacao.id,
        categoria_id=categoria.id,
        nome_traduzido=nome,
        valor=transacao.valor,
        data=transacao.data,
    )


# ---------- Pipeline completo ----------
def processar_transacao(db: Session, transacao_id: int) -> Despesa:
    transacao = db.get(Transacao, transacao_id)
    if transacao is None:
        raise TransacaoNaoEncontrada(f"Transação {transacao_id} não encontrada.")
    if transacao.processada:
        raise TransacaoJaProcessada(f"Transação {transacao_id} já foi processada.")

    regra = traduzir(db, transacao.descricao_original)
    categoria = categorizar(db, regra)
    despesa = gerar_despesa(transacao, regra, categoria)

    transacao.processada = True
    db.add(despesa)
    db.commit()
    db.refresh(despesa)
    return despesa