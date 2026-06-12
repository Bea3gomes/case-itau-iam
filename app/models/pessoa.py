from sqlalchemy import Column, Integer, String, Date, Boolean
from app.database import Base

class Pessoa(Base):
    __tablename__ = "pessoas"
    
    id = Column(Integer, primary_key=True, index=True)
    nome_completo = Column(String, nullable=False)
    documento = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    login = Column(String, unique=True, index=True)
    senha_hash = Column(String, nullable=False)
    cep = Column(String)
    logradouro = Column(String)
    bairro = Column(String)
    cidade = Column(String)
    uf = Column(String)
    numero = Column(String)
    complemento = Column(String)
    is_admin = Column(Boolean, default=False)