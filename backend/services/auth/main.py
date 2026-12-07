import os
from fastapi import FastAPI, HTTPException
from backend.common import db_connect, hash_password, verify_password, make_token
from backend.schemas import RegisterIn, LoginIn

app = FastAPI(title="Auth Service", version="1.0.0")
DB = os.getenv("DB_PATH", "./data/auth.db")

@app.on_event("startup")
def startup():
    c=db_connect(DB); c.execute("""CREATE TABLE IF NOT EXISTS users
      (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, email TEXT UNIQUE, password TEXT)""")
    c.commit()
    if not c.execute("SELECT 1 FROM users WHERE email=?",("demo@archicompare.dev",)).fetchone():
        c.execute("INSERT INTO users(name,email,password) VALUES(?,?,?)",
                  ("Demo User","demo@archicompare.dev",hash_password("DemoPass123!")))
        c.commit()
    c.close()

@app.get("/health")
def health(): return {"service":"auth","status":"healthy"}

@app.post("/api/auth/register")
def register(data: RegisterIn):
    c=db_connect(DB)
    try:
        cur=c.execute("INSERT INTO users(name,email,password) VALUES(?,?,?)",
                      (data.name,data.email.lower(),hash_password(data.password)))
        c.commit()
        return {"id":cur.lastrowid,"name":data.name,"email":data.email.lower()}
    except Exception:
        raise HTTPException(409,"Email already registered")
    finally: c.close()

@app.post("/api/auth/login")
def login(data: LoginIn):
    c=db_connect(DB); row=c.execute("SELECT * FROM users WHERE email=?",(data.email.lower(),)).fetchone(); c.close()
    if not row or not verify_password(data.password,row["password"]):
        raise HTTPException(401,"Incorrect email or password")
    return {"access_token":make_token(row["email"]),"token_type":"bearer","user":{"name":row["name"],"email":row["email"]}}
