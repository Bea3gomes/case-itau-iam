"""
Testes automatizados para o backend do Case Itaú.
Validam cadastro, validações, geração de login, segurança da lista e autenticação.

Comportamento real do backend:
- Nome com acento: converte para sem acento e aceita (status 200).
- CPF inválido: retorna 422 (validação do Pydantic).
- Data futura: retorna 422.
- CEP com formato inválido: retorna 422 (validação do Pydantic).
- CEP válido mas não encontrado: retorna 400 (ViaCEP retorna erro).
- Duplicidade de e-mail/CPF: retorna 400 (validação customizada).
- Listagem de pessoas: usa cookie 'login'. Admin (cookie='admin') vê lista; outros vêem lista vazia.
- Login (endpoint /verificar-login): retorna role 'admin' ou 'user'.
"""

import pytest
from fastapi.testclient import TestClient
import json
import os
import sys

# Ajusta o path para importar o main.py (que está em app/main.py)
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app.main import app

client = TestClient(app)

# Limpa o arquivo pessoas.json antes de cada teste
@pytest.fixture(autouse=True)
def limpar_arquivo():
    if os.path.exists("pessoas.json"):
        os.remove("pessoas.json")
    with open("pessoas.json", "w", encoding="utf-8") as f:
        json.dump([], f)
    yield
    if os.path.exists("pessoas.json"):
        os.remove("pessoas.json")

# Testes de Cadastro (POST /pessoas)
def test_cadastro_sucesso():
    """Cadastro com dados válidos deve retornar 200, login e senha."""
    dados = {
        "nome_completo": "MARIA SILVA SOUZA",
        "tipo_documento": "cpf",
        "documento": "52998224725",   # CPF válido
        "email": "maria@email.com",
        "data_nascimento": "1990-05-15",
        "cep": "01001000",
        "numero": "100",
        "complemento": "Apto 1"
    }
    response = client.post("/pessoas", json=dados)
    assert response.status_code == 200
    json_resp = response.json()
    assert "login" in json_resp
    assert "senha_provisoria" in json_resp
    assert len(json_resp["login"]) == 7
    assert json_resp["login"].islower()
    assert json_resp["senha_provisoria"] == f"{json_resp['login']}@2026"

def test_cadastro_nome_com_acento():
    """Backend converte acentos automaticamente e aceita (200)."""
    dados = {
        "nome_completo": "João Silva",
        "tipo_documento": "cpf",
        "documento": "52998224725",
        "email": "joao@email.com",
        "data_nascimento": "1990-05-15",
        "cep": "01001000",
        "numero": "100"
    }
    response = client.post("/pessoas", json=dados)
    assert response.status_code == 200   # converteu e aceitou

def test_cadastro_cpf_invalido():
    """CPF inválido retorna 422 (validação do Pydantic)."""
    dados = {
        "nome_completo": "ANA BEATRIZ GOMES",
        "tipo_documento": "cpf",
        "documento": "12345678900",  # CPF inválido (sequência)
        "email": "ana@email.com",
        "data_nascimento": "1995-08-20",
        "cep": "01001000",
        "numero": "50"
    }
    response = client.post("/pessoas", json=dados)
    assert response.status_code in [400, 422]   # 422 é o código real do Pydantic

def test_cadastro_data_futura():
    """Data de nascimento futura retorna 422 (validação Pydantic)."""
    dados = {
        "nome_completo": "CARLOS ALMEIDA",
        "tipo_documento": "cpf",
        "documento": "52998224725",   # CPF válido
        "email": "carlos@email.com",
        "data_nascimento": "2030-01-01",
        "cep": "01001000",
        "numero": "10"
    }
    response = client.post("/pessoas", json=dados)
    assert response.status_code in [400, 422]

def test_cadastro_cep_invalido():
    """CEP com formato inválido (00000000) retorna 422 (validação Pydantic)."""
    dados = {
        "nome_completo": "FERNANDA LIMA",
        "tipo_documento": "cpf",
        "documento": "52998224725",
        "email": "fernanda@email.com",
        "data_nascimento": "1985-07-22",
        "cep": "00000000",   # formato inválido
        "numero": "200"
    }
    response = client.post("/pessoas", json=dados)
    assert response.status_code in [400, 422]

def test_cadastro_email_invalido():
    """E-mail mal formatado retorna 422 (Pydantic)."""
    dados = {
        "nome_completo": "RAFAEL SOUZA",
        "tipo_documento": "cpf",
        "documento": "52998224725",
        "email": "rafaelinvalido",
        "data_nascimento": "1998-12-10",
        "cep": "01001000",
        "numero": "300"
    }
    response = client.post("/pessoas", json=dados)
    assert response.status_code == 422

def test_cadastro_duplicidade_cpf():
    """Mesmo CPF não pode ser cadastrado duas vezes (400)."""
    dados1 = {
        "nome_completo": "JOSE CARLOS",
        "tipo_documento": "cpf",
        "documento": "52998224725",
        "email": "jose@email.com",
        "data_nascimento": "1990-01-01",
        "cep": "01001000",
        "numero": "1"
    }
    client.post("/pessoas", json=dados1)
    dados2 = {
        "nome_completo": "JOSE CARLOS",
        "tipo_documento": "cpf",
        "documento": "52998224725",
        "email": "jose2@email.com",
        "data_nascimento": "1990-01-01",
        "cep": "01001000",
        "numero": "2"
    }
    response = client.post("/pessoas", json=dados2)
    assert response.status_code == 400
    assert "documento já possui cadastro ativo" in response.text

def test_cadastro_duplicidade_email():
    """Mesmo e-mail não pode ser cadastrado duas vezes (400)."""
    dados1 = {
        "nome_completo": "LUCIANA PIRES",
        "tipo_documento": "cpf",
        "documento": "52998224725",   # CPF válido
        "email": "luciana@email.com",
        "data_nascimento": "1992-03-15",
        "cep": "01001000",
        "numero": "4"
    }
    resp1 = client.post("/pessoas", json=dados1)
    assert resp1.status_code == 200   # primeiro cadastro deve funcionar

    dados2 = {
        "nome_completo": "LUCIANA PIRES",
        "tipo_documento": "cpf",
        "documento": "93541134780",   # outro CPF válido (diferente do primeiro)
        "email": "luciana@email.com", # mesmo e-mail
        "data_nascimento": "1992-03-15",
        "cep": "01001000",
        "numero": "5"
    }
    response = client.post("/pessoas", json=dados2)
    assert response.status_code == 400
    assert "E-mail já vinculado" in response.text

def test_geracao_login_unico():
    """Dois cadastros com mesmo nome geram logins diferentes."""
    dados1 = {
        "nome_completo": "BIA LOPES",
        "tipo_documento": "cpf",
        "documento": "52998224725",
        "email": "bia1@email.com",
        "data_nascimento": "1995-05-05",
        "cep": "01001000",
        "numero": "10"
    }
    resp1 = client.post("/pessoas", json=dados1)
    assert resp1.status_code == 200
    login1 = resp1.json()["login"]

    dados2 = {
        "nome_completo": "BIA LOPES",
        "tipo_documento": "cpf",
        "documento": "93541134780",   # CPF válido diferente
        "email": "bia2@email.com",
        "data_nascimento": "1995-05-05",
        "cep": "01001000",
        "numero": "11"
    }
    resp2 = client.post("/pessoas", json=dados2)
    assert resp2.status_code == 200
    login2 = resp2.json()["login"]
    assert login1 != login2

# Testes de Listagem (GET /pessoas) - segurança via cookie
def test_listar_pessoas_como_admin():
    """Admin (cookie login=admin) recebe a lista de pessoas."""
    dados = {
        "nome_completo": "ADMIN TESTE",
        "tipo_documento": "cpf",
        "documento": "52998224725",
        "email": "admin@test.com",
        "data_nascimento": "1980-01-01",
        "cep": "01001000",
        "numero": "99"
    }
    client.post("/pessoas", json=dados)
    response = client.get("/pessoas", cookies={"login": "admin"})
    assert response.status_code == 200
    lista = response.json()
    assert isinstance(lista, list)
    assert len(lista) > 0

def test_listar_pessoas_como_usuario_comum():
    """Usuário comum (cookie login diferente de 'admin') vê lista vazia."""
    response = client.get("/pessoas", cookies={"login": "qualquer"})
    assert response.status_code == 200
    assert response.json() == []

def test_listar_pessoas_sem_cookie():
    """Sem cookie, assume não admin → lista vazia."""
    response = client.get("/pessoas")
    assert response.status_code == 200
    assert response.json() == []

# Testes de Autenticação (/verificar-login)
def test_verificar_login_admin():
    """Credenciais do admin retornam role='admin'."""
    response = client.post("/verificar-login", json={"login": "admin", "senha": "admin123"})
    assert response.status_code == 200
    data = response.json()
    assert data["role"] == "admin"
    assert data["nome"] == "Administrador"

def test_verificar_login_usuario_cadastrado():
    """Usuário comum cadastrado via formulário deve obter role='user'."""
    dados = {
        "nome_completo": "USUARIO TESTE",
        "tipo_documento": "cpf",
        "documento": "52998224725",
        "email": "user@test.com",
        "data_nascimento": "1990-01-01",
        "cep": "01001000",
        "numero": "77"
    }
    resp_cad = client.post("/pessoas", json=dados)
    assert resp_cad.status_code == 200
    login = resp_cad.json()["login"]
    senha = resp_cad.json()["senha_provisoria"]

    response = client.post("/verificar-login", json={"login": login, "senha": senha})
    assert response.status_code == 200
    data = response.json()
    assert data["role"] == "user"
    assert data["nome"] == "USUARIO TESTE"

def test_verificar_login_invalido():
    """Credenciais inválidas retornam 401."""
    response = client.post("/verificar-login", json={"login": "inexistente", "senha": "123"})
    assert response.status_code == 401