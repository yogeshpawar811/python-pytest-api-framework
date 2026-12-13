import os
import time
import uuid
import secrets
import jwt
import psycopg
import requests
from fastapi import FastAPI, HTTPException, Header, Depends, Response
from pydantic import BaseModel, ConfigDict, Field
from psycopg.rows import dict_row

app=FastAPI(title="Synthetic banking API")
DSN=os.getenv("DATABASE_URL","postgresql://demo:demo@localhost:5432/demo")
SECRET=os.environ["JWT_SECRET"]
EXTERNAL=os.getenv("EXTERNAL_URL","http://localhost:8001")
def db():
    return psycopg.connect(DSN,row_factory=dict_row)
def init():
    with db() as c:
        c.execute("CREATE TABLE IF NOT EXISTS accounts (id text primary key, balance integer not null check(balance>=0))")
        c.execute("CREATE TABLE IF NOT EXISTS payments (id text primary key, account text references accounts(id), idem text, amount integer, beneficiary text, unique(account,idem))")
        c.execute("CREATE TABLE IF NOT EXISTS events (payment text primary key references payments(id))")
@app.get("/health")
def health():
    init()
    return {"status":"ok"}
class Login(BaseModel):
    model_config=ConfigDict(extra="forbid")
    username:str
    password:str
@app.post("/auth/token")
def login(body:Login):
    if not secrets.compare_digest(body.password,os.environ["ADMIN_PASSWORD" if body.username=="admin" else "DEMO_PASSWORD"]) or body.username not in ("customer","admin"):
        raise HTTPException(401,"Invalid credentials")
    return {"access_token":jwt.encode({"sub":body.username,"exp":int(time.time())+600,"iss":"demo","aud":"bank"},SECRET,algorithm="HS256"),"token_type":"bearer"}
def identity(authorization:str=Header(default="")):
    try:
        if not authorization.startswith("Bearer "): raise ValueError()
        return jwt.decode(authorization[7:],SECRET,algorithms=["HS256"],audience="bank",issuer="demo",options={"require":["exp","sub"]})["sub"]
    except (jwt.PyJWTError,ValueError): raise HTTPException(401,"Invalid token")
def admin(user=Depends(identity)):
    if user!="admin": raise HTTPException(403,"Forbidden")
def own(account,user):
    if user!="admin" and not (user=="customer" and account.startswith("customer-")): raise HTTPException(403,"Forbidden")
class Account(BaseModel):
    model_config=ConfigDict(extra="forbid")
    id:str=Field(pattern=r"^(customer|other)-[a-f0-9]{32}$")
    balance:int=Field(ge=0,le=1000000,strict=True)
@app.post("/accounts",status_code=201,dependencies=[Depends(admin)])
def create_account(body:Account):
    with db() as c:
        c.execute("INSERT INTO accounts VALUES (%s,%s)",(body.id,body.balance))
    return body.model_dump()
@app.get("/accounts/{account}")
def balance(account:str,user=Depends(identity)):
    own(account,user)
    with db() as c:
        row=c.execute("SELECT * FROM accounts WHERE id=%s",(account,)).fetchone()
    if not row: raise HTTPException(404,"Not found")
    return row
@app.get("/customers/me")
def customer(user=Depends(identity)):
    return {"id":user}
@app.get("/beneficiaries/{name}")
def beneficiary(name:str,user=Depends(identity)):
    if name not in ("john","jane"): raise HTTPException(404,"Not found")
    return {"id":name,"active":True}
class Payment(BaseModel):
    model_config=ConfigDict(extra="forbid")
    account:str
    amount:int=Field(gt=0,le=500000,strict=True)
    beneficiary:str
@app.post("/payments",status_code=201)
def pay(body:Payment,response:Response,idempotency_key:str=Header(min_length=1,max_length=100),user=Depends(identity)):
    own(body.account,user)
    if body.beneficiary not in ("john","jane"): raise HTTPException(422,"Invalid beneficiary")
    with db() as c:
        a=c.execute("SELECT * FROM accounts WHERE id=%s FOR UPDATE",(body.account,)).fetchone()
        if not a: raise HTTPException(404,"Not found")
        old=c.execute("SELECT * FROM payments WHERE account=%s AND idem=%s",(body.account,idempotency_key)).fetchone()
        if old:
            if (old["amount"],old["beneficiary"])!=(body.amount,body.beneficiary): raise HTTPException(409,"Conflict")
            response.status_code=200
            return old
        if a["balance"]<body.amount: raise HTTPException(422,"Insufficient funds")
        try:
            r=requests.get(EXTERNAL+"/validate/"+body.beneficiary,timeout=2)
            r.raise_for_status()
        except requests.RequestException: raise HTTPException(503,"External unavailable")
        key=str(uuid.uuid4())
        c.execute("UPDATE accounts SET balance=balance-%s WHERE id=%s",(body.amount,body.account))
        row=c.execute("INSERT INTO payments VALUES (%s,%s,%s,%s,%s) RETURNING *",(key,body.account,idempotency_key,body.amount,body.beneficiary)).fetchone()
        c.execute("INSERT INTO events VALUES (%s)",(key,))
        return row
@app.get("/payments/{key}")
def payment(key:str,user=Depends(identity)):
    with db() as c:
        row=c.execute("SELECT * FROM payments WHERE id=%s",(key,)).fetchone()
    if not row: raise HTTPException(404,"Not found")
    own(row["account"],user)
    return row
