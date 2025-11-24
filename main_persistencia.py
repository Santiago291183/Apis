# ==========================================
# FASTAPI NIVEL EXPLORADOR
# Versión 2: Persistencia con archivo JSON
# ==========================================

from fastapi import FastAPI
from pydantic import BaseModel
from typing import List
import json
import os

app = FastAPI(
    title="API de Estudiantes - Versión 2",
    description="Ejemplo con persistencia en archivo JSON",
    version="2.0"
)

# ==========================================
# MODELO DE DATOS
# ==========================================
class Estudiante(BaseModel):
    nombre: str
    edad: int
    carrera: str


# Archivo donde se guardan los datos
ARCHIVO = "estudiantes.json"


# ==========================================
# FUNCIONES AUXILIARES
# ==========================================
def cargar_estudiantes():
    """Lee los estudiantes desde el archivo JSON (si existe)."""
    if os.path.exists(ARCHIVO):
        with open(ARCHIVO, "r", encoding="utf-8") as f:
            return json.load(f)
    return []  # lista vacía si el archivo no existe


def guardar_estudiantes(lista):
    """Guarda la lista de estudiantes en el archivo JSON."""
    with open(ARCHIVO, "w", encoding="utf-8") as f:
        json.dump(lista, f, ensure_ascii=False, indent=4)


# ==========================================
# CARGAR LA BASE DE DATOS AL INICIAR
# ==========================================
estudiantes = cargar_estudiantes()


# ==========================================
# ENDPOINTS
# ==========================================
@app.get("/")
def raiz():
    return {
        "mensaje": "✅ API de Estudiantes con persistencia activa",
        "total_estudiantes": len(estudiantes)
    }


from typing import List

@app.post("/estudiantes")
def agregar_estudiantes(nuevos: List[Estudiante]):
    for est in nuevos:
        estudiantes.append(est.dict())
    guardar_estudiantes(estudiantes)
    return {"mensaje": f"Se agregaron {len(nuevos)} estudiantes correctamente"}



@app.get("/estudiantes")
def listar_estudiantes():
    return estudiantes


@app.get("/estudiantes/{nombre}")
def buscar_estudiante(nombre: str):
    for est in estudiantes:
        if est["nombre"].lower() == nombre.lower():
            return est
    return {"error": "No encontrado"}


@app.delete("/estudiantes/{nombre}")
def eliminar_estudiante(nombre: str):
    global estudiantes
    nueva_lista = [e for e in estudiantes if e["nombre"].lower() != nombre.lower()]
    if len(nueva_lista) == len(estudiantes):
        return {"error": "No se encontró el estudiante"}
    estudiantes = nueva_lista
    guardar_estudiantes(estudiantes)
    return {"mensaje": f"Estudiante '{nombre}' eliminado correctamente"}
