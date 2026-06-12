# Case Técnico Itaú – Cadastro de Pessoas IAM
Autora: Beatriz Gomes
Vaga: Engenharia de Software Júnior

## O que é este projeto
Aplicação full-stack desenvolvida para o processo seletivo do Itaú Unibanco. O sistema realiza o cadastro de pessoas com validações rigorosas, geração automática de login único (seguindo regras de composição e unicidade) e persistência de dados. A aplicação foi estruturada com foco em boas práticas de engenharia, separação de responsabilidades (Front-end e Back-end) e segurança.

## Tecnologias Utilizadas
Back-end: Python, FastAPI, Pydantic.
Front-end: HTML, CSS, JavaScript (Vanilla).
Testes: Pytest.
Outros: Docker, ViaCEP API.

## Lógica do Login
O sistema implementa uma estratégia determinística para gerar logins únicos de 7 caracteres:

- Extração de padrões baseados no nome do usuário.
- Consulta em tempo real à base de dados para garantir unicidade.
- Em caso de colisão, o sistema aplica um mecanismo de fallback, alterando combinações de partes do nome e adicionando sufixos sequenciais, garantindo que a regra de "7 caracteres, sem números" seja sempre respeitada.

## Regras de Segurança
O controle de acesso foi implementado na camada de API:

- A rota de listagem de usuários (/pessoas) possui uma trava de segurança que verifica o privilégio do usuário.
- O acesso completo à listagem é restrito ao perfil de administrador.
- Usuários comuns possuem acesso restrito apenas ao seu próprio fluxo de cadastro, protegendo dados sensíveis como CPF e e-mail.

## Instruções de Execução

### Pré-requisitos
Python 3.10 ou superior instalado.
Gerenciador de pacotes pip.

### Configuração e Execução
Clone o repositório em sua máquina local.

Crie e ative um ambiente virtual:
Windows: python -m venv venv e venv\Scripts\activate

Instale as dependências:
pip install fastapi uvicorn sqlalchemy pydantic email-validator httpx pytest

Inicie o servidor:
uvicorn main:app --reload

Acesse no navegador: http://localhost:8000

#### Execução via Docker
Caso prefira rodar via container:

docker-compose up --build

Acesse: http://localhost:8000

## Testes Automatizados
O projeto contém suíte de testes unitários para validar as regras de negócio:

Execute no terminal: pytest

- O sistema validará automaticamente os cadastros, duplicidades e autenticação.

## Decisões Técnicas
- FastAPI: Escolhido pela alta performance e validação nativa de modelos.
- Persistência: Arquivo JSON para simplificação, estruturado para permitir futura migração para bancos relacionais.
- Segurança: Implementada via verificação de sessão/role, garantindo que usuários comuns não visualizem dados sensíveis de terceiros.
- Normalização: Utilização de unicodedata para tratar acentuação, garantindo que os dados persistidos estejam em conformidade com as regras do case.

- [📄 Clique aqui para acessar o Documento de Evidências Técnicas (PDF)](./EVIDENCIAS_CASE_ITAU_BEATRIZ_GOMES.pdf)
