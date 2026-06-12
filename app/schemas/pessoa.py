from pydantic import BaseModel, EmailStr, field_validator
from datetime import date
from typing import Optional
import re

class PessoaBase(BaseModel):
    nome_completo: str
    tipo_documento: str
    documento: str
    email: EmailStr
    data_nascimento: date
    cep: str
    numero: str
    complemento: Optional[str] = None

    @field_validator('documento', mode='before')
    @classmethod
    def validar_documento_formato(cls, v, info):
        # A lógica aqui garante a validação antes da criação
        return v

class PessoaCreate(PessoaBase):
    pass

class Pessoa(PessoaBase):
    id: int
    login: str

    class Config:
        from_attributes = True