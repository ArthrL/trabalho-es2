from datetime import date
from decimal import Decimal

from sqlalchemy import Boolean, Date, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Categoria(Base):
    __tablename__ = "categorias"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(50), unique=True)
    teto_mensal: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)

    regras: Mapped[list["RegraTraducao"]] = relationship(back_populates="categoria")
    despesas: Mapped[list["Despesa"]] = relationship(back_populates="categoria")


class RegraTraducao(Base):
    """Regra que transforma um texto confuso da fatura no nome real da loja."""
    __tablename__ = "regras_traducao"

    id: Mapped[int] = mapped_column(primary_key=True)
    palavra_chave: Mapped[str] = mapped_column(String(80), unique=True)
    nome_estabelecimento: Mapped[str] = mapped_column(String(100))
    categoria_id: Mapped[int] = mapped_column(ForeignKey("categorias.id"))

    categoria: Mapped["Categoria"] = relationship(back_populates="regras")


class Transacao(Base):
    """Dado bruto, como veio do banco (Open Finance)."""
    __tablename__ = "transacoes"

    id: Mapped[int] = mapped_column(primary_key=True)
    id_externo: Mapped[str] = mapped_column(String(60), unique=True)
    descricao_original: Mapped[str] = mapped_column(String(200))
    valor: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    data: Mapped[date] = mapped_column(Date)
    processada: Mapped[bool] = mapped_column(Boolean, default=False)

    despesa: Mapped["Despesa | None"] = relationship(back_populates="transacao")


class Despesa(Base):
    """Dado limpo: já traduzido e categorizado."""
    __tablename__ = "despesas"

    id: Mapped[int] = mapped_column(primary_key=True)
    transacao_id: Mapped[int] = mapped_column(ForeignKey("transacoes.id"), unique=True)
    categoria_id: Mapped[int] = mapped_column(ForeignKey("categorias.id"))
    nome_traduzido: Mapped[str] = mapped_column(String(100))
    valor: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    data: Mapped[date] = mapped_column(Date)

    transacao: Mapped["Transacao"] = relationship(back_populates="despesa")
    categoria: Mapped["Categoria"] = relationship(back_populates="despesas")