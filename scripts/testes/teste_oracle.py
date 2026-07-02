import os 
from dotenv import load_dotenv
import oracledb

encontrou = load_dotenv()
print(encontrou)

usuario_oracle = os.getenv("ORACLE_USER")
senha_oracle = os.getenv("ORACLE_PASSWORD")
dsn = os.getenv("ORACLE_DSN")
print(usuario_oracle, dsn)

#conexao = oracledb.connect(user=usuario_oracle, password=senha_oracle, dsn=dsn)

oracledb.init_oracle_client(lib_dir=r"C:\Oracle\instantclient_23_0")

try:
    conexao = oracledb.connect(user=usuario_oracle, password=senha_oracle, dsn=dsn)
    print("Conexão Oracle OK!")

    # Prova real: pega a versão exata do servidor (resolve a dúvida 10g vs 11g)
    with conexao.cursor() as cursor:
        cursor.execute("SELECT banner FROM v$version")
        for linha in cursor.fetchall():
            print(linha[0])

    conexao.close()

except oracledb.Error as erro:
    print("Falha na conexão Oracle:")
    print(erro)