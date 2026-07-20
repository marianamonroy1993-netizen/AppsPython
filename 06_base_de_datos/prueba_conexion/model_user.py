
# pyrefly: ignore [missing-import]
from sqlalchemy import Column, Integer, String
from prueba_conexion.config import Base


class usuario(Base):
    # 'tablename__' define el nombre exacto de la tabla en MySQL.
    __tablename__ = "users"
    # a continuacion, definimos las columnas de la tabla.
    # column(tipo, configuraciones adicionales...)

    # 'id': es la llave primaria (primary_key=True), unica por registro.
    # index= True crea un indice en la bd para buscar usuarios por id
    id = Column(Integer, primary_key=True, index=True)

    # 'nombre' una cadena de texto (string).
    name_user = Column(String(100), nullable=False)

    # 'email' cadena de texto, debe ser unico (unique=True).
    email_user = Column(String(100), unique=True, index=True, nullable=False)

    # 'telefono' cadena de texto opcional.
    password_user = Column(string(100), nullable=False) 

    