from app import models  # noqa: F401  (carrega as tabelas)
from app.database import Base, engine

Base.metadata.create_all(engine)
print("Tabelas criadas com sucesso!")