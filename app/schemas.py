from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class TransacaoCreate(BaseModel):
    id_externo: str = Field(min_length=1, max_length=60)
    descricao_original: str = Field(min_length=1, max_length=200)
    valor: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    data: date

    @field_validator("descricao_original")
    @classmethod
    def descricao_nao_vazia(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("A descrição não pode ser vazia.")
        return v

    @field_validator("data")
    @classmethod
    def data_nao_futura(cls, v: date) -> date:
        if v > date.today():
            raise ValueError("A data não pode estar no futuro.")
        return v


class TransacaoOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    id_externo: str
    descricao_original: str
    valor: Decimal
    data: date
    processada: bool


class CategoriaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    teto_mensal: Decimal


class DespesaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome_traduzido: str
    valor: Decimal
    data: date
    categoria: CategoriaOut


class LimiteUpdate(BaseModel):
    teto_mensal: Decimal = Field(ge=0, max_digits=12, decimal_places=2)


class AlertaOut(BaseModel):
    categoria: str
    teto_mensal: Decimal
    total_gasto: Decimal
    percentual_usado: Decimal
    status: str
    alerta: bool


class DashboardCategoriaOut(BaseModel):
    categoria: str
    total: Decimal
    total_fantasmas: Decimal
    quantidade: int


class DashboardEstabelecimentoOut(BaseModel):
    nome: str
    total: Decimal
    quantidade: int


class DashboardDiaOut(BaseModel):
    data: date
    total_fantasmas: Decimal
    quantidade: int


class DashboardOut(BaseModel):
    mes: str
    total_gasto: Decimal
    total_fantasmas: Decimal
    percentual_fantasmas: Decimal
    por_categoria: list[DashboardCategoriaOut]
    maiores_estabelecimentos: list[DashboardEstabelecimentoOut]
    por_dia: list[DashboardDiaOut] = []