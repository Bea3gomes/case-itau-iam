from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.api.deps import get_db
from app.models.pessoa import Pessoa
from jose import jwt, JWTError

# O segredo deve ser configurado no seu .env futuramente
SECRET_KEY = "SUPER_SECRET_KEY_MUDE_ISSO"
ALGORITHM = "HS256"

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: int = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401)
    except JWTError:
        raise HTTPException(status_code=401)
    
    user = db.query(Pessoa).filter(Pessoa.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=401)
    return user

def get_current_admin(current_user: Pessoa = Depends(get_current_user)):
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Acesso restrito a administradores")
    return current_user