import os
from fastapi import FastAPI, HTTPException, Depends
from backend.common import db_connect, optional_user
from backend.schemas import ProductIn

app=FastAPI(title="Product Service",version="1.0.0")
DB=os.getenv("DB_PATH","./data/products.db")

@app.on_event("startup")
def startup():
    c=db_connect(DB); c.execute("""CREATE TABLE IF NOT EXISTS products
    (id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT,description TEXT,price REAL,stock INTEGER,created_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
    c.commit()
    if c.execute("SELECT COUNT(*) FROM products").fetchone()[0] == 0:
        c.executemany("INSERT INTO products(name,description,price,stock) VALUES(?,?,?,?)", [
            ("Wireless Headphones","Bluetooth headphones with noise isolation",2499,25),
            ("Mechanical Keyboard","Compact mechanical keyboard for developers",3299,18),
            ("USB-C Hub","7-in-1 connectivity hub",1799,40)
        ])
        c.commit()
    c.close()

@app.get("/health")
def health(): return {"service":"products","status":"healthy"}

@app.get("/api/products")
def list_products():
    c=db_connect(DB); rows=c.execute("SELECT * FROM products ORDER BY id DESC").fetchall(); c.close()
    return [dict(r) for r in rows]

@app.post("/api/products")
def create_product(data:ProductIn, user=Depends(optional_user)):
    c=db_connect(DB); cur=c.execute("INSERT INTO products(name,description,price,stock) VALUES(?,?,?,?)",
      (data.name,data.description,data.price,data.stock)); c.commit()
    row=c.execute("SELECT * FROM products WHERE id=?",(cur.lastrowid,)).fetchone(); c.close()
    return dict(row)

@app.get("/api/products/{pid}")
def get_product(pid:int):
    c=db_connect(DB); row=c.execute("SELECT * FROM products WHERE id=?",(pid,)).fetchone(); c.close()
    if not row: raise HTTPException(404,"Product not found")
    return dict(row)

@app.put("/api/products/{pid}")
def update_product(pid:int,data:ProductIn):
    c=db_connect(DB); cur=c.execute("UPDATE products SET name=?,description=?,price=?,stock=? WHERE id=?",
      (data.name,data.description,data.price,data.stock,pid)); c.commit()
    row=c.execute("SELECT * FROM products WHERE id=?",(pid,)).fetchone(); c.close()
    if not row: raise HTTPException(404,"Product not found")
    return dict(row)

@app.delete("/api/products/{pid}")
def delete_product(pid:int):
    c=db_connect(DB); cur=c.execute("DELETE FROM products WHERE id=?",(pid,)); c.commit(); c.close()
    if not cur.rowcount: raise HTTPException(404,"Product not found")
    return {"message":"Product deleted"}
