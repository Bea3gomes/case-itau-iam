import os
import sys

# Adiciona a pasta atual ao caminho do Python
sys.path.append(os.getcwd())

try:
    from app.schemas.pessoa import PessoaCreate
    print("SUCESSO: O Python encontrou o arquivo!")
except Exception as e:
    print(f"ERRO: {e}")