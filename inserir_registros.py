import subprocess
import sys
from pathlib import Path

def executar_lotes_sql(pasta, prefixo, servidor, banco, usuario, senha):
    diretorio = Path(pasta)
    # Busca e ordena os arquivos (ex: dados_parte_001.sql, dados_parte_002.sql...)
    arquivos = sorted(diretorio.glob(f"{prefixo}_parte_*.sql"))

    if not arquivos:
        print(f"Nenhum arquivo encontrado com o padrão '{prefixo}_parte_*.sql' em '{pasta}'.")
        return

    print(f"Encontrados {len(arquivos)} arquivo(s). Iniciando execução no RDS...\n")

    for arquivo in arquivos:
        print(f"Executando: {arquivo.name}...")
        
        comando = [
            "sqlcmd",
            "-S", servidor,       # Endpoint do RDS (ex: https://amazonaws.com,1433)
            "-d", banco,          # Nome do banco de dados
            "-U", usuario,        # Usuário master ou do banco
            "-P", senha,          # Senha
            "-i", str(arquivo),   # Arquivo .sql de entrada
            "-f", "65001",        # Força encoding UTF-8 (evita problemas com acentos)
            "-N",                 # Criptografa a conexão (exigido/recomendado no RDS)
            "-C",                 # Confia no certificado do servidor (evita erro de CA local)
            "-b"                  # Faz o sqlcmd retornar código de erro se alguma query falhar
        ]

        resultado = subprocess.run(comando, capture_output=True, text=True)

        if resultado.returncode != 0:
            print(f"\n[ERRO] Falha ao executar '{arquivo.name}':")
            print(resultado.stderr or resultado.stdout)
            print("Execução interrompida para evitar inconsistência nos dados.")
            sys.exit(1)
        else:
            print(f"[OK] {arquivo.name} concluído.")

    print("\nTodos os arquivos foram executados com sucesso!")

if __name__ == "__main__":
    if len(sys.argv) < 7:
        print("Uso: python executar_sql.py <pasta> <prefixo> <endpoint_rds> <banco> <usuario> <senha>")
    else:
        executar_lotes_sql(
            sys.argv[1],
            sys.argv[2],
            sys.argv[3],
            sys.argv[4],
            sys.argv[5],
            sys.argv[6]
        )
