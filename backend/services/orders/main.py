import os, uuid, httpx
from fastapi import FastAPI, HTTPException, Depends
from backend.common import db_connect, optional_user
from backend.schemas import OrderIn

app=FastAPI(title="Order Service",version="1.0.0")
DB=os.getenv("DB_PATH","./data/orders.db")
PRODUCTS=os.getenv("PRODUCTS_URL","http://localhost:8002")
PAYMENTS=os.getenv("PAYMENTS_URL","http://localhost:8004")

@app.on_event("startup")
def startup():
    c=db_connect(DB); c.execute("""CREATE TABLE IF NOT EXISTS orders
      (id INTEGER PRIMARY KEY AUTOINCREMENT,product_id INTEGER,product_name TEXT,quantity INTEGER,
       total REAL,status TEXT,payment_id TEXT,created_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
    c.commit(); c.close()

@app.get("/health")
def health(): return {"service":"orders","status":"healthy"}

@app.get("/api/orders")
def list_orders():
    c=db_connect(DB); rows=c.execute("SELECT * FROM orders ORDER BY id DESC").fetchall(); c.close()
    return [dict(r) for r in rows]

@app.post("/api/orders")
async def create_order(data:OrderIn,user=Depends(optional_user)):
    async with httpx.AsyncClient(timeout=4) as client:
        try:
            pr=await client.get(f"{PRODUCTS}/api/products/{data.product_id}")
            pr.raise_for_status(); product=pr.json()
            if product["stock"] < data.quantity: raise HTTPException(400,"Insufficient stock")
            total=round(product["price"]*data.quantity,2)
            ref=str(uuid.uuid4())
            payment=await client.post(f"{PAYMENTS}/api/payments",json={"amount":total,"order_reference":ref})
            payment.raise_for_status(); payment_data=payment.json()
        except httpx.HTTPError as e:
            raise HTTPException(503,f"Dependency unavailable: {type(e).__name__}")
    c=db_connect(DB); cur=c.execute("""INSERT INTO orders(product_id,product_name,quantity,total,status,payment_id)
      VALUES(?,?,?,?,?,?)""",(data.product_id,product["name"],data.quantity,total,"confirmed",payment_data["payment_id"]))
    c.commit(); row=c.execute("SELECT * FROM orders WHERE id=?",(cur.lastrowid,)).fetchone(); c.close()
    return dict(row)

@app.get("/api/orders/{oid}")
def get_order(oid:int):
    c=db_connect(DB); row=c.execute("SELECT * FROM orders WHERE id=?",(oid,)).fetchone(); c.close()
    if not row: raise HTTPException(404,"Order not found")
    return dict(row)
