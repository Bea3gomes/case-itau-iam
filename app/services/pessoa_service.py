from sqlalchemy.orm import Session
from app.models.pessoa import Pessoa
from app.schemas.pessoa import PessoaCreate
from app.core.security import get_password_hash

def criar_nova_pessoa(db: Session, pessoa: PessoaCreate, login: str):
    # Lógica de salvar no banco com a senha já com hash
    senha_provisoria = f"{login}@2026"
    db_pessoa = Pessoa(
        **pessoa.dict(),
        login=login,
        senha_hash=get_password_hash(senha_provisoria)
    )
    db.add(db_pessoa)
    db.commit()
    db.refresh(db_pessoa)
    return db_pessoa, senha_provisoria