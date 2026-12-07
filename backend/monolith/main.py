import os, uuid
from fastapi import FastAPI, HTTPException, Depends
from backend.common import db_connect, hash_password, verify_password, make_token, optional_user
from backend.schemas import RegisterIn, LoginIn, ProductIn, OrderIn
app=FastAPI(title="ArchiCompare Monolith API",version="1.0.0")
DB=os.getenv("DB_PATH","./data/monolith.db")

@app.on_event("startup")
def startup():
    c=db_connect(DB)
    c.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT,email TEXT UNIQUE,password TEXT)")
    c.execute("""CREATE TABLE IF NOT EXISTS products(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT,description TEXT,price REAL,stock INTEGER,created_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
    c.execute("""CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY AUTOINCREMENT,product_id INTEGER,product_name TEXT,quantity INTEGER,total REAL,status TEXT,payment_id TEXT,created_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
    c.commit()
    if not c.execute("SELECT 1 FROM users WHERE email=?",("demo@archicompare.dev",)).fetchone():
        c.execute("INSERT INTO users(name,email,password) VALUES(?,?,?)",
                  ("Demo User","demo@archicompare.dev",hash_password("DemoPass123!")))
    if c.execute("SELECT COUNT(*) FROM products").fetchone()[0] == 0:
        c.executemany("INSERT INTO products(name,description,price,stock) VALUES(?,?,?,?)", [
            ("Wireless Headphones","Bluetooth headphones with noise isolation",2499,25),
            ("Mechanical Keyboard","Compact mechanical keyboard for developers",3299,18),
            ("USB-C Hub","7-in-1 connectivity hub",1799,40)
        ])
    c.commit(); c.close()

@app.get("/health")
def health(): return {"service":"monolith","status":"healthy"}

@app.post("/api/auth/register")
def register(d:RegisterIn):
    c=db_connect(DB)
    try:
        cur=c.execute("INSERT INTO users(name,email,password) VALUES(?,?,?)",(d.name,d.email.lower(),hash_password(d.password)))
        c.commit(); return {"id":cur.lastrowid,"name":d.name,"email":d.email.lower()}
    except Exception: raise HTTPException(409,"Email already registered")
    finally: c.close()

@app.post("/api/auth/login")
def login(d:LoginIn):
    c=db_connect(DB); row=c.execute("SELECT * FROM users WHERE email=?",(d.email.lower(),)).fetchone(); c.close()
    if not row or not verify_password(d.password,row["password"]): raise HTTPException(401,"Incorrect email or password")
    return {"access_token":make_token(row["email"]),"token_type":"bearer","user":{"name":row["name"],"email":row["email"]}}

@app.get("/api/products")
def products():
    c=db_connect(DB); rows=c.execute("SELECT * FROM products ORDER BY id DESC").fetchall(); c.close(); return [dict(r) for r in rows]

@app.post("/api/products")
def add_product(d:ProductIn,user=Depends(optional_user)):
    c=db_connect(DB); cur=c.execute("INSERT INTO products(name,description,price,stock) VALUES(?,?,?,?)",(d.name,d.description,d.price,d.stock))
    c.commit(); row=c.execute("SELECT * FROM products WHERE id=?",(cur.lastrowid,)).fetchone(); c.close(); return dict(row)

@app.get("/api/products/{pid}")
def get_product(pid:int):
    c=db_connect(DB); row=c.execute("SELECT * FROM products WHERE id=?",(pid,)).fetchone(); c.close()
    if not row: raise HTTPException(404,"Product not found")
    return dict(row)

@app.put("/api/products/{pid}")
def update_product(pid:int,d:ProductIn):
    c=db_connect(DB); c.execute("UPDATE products SET name=?,description=?,price=?,stock=? WHERE id=?",(d.name,d.description,d.price,d.stock,pid))
    c.commit(); row=c.execute("SELECT * FROM products WHERE id=?",(pid,)).fetchone(); c.close()
    if not row: raise HTTPException(404,"Product not found")
    return dict(row)

@app.delete("/api/products/{pid}")
def delete_product(pid:int):
    c=db_connect(DB); cur=c.execute("DELETE FROM products WHERE id=?",(pid,)); c.commit(); c.close()
    if not cur.rowcount: raise HTTPException(404,"Product not found")
    return {"message":"Product deleted"}

@app.get("/api/orders")
def orders():
    c=db_connect(DB); rows=c.execute("SELECT * FROM orders ORDER BY id DESC").fetchall(); c.close(); return [dict(r) for r in rows]

@app.post("/api/orders")
def add_order(d:OrderIn,user=Depends(optional_user)):
    c=db_connect(DB); p=c.execute("SELECT * FROM products WHERE id=?",(d.product_id,)).fetchone()
    if not p: c.close(); raise HTTPException(404,"Product not found")
    if p["stock"]<d.quantity: c.close(); raise HTTPException(400,"Insufficient stock")
    total=round(p["price"]*d.quantity,2); payment=str(uuid.uuid4())
    cur=c.execute("INSERT INTO orders(product_id,product_name,quantity,total,status,payment_id) VALUES(?,?,?,?,?,?)",
      (d.product_id,p["name"],d.quantity,total,"confirmed",payment))
    c.commit(); row=c.execute("SELECT * FROM orders WHERE id=?",(cur.lastrowid,)).fetchone(); c.close(); return dict(row)
