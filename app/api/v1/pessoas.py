from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.api.deps import get_db
from app.schemas.pessoa import PessoaCreate, Pessoa
from app.services.pessoa_service import criar_nova_pessoa

router = APIRouter()

@router.post("/", response_model=dict)
def cadastrar_pessoa(pessoa: PessoaCreate, db: Session = Depends(get_db)):
    # Aqui você pode reutilizar sua lógica de geração de login/validação
    # Por ora, um placeholder para o login:
    login = pessoa.nome_completo.split()[0].lower() + "123"
    
    nova_pessoa, senha_provisoria = criar_nova_pessoa(db, pessoa, login)
    
    return {
        "mensagem": "Identidade gerada e registrada com sucesso.",
        "login": nova_pessoa.login,
        "senha_provisoria": senha_provisoria,
        "id": nova_pessoa.id
    }
    @router.get("/", response_model=list[Pessoa])
    def listar_pessoas(
        db: Session = Depends(get_db), 
        admin: PessoaModel = Depends(get_current_admin) # A trava: só admin passa aqui
    ):
        pessoas = db.query(PessoaModel).all()
        return pessoas