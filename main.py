from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext

from database import SessionLocal, engine
from models import Base, Cliente, Lote, Reserva, Venta, Operario
from schemas import *

# =====================================================
# CONFIG
# =====================================================

SECRET_KEY = "SUPER_SECRET_KEY_ERP"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

app = FastAPI()

Base.metadata.create_all(bind=engine)

# =====================================================
# DB DEPENDENCY
# =====================================================

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# =====================================================
# PASSWORD UTILS
# =====================================================

def verify_password(plain, hashed):
    return pwd_context.verify(plain, hashed)

def get_password_hash(password):
    return pwd_context.hash(password)

# =====================================================
# TOKEN UTILS
# =====================================================

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=401,
        detail="No autorizado",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        role: str = payload.get("role")

        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = db.query(Operario).filter(Operario.username == username).first()
    if user is None:
        raise credentials_exception

    return user

def require_admin(user: Operario = Depends(get_current_user)):
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Solo admin puede acceder")
    return user

# =====================================================
# LOGIN
# =====================================================

@app.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):

    user = db.query(Operario).filter(Operario.username == form_data.username).first()

    if not user or not verify_password(form_data.password, user.password):
        raise HTTPException(status_code=400, detail="Credenciales incorrectas")

    access_token = create_access_token(
        data={"sub": user.username, "role": user.role}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": user.role
    }

# =====================================================
# CREAR OPERARIO (solo admin)
# =====================================================

@app.post("/operarios")
def crear_operario(data: OperarioCreate, 
                    db: Session = Depends(get_db),
                    admin: Operario = Depends(require_admin)):

    hashed_password = get_password_hash(data.password)

    nuevo = Operario(
        username=data.username,
        password=hashed_password,
        role=data.role
    )

    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)

    return {"mensaje": "Operario creado"}

# =====================================================
# CLIENTES (solo admin)
# =====================================================

@app.post("/clientes")
def crear_cliente(cliente: ClienteCreate,
                  db: Session = Depends(get_db),
                  admin: Operario = Depends(require_admin)):

    nuevo = Cliente(**cliente.dict())
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return nuevo

@app.get("/clientes")
def listar_clientes(db: Session = Depends(get_db),
                    user: Operario = Depends(get_current_user)):
    return db.query(Cliente).all()

# =====================================================
# LOTES
# =====================================================

@app.post("/lotes")
def crear_lote(lote: LoteCreate,
               db: Session = Depends(get_db),
               user: Operario = Depends(get_current_user)):

    nuevo = Lote(**lote.dict())
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return nuevo

@app.get("/lotes")
def listar_lotes(db: Session = Depends(get_db),
                 user: Operario = Depends(get_current_user)):
    return db.query(Lote).all()

# =====================================================
# DASHBOARD (requiere login)
# =====================================================

@app.get("/dashboard")
def dashboard_general(db: Session = Depends(get_db),
                      user: Operario = Depends(get_current_user)):

    clientes = db.query(Cliente).all()
    lotes = db.query(Lote).all()
    reservas = db.query(Reserva).all()
    ventas = db.query(Venta).all()

    stock_fisico_total = sum(l.kilos for l in lotes)

    reservas_pendientes_total = 0
    reservas_kilos_total = 0

    for r in reservas:
        reservas_kilos_total += r.kilos_estimados
        pendiente = r.kilos_estimados - r.kilos_entregados
        if pendiente > 0:
            reservas_pendientes_total += pendiente

    stock_disponible_real = stock_fisico_total - reservas_pendientes_total

    total_ventas = len(ventas)
    kilos_vendidos = sum(v.kilos for v in ventas)

    return {
        "usuario_logueado": user.username,
        "rol": user.role,
        "clientes_total": len(clientes),
        "stock_disponible_real": stock_disponible_real,
        "reservas_pendientes_total": reservas_pendientes_total,
        "ventas_total": total_ventas,
        "kilos_vendidos_total": kilos_vendidos
    }

import os

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))