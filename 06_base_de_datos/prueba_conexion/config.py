# pyrefly: ignore [missing-import]
from sqlalchemy import create_engine
# pyrefly: ignore [missing-import]
from sqlalchemy.orm import declarative_base
# pyrefly: ignore [missing-import]
from sqlalchemy.orm import sessionmaker



user="root"
password=""
host="localhost"
port="3306"
database="base_restaurante"

#string de conexión
sqlalchem_database_url = f"mysql+pymysql://{user}:{password}@{host}:{port}/{database}"

#motor de base de datos
engine = create_engine(sqlalchem_database_url)


sesionlocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    try:
        db = sesionlocal()
        yield db
    finally:
        db.close()