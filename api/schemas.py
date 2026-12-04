from datetime import datetime
from typing import Literal

from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    ConfigDict,
    model_validator
)


class SchemaBase(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )


class ParticipanteCreate(SchemaBase):
    nome: str = Field(min_length=2, max_length=150)
    email: EmailStr = Field(max_length=254)


class EventoCreate(SchemaBase):
    titulo: str = Field(min_length=3, max_length=200)
    inicio: datetime
    fim: datetime
    capacidade: int = Field(gt=0, le=100000, strict=True)

    @model_validator(mode="after")
    def validar_periodo(self):
        if self.inicio.tzinfo is not None or self.fim.tzinfo is not None:
            raise ValueError(
                "Informe datas sem fuso horario"
            )

        if self.fim <= self.inicio:
            raise ValueError(
                "O fim deve ser posterior ao inicio"
            )

        return self


class InscricaoCreate(SchemaBase):
    participante_id: int = Field(
        gt=0, le=18446744073709551615, strict=True
    )
    evento_id: int = Field(
        gt=0, le=18446744073709551615, strict=True
    )


class EventoSituacao(SchemaBase):
    situacao: Literal[
        "PLANEJADO",
        "ABERTO",
        "ENCERRADO",
        "CANCELADO"
    ]


class InscricaoSituacao(SchemaBase):
    situacao: Literal[
        "CONFIRMADA",
        "CANCELADA"
    ]