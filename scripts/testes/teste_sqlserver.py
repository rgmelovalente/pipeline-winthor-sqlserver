import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text, URL

load_dotenv()
encontrou = load_dotenv()
print("encontrou o .env?", encontrou)

usuario = os.getenv("SQLSERVER_USER")
senha = os.getenv("SQLSERVER_PASSWORD")
host = os.getenv("SQLSERVER_HOST")
database = os.getenv("SQLSERVER_DATABASE")

print(usuario, host, database)

connection_string = URL.create(
    "mssql+pyodbc",
    username=usuario,
    password=senha,
    host=host,
    port=1433,
    database=database,
    query={"driver": "ODBC Driver 17 for SQL Server"},
)
engine = create_engine (connection_string)

with engine.connect() as conexao:
    resultado = conexao.execute(text("SELECT 1"))
    print(resultado.fetchone())