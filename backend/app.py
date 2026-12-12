import os
import hmac
from datetime import datetime, timedelta, timezone
from typing import Optional

import jwt
from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

APP_NAME = "LogixPay-API"
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "")
JWT_SECRET = os.getenv("JWT_SECRET", "")
JWT_ALGORITHM = "HS256"
TOKEN_MINUTES = int(os.getenv("TOKEN_MINUTES", "20"))

app = FastAPI(title=APP_NAME, version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción reemplazar por el dominio exacto del portal.
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
)

class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=80)
    password: str = Field(min_length=1, max_length=256)

def require_runtime_secrets():
    if not ADMIN_USERNAME or not ADMIN_PASSWORD or len(JWT_SECRET) < 32:
        raise HTTPException(status_code=503, detail="Servicio no configurado correctamente")

def create_token(subject: str) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": subject,
        "iat": now,
        "exp": now + timedelta(minutes=TOKEN_MINUTES),
        "iss": APP_NAME,
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

def current_user(authorization: Optional[str] = Header(default=None)) -> str:
    require_runtime_secrets()
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Autenticación requerida")
    token = authorization.split(" ", 1)[1].strip()
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM], issuer=APP_NAME)
        return str(payload["sub"])
    except (jwt.InvalidTokenError, KeyError):
        raise HTTPException(status_code=401, detail="Token inválido o expirado")

@app.get("/health")
def health():
    return {"status": "healthy", "service": APP_NAME}

@app.post("/api/v1/auth/login")
def login(body: LoginRequest):
    require_runtime_secrets()
    valid_user = hmac.compare_digest(body.username, ADMIN_USERNAME)
    valid_password = hmac.compare_digest(body.password, ADMIN_PASSWORD)
    if not (valid_user and valid_password):
        raise HTTPException(status_code=401, detail="Credenciales incorrectas")
    return {
        "access_token": create_token(body.username),
        "token_type": "Bearer",
        "expires_in": TOKEN_MINUTES * 60,
    }

@app.get("/api/v1/liquidaciones")
def liquidaciones(user: str = Depends(current_user)):
    # Datos ficticios para demostrar autenticación y autorización.
    return {
        "consultado_por": user,
        "liquidaciones": [
            {"id": "LQ-1001", "transportista": "Transportes Austral (demo)", "estado": "AUTORIZADA", "monto_clp": 1250000},
            {"id": "LQ-1002", "transportista": "Carga del Sur (demo)", "estado": "EN_REVISION", "monto_clp": 875000},
        ],
        "advertencia": "Datos demostrativos; no corresponden a información financiera real."
    }
