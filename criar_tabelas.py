import subprocess
import sys
from pathlib import Path

def executar_sql_unico(caminho_arquivo, servidor, banco, usuario, senha):
    arquivo = Path(caminho_arquivo)

    if not arquivo.is_file():
        print(f"Erro: O arquivo '{caminho_arquivo}' não foi encontrado.")
        sys.exit(1)

    print(f"Executando '{arquivo.name}' no servidor '{servidor}'...\n")

    comando = [
        "sqlcmd",
        "-S", servidor,       # Endpoint do RDS (ex: https://amazonaws.com,1433)
        "-d", banco,          # Nome do banco de dados
        "-U", usuario,        # Usuário master ou do banco
        "-P", senha,          # Senha
        "-i", str(arquivo),   # Caminho do arquivo .sql
        "-f", "65001",        # Força encoding UTF-8
        "-N",                 # Criptografa a conexão TLS
        "-C",                 # Confia no certificado do servidor
        "-b"                  # Retorna erro ao sistema se alguma instrução SQL falhar
    ]

    resultado = subprocess.run(comando, capture_output=True, text=True)

    if resultado.returncode != 0:
        print(f"[ERRO] Falha ao executar '{arquivo.name}':")
        print(resultado.stderr or resultado.stdout)
        sys.exit(1)
    else:
        if resultado.stdout.strip():
            print("Saída do SQL Server:")
            print(resultado.stdout.strip())
        print(f"\n[OK] '{arquivo.name}' executado com sucesso!")

if __name__ == "__main__":
    if len(sys.argv) < 6:
        print("Uso: python executar_arquivo_unico.py <caminho_arquivo.sql> <endpoint_rds> <banco> <usuario> <senha>")
    else:
        executar_sql_unico(
            sys.argv[1],
            sys.argv[2],
            sys.argv[3],
            sys.argv[4],
            sys.argv[5]
        )
