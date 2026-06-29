from pathlib import Path
from datetime import date

# Diretórios do projeto
BASE_DIR   = Path("C:/DataPipeLine")
BRONZE_DIR = BASE_DIR / "bronze"
LOGS_DIR   = BASE_DIR / "logs"

# Data de hoje — usada para nomear os arquivos CSV
HOJE = date.today().strftime("%Y-%m-%d")

# Tabelas a processar
# Formato: ("NOME_DA_VIEW_NO_ORACLE", "nome_da_tabela_no_sqlserver")
# Para adicionar nova tabela: acrescente uma linha aqui
TABELAS = [
    ("VW_DW_CLIENTES",    "dw_clientes"),
    ("VW_DW_PRODUTOS",    "dw_produtos"),
    ("VW_DW_FATURAMENTO", "dw_faturamento"),
    ("VW_DW_CATEGORIAS",  "dw_categorias"),
]

# Retenção de arquivos antigos
RETENCAO_BRONZE_DIAS = 7
RETENCAO_LOGS_DIAS   = 30

# Conexão Oracle: tentativas antes de desistir
ORACLE_TENTATIVAS     = 3
ORACLE_PAUSA_SEGUNDOS = 30
