import sys
from pathlib import Path

def dividir_arquivo(caminho_entrada, linhas_por_arquivo):
    arquivo = Path(caminho_entrada)
    
    if not arquivo.is_file():
        print(f"Erro: O arquivo '{caminho_entrada}' não foi encontrado.")
        return

    contador_arquivos = 1
    contador_linhas = 0
    arquivo_saida = None

    # encoding="utf-8" e newline="" garantem compatibilidade entre Windows e Linux
    with arquivo.open("r", encoding="utf-8", errors="replace") as f_in:
        for linha in f_in:
            if contador_linhas % linhas_por_arquivo == 0:
                if arquivo_saida:
                    arquivo_saida.close()
                
                nome_parte = f"{arquivo.stem}_parte_{contador_arquivos:03d}{arquivo.suffix}"
                caminho_saida = arquivo.parent / nome_parte
                arquivo_saida = caminho_saida.open("w", encoding="utf-8", newline="\n")
                contador_arquivos += 1

            arquivo_saida.write(linha)
            contador_linhas += 1

    if arquivo_saida:
        arquivo_saida.close()

    print(f"Concluído! {contador_linhas} linhas divididas em {contador_arquivos - 1} arquivo(s).")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Uso: python dividir_arquivo.py <arquivo> <linhas_por_parte>")
    else:
        dividir_arquivo(sys.argv[1], int(sys.argv[2]))
