import os, httpx
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import Response
app=FastAPI(title="ArchiCompare API Gateway",version="1.0.0")
SERVICES={"auth":os.getenv("AUTH_URL","http://localhost:8001"),
          "products":os.getenv("PRODUCTS_URL","http://localhost:8002"),
          "orders":os.getenv("ORDERS_URL","http://localhost:8003"),
          "payments":os.getenv("PAYMENTS_URL","http://localhost:8004")}
failed=set()

@app.get("/health")
def health(): return {"service":"gateway","status":"healthy"}
@app.get("/gateway/health")
async def all_health():
    result={}
    async with httpx.AsyncClient(timeout=2) as client:
        for name,url in SERVICES.items():
            if name in failed: result[name]={"status":"simulated_unavailable"}; continue
            try:
                r=await client.get(url+"/health"); result[name]={"status":"healthy" if r.is_success else "unhealthy"}
            except httpx.HTTPError: result[name]={"status":"unreachable"}
    return {"gateway":"healthy","services":result}

@app.post("/gateway/failure/{service}/{state}")
def set_failure(service:str,state:str):
    if service not in SERVICES: raise HTTPException(404,"Unknown service")
    if state not in ("on","off"): raise HTTPException(400,"State must be on or off")
    (failed.add if state=="on" else failed.discard)(service)
    return {"service":service,"simulated_unavailable":service in failed}

@app.api_route("/{path:path}",methods=["GET","POST","PUT","PATCH","DELETE"])
async def proxy(path:str,request:Request):
    parts=path.split("/",1); prefix=parts[0]
    service={"api":None}.get(prefix)
    # API route family maps to its owning service.
    if path.startswith("api/auth/"): name="auth"
    elif path.startswith("api/products"): name="products"
    elif path.startswith("api/orders"): name="orders"
    elif path.startswith("api/payments"): name="payments"
    else: raise HTTPException(404,"Route not found")
    if name in failed: raise HTTPException(503,f"{name} service is unavailable (failure simulation)")
    url=SERVICES[name]+"/"+path
    body=await request.body()
    async with httpx.AsyncClient(timeout=6) as client:
        try:
            upstream=await client.request(request.method,url,params=request.query_params,
                content=body,headers={k:v for k,v in request.headers.items() if k.lower() in ("authorization","content-type")})
        except httpx.HTTPError:
            raise HTTPException(503,f"{name} service is unreachable")
    headers={k:v for k,v in upstream.headers.items() if k.lower() not in ("content-encoding","transfer-encoding","connection")}
    return Response(content=upstream.content,status_code=upstream.status_code,headers=headers,media_type=upstream.headers.get("content-type"))
