# Automação de Carga de Dados no SQL Server (AWS RDS)

Este repositório contém utilitários em Python multiplataforma (compatíveis com **Linux/Debian 13** e **Windows**) para criar a estrutura de tabelas e realizar a carga massiva de registros no **Amazon RDS (SQL Server)** via `sqlcmd`.

---

## 📋 Pré-requisitos

Antes de iniciar, garanta que o ambiente possui:

1. **Python 3.8+** instalado:
   - **Debian/Linux:** Geralmente já vem instalado (`python3 --version`).
   - **Windows:** Instale via [python.org](https://python.org) ou via terminal (`winget install Python.Python.3.12`).
2. **Utilitário `sqlcmd`** instalado e configurado no `PATH` do sistema:
   - **Windows:** Instale via terminal com `winget install Microsoft.Sqlcmd` ou instale o SQL Server Management Studio (SSMS).
   - **Debian/Linux:** Instale o pacote `mssql-tools18` da Microsoft e adicione `/opt/mssql-tools18/bin` à variável `PATH`.
3. **Acesso de rede ao Amazon RDS:**
   - A porta `1433` deve estar liberada no *Security Group* da instância RDS para o seu IP (ou acessível via túnel SSH).
   - O banco de dados **`PTBPABD`** deve estar previamente criado no servidor.

---

## 📂 Estrutura dos Arquivos

Certifique-se de que todos os arquivos abaixo estejam na mesma pasta:

- `criar_tabelas.py` — Executa um único script SQL para criação do esquema e das tabelas.
- `dividir_arquivo.py` — Divide arquivos SQL grandes em partes menores por quantidade de linhas.
- `inserir_registros.py` — Executa em ordem sequencial os lotes `.sql` gerados pela divisão.
- `DDL-MySQL.sql` — Script DDL contendo a estrutura das tabelas do banco universitário.
- `largeRelationsInsert.sql` — Script DML contendo os comandos `DELETE` e `INSERT` dos registros.

---

## 🚀 Passo a Passo de Execução

Abra o terminal na pasta do projeto e siga **exatamente** a ordem abaixo.

> **Nota:** Nos exemplos abaixo, substitua `<ENDPOINT_RDS>` pelo endereço do seu banco na AWS e `<SUA_SENHA>` pela senha do usuário `ptbpabd`.
>
> - No **Debian/Linux**, utilize `python3`.
> - No **Windows**, utilize `python`.

---

### Passo 1: Criar as tabelas no banco de dados

Execute o script `criar_tabelas.py` apontando para o arquivo `DDL-MySQL.sql`:

**Debian / Linux:**
```bash
python3 criar_tabelas.py DDL-MySQL.sql "<ENDPOINT_RDS>" PTBPABD ptbpabd "<SUA_SENHA>"
```

**Windows (CMD / PowerShell):**
```powershell
python criar_tabelas.py DDL-MySQL.sql "<ENDPOINT_RDS>" PTBPABD ptbpabd "<SUA_SENHA>"
```

**Parâmetros utilizados:**

| Posição | Valor / Placeholder | Descrição |
| :--- | :--- | :--- |
| **1º** | `DDL-MySQL.sql` | Caminho ou nome do arquivo `.sql` único que será executado. |
| **2º** | `"<ENDPOINT_RDS>"` | Endereço (endpoint) da instância RDS seguido da porta (ex: `ptbpabd.cjyop0mubasl.us-east-1.rds.amazonaws.com,1433`). |
| **3º** | `PTBPABD` | Nome do banco de dados de destino no SQL Server. |
| **4º** | `ptbpabd` | Nome do usuário com permissão de criação de tabelas no banco. |
| **5º** | `"<SUA_SENHA>"` | Senha do usuário `ptbpabd` (use aspas caso contenha caracteres especiais). |

---

### Passo 2: Dividir o arquivo de inserções em lotes

Para evitar sobrecarga de memória e *timeouts* durante o envio pela rede, divida o arquivo `largeRelationsInsert.sql` em blocos de **5.000 linhas**:

**Debian / Linux:**
```bash
python3 dividir_arquivo.py largeRelationsInsert.sql 5000
```

**Windows (CMD / PowerShell):**
```powershell
python dividir_arquivo.py largeRelationsInsert.sql 5000
```

**Parâmetros utilizados:**

| Posição | Valor | Descrição |
| :--- | :--- | :--- |
| **1º** | `largeRelationsInsert.sql` | Caminho ou nome do arquivo `.sql` original que será fatiado. |
| **2º** | `5000` | Quantidade máxima de linhas por arquivo gerado. |

> **Saída esperada:** O script criará arquivos numerados sequencialmente na mesma pasta (`largeRelationsInsert_parte_001.sql`, `largeRelationsInsert_parte_002.sql`, etc.).

---

### Passo 3: Inserir os registros em lote

Execute o script `inserir_registros.py` para rodar todos os arquivos divididos na ordem correta:

**Debian / Linux:**
```bash
python3 inserir_registros.py . largeRelationsInsert "<ENDPOINT_RDS>" PTBPABD ptbpabd "<SUA_SENHA>"
```

**Windows (CMD / PowerShell):**
```powershell
python inserir_registros.py . largeRelationsInsert "<ENDPOINT_RDS>" PTBPABD ptbpabd "<SUA_SENHA>"
```

**Parâmetros utilizados:**

| Posição | Valor / Placeholder | Descrição |
| :--- | :--- | :--- |
| **1º** | `.` | Diretório onde estão os arquivos divididos (`.` representa a pasta atual). |
| **2º** | `largeRelationsInsert` | Prefixo dos arquivos gerados no Passo 2 (o script buscará pelo padrão `<prefixo>_parte_*.sql`). |
| **3º** | `"<ENDPOINT_RDS>"` | Endereço (endpoint) da instância RDS seguido da porta `,1433`. |
| **4º** | `PTBPABD` | Nome do banco de dados de destino no SQL Server. |
| **5º** | `ptbpabd` | Nome do usuário com permissão de escrita (`INSERT`/`DELETE`) no banco. |
| **6º** | `"<SUA_SENHA>"` | Senha do usuário `ptbpabd`. |

---

## ⚠️ Observações Importantes

- **Compatibilidade DDL (`DDL-MySQL.sql`):** Embora o arquivo possua "MySQL" no nome, a sintaxe utilizada (`varchar`, `numeric`, `primary key`, `foreign key`, `check`) é padrão ANSI SQL e compatível com o **SQL Server**.
- **Interrupção em caso de falha:** Caso qualquer lote apresente erro durante a inserção, o script `inserir_registros.py` interromperá a execução imediatamente e exibirá o erro retornado pelo SQL Server para evitar inconsistência de chaves estrangeiras.
