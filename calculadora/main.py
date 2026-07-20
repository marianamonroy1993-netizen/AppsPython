# pyrefly: ignore [missing-import]
from fastapi import FastAPI

# pyrefly: ignore [missing-import]
from fastapi.responses import HTMLResponse

# pyrefly: ignore [missing-import]
from fastapi.requests import Request

# pyrefly: ignore [missing-import]
from fastapi.staticfiles import StaticFiles

import os

app = FastAPI()

# Montar la carpeta Static para archivos estáticos
if os.path.exists("Static"):
    app.mount("/static", StaticFiles(directory="Static"), name="Static")

# Nombre, correo y contraseña
matrices = [
    ["mariana", "elizabeth", "monroy", "camacho"],
    ["mariana@gmail.com", "elizabeth@gmail.com", "monroy@gmail.com", "camacho@gmail.com"],
    ["mariana123", "elizabeth123", "monroy123", "camacho123"]
]

@app.post("/api/login")
async def login(request: Request):

    data = await request.json()

    user = data.get("user")
    password = data.get("password")

    for i in range(len(matrices[0])):
        if user == matrices[0][i] and password == matrices[2][i]:
            return {
                "message": "Login exitoso",
                "correo": matrices[1][i]
            }

    return {
        "message": "Login fallido"
    }

@app.get("/", response_class=HTMLResponse)
def index():
    if os.path.exists("index.html"):
        with open("index.html", "r", encoding="utf-8") as f:
            return f.read()
    return "<h1>Bienvenido a la API</h1>" 