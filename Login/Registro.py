# ==========================================
# FASTAPI NIVEL EXPLORADOR
# Versión 3: Persistencia en base de datos SQLite
# ==========================================

from fastapi import FastAPI, HTTPException
# Importar el middleware de CORS
from fastapi.middleware.cors import CORSMiddleware 
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# ==========================================
# CONFIGURACIÓN DE LA APLICACIÓN Y BASE DE DATOS
# ==========================================
app = FastAPI(
    title="API de Estudiantes - Versión 3",
    description="Ejemplo con persistencia en base de datos SQLite",
    version="3.0"
)

# --- Configuración de CORS AÑADIDA ---
origins = [
    "http://127.0.0.1:5500", # EL ORIGEN EXACTO DE TU FRONTEND
    "http://localhost:5500", # Origen local alternativo
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,       # Permite estos orígenes
    allow_credentials=True,      # Permite credenciales
    allow_methods=["*"],         # Permite todos los métodos (OPTIONS, POST, GET, etc)
    allow_headers=["*"],         # Permite todos los encabezados
)
# --- Fin de Configuración de CORS AÑADIDA ---


# Crear base de datos SQLite (archivo local)
DATABASE_URL = "sqlite:///./estudiantes.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


# ==========================================
# MODELO DE LA BASE DE DATOS
# ==========================================
class EstudianteDB(Base):
    __tablename__ = "estudiantes"
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, unique=True, index=True)
    edad = Column(Integer)
    carrera = Column(String)


class CursoDB(Base):
    __tablename__ = "cursos"
    id = Column(Integer, primary_key=True, index=True)
    titulo = Column(String, unique=True, index=True)
    creditos = Column(Integer)

class ProfesrorDB(Base):
    __tablename__ = "profesores"
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, unique=True, index=True)
    especialidad = Column(String)



# ==========================================
# MODELO Pydantic (entrada/salida)
# ==========================================
class Estudiante(BaseModel):
    nombre: str
    edad: int
    carrera: str

    class Config:
        orm_mode = True



# Modelo Pydantic para Cursos
class Curso(BaseModel):
    titulo: str
    creditos: int

    class Config:
        orm_mode = True

class Profesor(BaseModel):
    nombre: str
    especialidad: str

    class Config:
        orm_mode = True

# Crear las tablas en la base de datos (ahora incluye `estudiantes` y `cursos`)
Base.metadata.create_all(bind=engine)

# ==========================================
# ENDPOINTS
# ==========================================
@app.get("/")
def raiz():
    return {"mensaje": "✅ API de Estudiantes con base de datos SQLite funcionando correctamente"}


@app.post("/estudiantes")
def agregar_estudiante(est: Estudiante):
    db = SessionLocal()
    estudiante_existente = db.query(EstudianteDB).filter(EstudianteDB.nombre == est.nombre).first()
    if estudiante_existente:
        db.close()
        raise HTTPException(status_code=400, detail="El estudiante ya existe")

    nuevo = EstudianteDB(nombre=est.nombre, edad=est.edad, carrera=est.carrera)
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    db.close()
    return {"mensaje": f"Estudiante '{est.nombre}' agregado correctamente"}


@app.get("/estudiantes")
def listar_estudiantes():
    db = SessionLocal()
    lista = db.query(EstudianteDB).all()
    db.close()
    return lista


@app.get("/estudiantes/{nombre}")
def buscar_estudiante(nombre: str):
    db = SessionLocal()
    estudiante = db.query(EstudianteDB).filter(EstudianteDB.nombre == nombre).first()
    db.close()
    if not estudiante:
        raise HTTPException(status_code=404, detail="Estudiante no encontrado")
    return estudiante


@app.delete("/estudiantes/{nombre}")
def eliminar_estudiante(nombre: str):
    db = SessionLocal()
    estudiante = db.query(EstudianteDB).filter(EstudianteDB.nombre == nombre).first()
    if not estudiante:
        db.close()
        raise HTTPException(status_code=404, detail="Estudiante no encontrado")

    db.delete(estudiante)
    db.commit()
    db.close()
    return {"mensaje": f"Estudiante '{nombre}' eliminado correctamente"}


@app.post("/cursos")
def agregar_curso(c: Curso):
    db = SessionLocal()
    curso_existente = db.query(CursoDB).filter(CursoDB.titulo == c.titulo).first()
    if curso_existente:
        db.close()
        raise HTTPException(status_code=400, detail="El curso ya existe")

    nuevo = CursoDB(titulo=c.titulo, creditos=c.creditos)
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    db.close()
    return {"mensaje": f"Curso '{c.titulo}' agregado correctamente"}


@app.get("/cursos")
def listar_cursos():
    db = SessionLocal()
    lista = db.query(CursoDB).all()
    db.close()
    return lista


@app.get("/cursos/{titulo}")
def buscar_curso(titulo: str):
    db = SessionLocal()
    curso = db.query(CursoDB).filter(CursoDB.titulo == titulo).first()
    db.close()
    if not curso:
        raise HTTPException(status_code=404, detail="Curso no encontrado")
    return curso


@app.delete("/cursos/{titulo}")
def eliminar_curso(titulo: str):
    db = SessionLocal()
    curso = db.query(CursoDB).filter(CursoDB.titulo == titulo).first()
    if not curso:
        db.close()
        raise HTTPException(status_code=404, detail="Curso no encontrado")

    db.delete(curso)
    db.commit()
    db.close()
    return {"mensaje": f"Curso '{titulo}' eliminado correctamente"}

@app.post("/profesores")
def agregar_profesor(p: Profesor):
    db = SessionLocal()
    profesor_existente = db.query(ProfesrorDB).filter(ProfesrorDB.nombre == p.nombre).first()
    if profesor_existente:
        db.close()
        raise HTTPException(status_code=400, detail="El profesor ya existe")

    nuevo = ProfesrorDB(nombre=p.nombre, especialidad=p.especialidad)
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    db.close()
    return {"mensaje": f"Profesor '{p.nombre}' agregado correctamente"}

@app.get("/profesores")
def listar_profesores():
    db = SessionLocal()
    lista = db.query(ProfesrorDB).all()
    db.close()
    return lista

@app.get("/profesores/{nombre}")
def buscar_profesor(nombre: str):
    db = SessionLocal()
    profesor = db.query(ProfesrorDB).filter(ProfesrorDB.nombre == nombre).first()
    db.close()
    if not profesor:
        raise HTTPException(status_code=404, detail="Profesor no encontrado")
    return profesor

@app.delete("/profesores/{nombre}")
def eliminar_profesor(nombre: str):
    db = SessionLocal()
    profesor = db.query(ProfesrorDB).filter(ProfesrorDB.nombre == nombre).first()
    if not profesor:
        db.close()
        raise HTTPException(status_code=404, detail="Profesor no encontrado")

    db.delete(profesor)
    db.commit()
    db.close()
    return {"mensaje": f"Profesor '{nombre}' eliminado correctamente"}
