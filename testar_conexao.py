import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()
engine = create_engine(os.getenv("DATABASE_URL"))

with engine.connect() as conexao:
    resultado = conexao.execute(text("SELECT current_database()"))
    print("Conectado ao banco:", resultado.scalar())