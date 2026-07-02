# CLAUDE.md — Pipeline de Dados Winthor → SQL Server

## O Projeto

Eliminar a alimentação manual de planilhas Excel com dados do ERP Winthor (Oracle/Totvs).
O pipeline extrai os dados automaticamente todo dia de madrugada e os disponibiliza no SQL Server
prontos para consumo via Power Query — sem intervenção humana.

---

## Arquitetura Medalhão (Bronze → Gold)

```
Oracle (Winthor) → Bronze (CSV datado) → Gold (SQL Server) → Excel (Power Query)
```

**Por que Bronze antes do Gold?**
Se o SQL Server estiver indisponível durante a extração, o CSV já foi salvo.
O pipeline pode reprocessar sem precisar consultar o Oracle novamente.

**Por que não há camada Silver?**
As views Oracle cumprem o papel de limpeza e filtro — o dado já chega relativamente limpo
ao Bronze. Reavaliar quando houver múltiplas fontes de dados ou regras de transformação
complexas que não caibam dentro das views.

---

## Tabelas

A fase inicial tem 4 tabelas, mas o projeto pode crescer além disso.
Para adicionar uma nova tabela, basta acrescentar uma linha em `scripts/config.py` — nenhum
outro arquivo precisa ser alterado.

| View Oracle | Tabela SQL Server | Conteúdo |
|---|---|---|
| `VW_DW_CLIENTES` | `dw_clientes` | Cadastro de clientes |
| `VW_DW_PRODUTOS` | `dw_produtos` | Cadastro de produtos |
| `VW_DW_FATURAMENTO` | `dw_faturamento` | Notas fiscais / movimentação |
| `VW_DW_CATEGORIAS` | `dw_categorias` | Categorias de produtos |

**Nota sobre modelagem:** o projeto caminha para modelagem dimensional.
`fVendas` (tabela fato de vendas) está planejada — o "f" de fato é intencional e segue
o padrão Star Schema / Kimball.

---

## Stack e Decisões Técnicas

| Componente | Tecnologia | Motivo |
|---|---|---|
| Linguagem | Python 3.12+ | Padrão de mercado em Engenharia de Dados |
| Driver Oracle | `oracledb` **thick mode** ✅ | Servidor confirmado como Oracle 11g (11.2.0.4.0) — thin mode exige 12.1+ (erro `DPY-3010`). Resolvido com modo thick via Oracle Instant Client (`C:\Oracle\instantclient_23_0`), ativado por `oracledb.init_oracle_client(lib_dir=...)` antes de conectar. |
| Driver SQL Server | `pyodbc` + `sqlalchemy` | Combinação padrão Python → SQL Server |
| Manipulação de dados | `pandas` | Leitura de queries e carga no banco |
| Credenciais | `python-dotenv` | Variáveis de ambiente — senhas nunca no código |
| Agendamento | SQL Server Agent | Já disponível na infraestrutura |

---

## Lições Técnicas (evitar repetir)

- **Senhas com caracteres especiais (`@`, `:`, `/`) quebram connection strings manuais.** Nunca montar a string de conexão do SQLAlchemy via f-string (`f"mssql+pyodbc://{user}:{senha}@{host}/..."`). Usar `sqlalchemy.engine.URL.create(...)`, que escapa os caracteres corretamente.
- **Especificar a porta explicitamente** (`port=1433`) na conexão SQL Server evita que o driver ODBC tente Named Pipes em vez de TCP/IP.
- **Rodar scripts com o Python do venv**, não o global: `C:\DataPipeLine\.venv\Scripts\python.exe scripts\...`. O `python` do PATH pode não ter as libs (`oracledb`, `pyodbc`) instaladas.
- **Oracle exige thick mode:** chamar `oracledb.init_oracle_client(lib_dir=r"C:\Oracle\instantclient_23_0")` **antes** de qualquer `connect()`. Sem isso, erro `DPY-3010` (servidor é 11g < 12.1). Usar string crua `r"..."` no caminho para não interpretar as barras.
- **Instant Client 64-bit depende do Microsoft VC++ Redistributable (x64).** Sem ele, `init_oracle_client()` falha com `DLL load failed` / `DPY-4011`.
- **Acentos "quebrados" na saída do console Windows** (`Conex�o`) são cosméticos (cp1252 vs utf-8), não bug — a execução está correta.

---

## Estrutura de Arquivos

```
C:\DataPipeLine\
├── .env                          ← credenciais reais (nunca versionar)
├── .env.example                  ← modelo de credenciais
├── .gitignore
├── CLAUDE.md                     ← este arquivo
├── README.md
├── bronze\                       ← CSVs extraídos do Oracle (retenção: 7 dias)
├── logs\                         ← log de cada execução (retenção: 30 dias)
├── sql\
│   └── views\                    ← SQLs das views Oracle (versionados aqui)
└── scripts\
    ├── config.py                 ← configurações centrais — única fonte de verdade
    ├── oracle_to_bronze.py       ← PASSO 1: extrai Oracle → CSV
    ├── bronze_to_gold.py         ← PASSO 2: carrega CSV → SQL Server
    ├── run_pipeline.py           ← orquestrador (chamado pelo SQL Server Agent)
    └── testes\
        ├── teste_oracle.py       ← valida conexão Oracle
        └── teste_sqlserver.py    ← valida conexão SQL Server
```

---

## Estado Atual

**Concluído:**
- Arquitetura e design documentados
- Ambiente Python (`.venv`) configurado
- Estrutura de pastas criada
- `scripts/config.py` pronto
- `.env` criado com credenciais reais (Oracle e SQL Server)
- `scripts/testes/teste_sqlserver.py` criado e validado — conexão OK (`SELECT 1`)
- `scripts/testes/teste_oracle.py` criado e validado — conexão OK em **thick mode** (versão do servidor confirmada: Oracle 11g 11.2.0.4.0)
- **Decisão thin vs. thick resolvida:** thick mode via Instant Client em `C:\Oracle\instantclient_23_0`

**Próximos passos (em ordem):**
1. ~~Abrir SSMS e criar o banco na instância SQL Server~~ concluído — banco `DW_MPLUB_COMERCIAL` criado
2. Criar views Oracle em `sql/views/` e validar no banco
3. ~~Decidir modo thin vs. thick do `oracledb`~~ concluído — thick mode (Oracle 11g)
4. ~~Terminar `scripts/testes/teste_oracle.py`~~ concluído — conexão validada
5. ~~Criar e rodar `scripts/testes/teste_sqlserver.py`~~ concluído
6. Implementar `scripts/oracle_to_bronze.py`
7. Implementar `scripts/bronze_to_gold.py`
8. Implementar `scripts/run_pipeline.py` com logging
9. Configurar job no SQL Server Agent (06h diário)
10. Conectar Excel via Power Query

---

## Como Trabalhar Neste Projeto

- O usuário está em processo de aprendizado — orientar passo a passo, não implementar por ele
- Explicar o raciocínio por trás de cada decisão técnica
- Aguardar o usuário executar e reportar resultado antes de avançar
- Quando trouxer views Oracle para revisão, avaliar performance e sugerir melhorias
- Ao revisar código, verificar: tratamento de erros, logging, retentativas de conexão

---

## Tratamento de Erros Planejado

| Situação | Comportamento esperado |
|---|---|
| Oracle indisponível | Aborta; CSV anterior preservado; erro no log |
| View retorna 0 linhas | Alerta no log; SQL Server não é atualizado para esse domínio |
| SQL Server indisponível | Aborta após Bronze; CSV salvo para reprocessar |
| Timeout de conexão | 3 tentativas com intervalo de 30s antes de abortar |
