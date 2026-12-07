import os, sqlite3, time
from pathlib import Path
from typing import Optional
from fastapi import HTTPException, Header
from jose import jwt, JWTError
from passlib.context import CryptContext

pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")
SECRET = os.getenv("JWT_SECRET", "local-development-secret")
ALGORITHM = "HS256"

def db_connect(db_path: Optional[str] = None):
    path = db_path or os.getenv("DB_PATH", "./data/app.db")
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_table(db_path, sql):
    conn = db_connect(db_path)
    conn.execute(sql)
    conn.commit()
    conn.close()

def hash_password(password): return pwd.hash(password)
def verify_password(password, hashed): return pwd.verify(password, hashed)
def make_token(subject):
    return jwt.encode({"sub": subject, "iat": int(time.time())}, SECRET, algorithm=ALGORITHM)

def optional_user(authorization: Optional[str] = Header(default=None)):
    if not authorization: return None
    try:
        scheme, token = authorization.split(" ", 1)
        if scheme.lower() != "bearer": raise ValueError()
        return jwt.decode(token, SECRET, algorithms=[ALGORITHM]).get("sub")
    except (ValueError, JWTError):
        raise HTTPException(status_code=401, detail="Invalid bearer token")
