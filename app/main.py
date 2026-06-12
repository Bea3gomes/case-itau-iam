import json
import os
import re
import httpx
import unicodedata
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, validator, EmailStr
from datetime import date
from itertools import permutations
from itertools import product
from app.database import engine, Base
from fastapi import FastAPI
from app.database import engine, Base
from app.api.v1.pessoas import router as pessoas_router
from fastapi import Header, HTTPException, Request 
from fastapi.responses import JSONResponse

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Cadastro de Pessoas - Itaú Case")

# Registrar rotas
app.include_router(pessoas_router, prefix="/pessoas", tags=["Pessoas"])

# Cria as tabelas no banco de dados automaticamente
Base.metadata.create_all(bind=engine)

DATA_FILE = "pessoas.json"

def remover_acentos(texto):
    return ''.join(
        c for c in unicodedata.normalize('NFD', texto)
        if unicodedata.category(c) != 'Mn'
    )
# Função utilitária (fora da classe)
def validar_cpf(cpf):
    cpf = re.sub(r'\D', '', cpf)
    if len(cpf) != 11 or cpf == cpf[0] * 11: return False
    for i in range(9, 11):
        value = sum((int(cpf[num]) * ((i + 1) - num) for num in range(0, i)))
        digit = ((value * 10) % 11) % 10
        if digit != int(cpf[i]): return False
    return True

class PessoaRequest(BaseModel):
    nome_completo: str
    tipo_documento: str  
    documento: str
    email: EmailStr
    data_nascimento: date
    cep: str
    numero: str = ""
    complemento: str = ""

    # ... (Mantenha seus outros validadores aqui: nome_valido, data_valida, etc)

    @validator('documento')
    def documento_valido(cls, v, values):
        tipo = values.get('tipo_documento', 'cpf')
        limpo = re.sub(r'\D', '', v)
        if tipo == 'cpf' and not validar_cpf(limpo):
            raise ValueError('CPF inválido')
        elif tipo == 'rg' and len(limpo) < 7:
            raise ValueError('RG inválido')
        elif tipo == 'cnh' and len(limpo) != 11:
            raise ValueError('CNH inválida')
        return v
    

    @validator('nome_completo')
    def nome_valido(cls, v):

        if not v or not v.strip():
            raise ValueError('Nome é obrigatório')

        # Remove acentos automaticamente
        v = remover_acentos(v.strip())

        # Remove espaços duplicados
        v = re.sub(r'\s+', ' ', v)

        # Padroniza
        v = v.upper()

        # Apenas letras e espaços
        if not re.match(r'^[A-Z\s]+$', v):
            raise ValueError(
                'Nome deve conter apenas letras'
            )

        partes = v.split()

        # Exige nome e sobrenome
        if len(partes) < 2:
            raise ValueError(
                'Informe nome e sobrenome'
            )

        return v

    @validator('documento')
    def documento_valido(cls, v, values):
        tipo = values.get('tipo_documento', 'cpf')
        limpo = re.sub(r'\D', '', v)
        
        if tipo == 'cpf':
            if not validar_cpf(limpo):
                raise ValueError('CPF inválido: numeração matemática incorreta')
        elif tipo == 'rg' and len(limpo) < 7:
            raise ValueError('RG deve conter pelo menos 7 dígitos')
            
        return v # Retorna o valor tratado

    @validator('data_nascimento')
    def data_valida(cls, v):
        if v > date.today():
            raise ValueError('Data de nascimento não pode ser futura')
        return v

    @validator('cep')
    def cep_valido(cls, v):
        v = re.sub(r'\D', '', v)
        if len(v) != 8:
            raise ValueError('CEP deve ter 8 números')
        return v

def carregar_pessoas():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def salvar_pessoas(pessoas):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(pessoas, f, indent=2, default=str)

import itertools

def gerar_login(nome_completo, logins_existentes):
    """
    Gera login de 7 caracteres, sem números, garantindo unicidade.
    Substitui o preenchimento por 'x' por uma lógica de preenchimento cíclico.
    """
    
    def preencher_ciclico(texto, tamanho=7):
        """Repete as letras do texto até atingir o tamanho desejado."""
        if not texto: return "aaaaaaa"
        return (texto * ((tamanho // len(texto)) + 1))[:tamanho]

    nome_clean = remover_acentos(nome_completo.strip().lower()).replace(" ", "")
    partes = nome_completo.strip().lower().split()
    
    if not partes:
        return "aaaaaaa"

    primeiro = remover_acentos(partes[0])
    ultimo = remover_acentos(partes[-1]) if len(partes) > 1 else primeiro

    candidatos = []

    # 1) Primeiros 7 do primeiro nome
    candidatos.append(preencher_ciclico(primeiro, 7))

    # 2) 4 do primeiro + 3 do último
    combinado = preencher_ciclico(primeiro[:4] + ultimo[:3], 7)
    candidatos.append(combinado)

    # 3) 3 do primeiro + 4 do último
    combinado2 = preencher_ciclico(primeiro[:3] + ultimo[:4], 7)
    candidatos.append(combinado2)

    # 4) Últimos 7 do nome completo
    if len(nome_clean) >= 7:
        candidatos.append(nome_clean[-7:])
    else:
        candidatos.append(preencher_ciclico(nome_clean, 7))

    # 5) Primeira do primeiro + 6 do último
    candidatos.append(preencher_ciclico(primeiro[0] + ultimo[:6], 7))

    # Remove duplicatas mantendo a ordem
    candidatos = list(dict.fromkeys(candidatos))

    # Tenta usar os candidatos baseados no nome
    for cand in candidatos:
        if cand not in logins_existentes:
            return cand

    # Fallback: Produto cartesiano alfabético (sem números)
    # Gera sequências como 'aaaaaa', 'aaaab', 'aaaac'...
    for letras in itertools.product('abcdefghijklmnopqrstuvwxyz', repeat=2):
        tentativa = preencher_ciclico(primeiro[:5], 5) + ''.join(letras)
        if tentativa not in logins_existentes:
            return tentativa

    raise ValueError("Não foi possível gerar login único")

    
from fastapi.responses import FileResponse

@app.get("/logo.png")
def logo():
    return FileResponse("static/logo.png")

@app.get("/")
def formulario():
    return FileResponse("static/index.html")

@app.get("/health")
def health():
    return {"status": "ok"}



@app.get("/pessoas")
def listar_pessoas(request: Request):
    # 1. Tenta identificar o usuário pelo cookie (nome "login" ou conforme estiver no seu F12)
    # Se você não tem certeza do nome, vamos verificar se o servidor consegue ler o que o navegador enviou
    usuario_atual = request.cookies.get("login") 
    
    # 2. Se não for admin, não damos erro. 
    # Devolvemos uma lista VAZIA. O front-end vai achar que não há cadastros, 
    # mas a segurança está mantida (o dado não sai do servidor).
    if usuario_atual != "admin":
        return [] 
    
    # 3. Se for admin, devolve a lista real
    return carregar_pessoas()


@app.post("/pessoas")
async def cadastrar_pessoa(pessoa: PessoaRequest):
    print("Dados recebidos:", pessoa.dict()) 
    pessoas = carregar_pessoas()
    logins_existentes = [p["login"] for p in pessoas]
    doc_limpo = re.sub(r'\D', '', pessoa.documento)

    # 1. Blindagem: Validação única de duplicidade
    for p in pessoas:
        if re.sub(r'\D', '', p["documento"]) == doc_limpo:
            raise HTTPException(status_code=400, detail="Este documento já possui cadastro ativo.")
        if p["email"].lower() == pessoa.email.lower():
            raise HTTPException(status_code=400, detail="E-mail já vinculado a outro cadastro.")

    # 2. Gera o login e a senha provisória
    login = gerar_login(pessoa.nome_completo, logins_existentes)
    senha_provisoria = f"{login}@2026"

    # 3. Consulta de CEP
    cep_limpo = re.sub(r'\D', '', pessoa.cep)
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"https://viacep.com.br/ws/{cep_limpo}/json/")
        
        if response.status_code != 200 or response.json().get("erro"):
            raise HTTPException(status_code=400, detail="CEP não encontrado ou inválido.")
        
        dados_cep = response.json()
        endereco = {
            "logradouro": dados_cep.get("logradouro", ""),
            "bairro": dados_cep.get("bairro", ""),
            "cidade": dados_cep.get("localidade", ""),
            "uf": dados_cep.get("uf", ""),
            "numero": pessoa.numero,
            "complemento": pessoa.complemento
        }
    except Exception:
        raise HTTPException(status_code=400, detail="Falha de conexão com serviço de CEP.")

    # 4. Gravação dos dados
    novo_id = max([p.get("id", 0) for p in pessoas], default=0) + 1
    
    pessoa_dict = pessoa.dict()
    pessoa_dict["id"] = novo_id
    pessoa_dict["login"] = login
    pessoa_dict["senha_provisoria"] = senha_provisoria # Senha salva aqui
    pessoa_dict["endereco"] = endereco
    pessoa_dict["data_nascimento"] = pessoa_dict["data_nascimento"].isoformat()
    
    pessoas.append(pessoa_dict)
    salvar_pessoas(pessoas)

    # 5. Retorno com os dados para o Front-end exibir
    return {
        "mensagem": "Identidade gerada e registrada com sucesso.",
        "login": login,
        "senha_provisoria": senha_provisoria,
        "id": novo_id
    }

@app.post("/verificar-login")
async def verificar_login(credenciais: dict):
    login = credenciais.get("login")
    senha = credenciais.get("senha")
    
    # Admin
    if login == "admin" and senha == "admin123":
        return {"status": "sucesso", "nome": "Administrador", "role": "admin"}

    # Usuários comuns (cadastrados via formulário)
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            pessoas = json.load(f)
        for p in pessoas:
            if p.get("login") == login and p.get("senha_provisoria") == senha:
                return {"status": "sucesso", "nome": p.get("nome_completo"), "role": "user"}
    
    # Se não encontrou
    raise HTTPException(status_code=401, detail="Usuário ou senha inválidos.")