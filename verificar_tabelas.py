from sqlalchemy import text

from app.database import DATABASE_URL, engine

# mostra a URL sem a senha
print("Banco no .env:", DATABASE_URL.split("@")[-1])

with engine.connect() as conexao:
    banco = conexao.execute(text("SELECT current_database()")).scalar()
    tabelas = conexao.execute(
        text("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'")
    ).scalars().all()

print("Conectado ao banco:", banco)
print("Tabelas encontradas:", tabelas)