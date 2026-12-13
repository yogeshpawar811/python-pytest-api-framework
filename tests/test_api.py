import os
import time
import uuid
import json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import jwt
import pytest
import requests
import psycopg
from jsonschema import validate,FormatChecker
from openpyxl import Workbook,load_workbook
from framework.client import Client

SCHEMA=json.loads((Path(__file__).parents[1]/"contracts/payment.json").read_text())
def pay(c,a,amount=500,name="john",key="key",**extra):
    return c.call("POST","/payments",headers={"Idempotency-Key":key},json={"account":a,"amount":amount,"beneficiary":name,**extra})
def balance(c,a):
    return c.call("GET","/accounts/"+a).json()["balance"]
@pytest.mark.parametrize("amount",[1,2,10,50,100,250,499,500,999,1000,2500,4999,5000])
def test_valid(clients,account,amount):
    _,c=clients
    r=pay(c,account,amount)
    assert r.status_code==201
    validate(r.json(),SCHEMA,format_checker=FormatChecker())
    assert balance(c,account)==5000-amount
    assert c.call("GET","/payments/"+r.json()["id"]).json()==r.json()
@pytest.mark.parametrize("amount",[0,-1,-500,500001,5001,10000,1.5,"500",None,True,[],{}])
def test_invalid(clients,account,amount):
    _,c=clients
    assert pay(c,account,amount).status_code==422
    assert balance(c,account)==5000
@pytest.mark.parametrize("name",["unknown","","JOHN","' OR 1=1 --","<script>","john/../jane"])
def test_beneficiary(clients,account,name):
    _,c=clients
    assert pay(c,account,name=name).status_code==422
    assert balance(c,account)==5000
@pytest.mark.parametrize("amount",[1,100,500,1000,2500,5000])
def test_replay(clients,account,amount):
    _,c=clients
    first=pay(c,account,amount)
    second=pay(c,account,amount)
    assert first.status_code==201 and second.status_code==200
    assert first.json()==second.json()
    assert balance(c,account)==5000-amount
@pytest.mark.parametrize("amount",[1,2,100,500,1000,4000])
def test_conflict(clients,account,amount):
    _,c=clients
    assert pay(c,account,amount).status_code==201
    assert pay(c,account,amount+1).status_code==409
    assert balance(c,account)==5000-amount
@pytest.mark.parametrize("amount",[1,10,100,500,1000,2500,5000])
def test_database(clients,account,amount):
    _,c=clients
    r=pay(c,account,amount)
    assert r.status_code==201
    with psycopg.connect(os.environ["DATABASE_URL"]) as db:
        assert db.execute("SELECT balance FROM accounts WHERE id=%s",(account,)).fetchone()[0]==5000-amount
        assert db.execute("SELECT amount FROM payments WHERE id=%s",(r.json()["id"],)).fetchone()[0]==amount
        assert db.execute("SELECT count(*) FROM events WHERE payment=%s",(r.json()["id"],)).fetchone()[0]==1
@pytest.mark.parametrize("amount",[1,100,500,1000,5000])
def test_outage(clients,account,amount):
    _,c=clients
    assert pay(c,account,amount,"jane").status_code==503
    assert balance(c,account)==5000
    with psycopg.connect(os.environ["DATABASE_URL"]) as db:
        assert db.execute("SELECT count(*) FROM payments WHERE account=%s",(account,)).fetchone()[0]==0
@pytest.mark.parametrize("header",["","Basic x","Bearer x","Bearer a.b.c","bearer invalid"])
def test_bad_auth(clients,account,header):
    _,c=clients
    assert c.call("GET","/accounts/"+account,headers={"Authorization":header}).status_code==401
@pytest.mark.parametrize("claim,value",[("exp",0),("aud","wrong"),("iss","wrong"),("sub",None)])
def test_bad_claim(clients,account,claim,value):
    _,c=clients
    claims={"sub":"customer","exp":int(time.time())+60,"iss":"demo","aud":"bank"}
    claims[claim]=value
    token=jwt.encode(claims,os.environ["JWT_SECRET"],algorithm="HS256")
    assert c.call("GET","/accounts/"+account,headers={"Authorization":"Bearer "+token}).status_code==401
@pytest.mark.parametrize("password",["wrong","","admin","1234","' OR 1=1 --"])
def test_login_failure(clients,password):
    _,c=clients
    assert c.call("POST","/auth/token",json={"username":"customer","password":password}).status_code==401
@pytest.mark.parametrize("method",["GET","POST"])
def test_other_account(clients,method):
    a,c=clients
    key="other-"+uuid.uuid4().hex
    assert a.call("POST","/accounts",json={"id":key,"balance":5000}).status_code==201
    r=c.call("GET","/accounts/"+key) if method=="GET" else pay(c,key)
    assert r.status_code==403
    assert balance(a,key)==5000
@pytest.mark.parametrize("field",["role","status","balance","owner","approved"])
def test_mass_assignment(clients,account,field):
    _,c=clients
    assert pay(c,account,**{field:"admin"}).status_code==422
    assert balance(c,account)==5000
@pytest.mark.parametrize("amount",[3000,4000,5000])
def test_concurrent_overspend(clients,account,amount):
    def worker(i):
        c=Client("customer")
        try:return pay(c,account,amount,key=str(i)).status_code
        finally:c.session.close()
    with ThreadPoolExecutor(max_workers=2) as pool: codes=list(pool.map(worker,range(2)))
    assert sorted(codes)==[201,422]
    assert balance(clients[1],account)==5000-amount
@pytest.mark.parametrize("amount",[1,500,5000])
def test_concurrent_replay(clients,account,amount):
    def worker(i):
        c=Client("customer")
        try:return pay(c,account,amount).status_code
        finally:c.session.close()
    with ThreadPoolExecutor(max_workers=2) as pool: codes=list(pool.map(worker,range(2)))
    assert sorted(codes)==[200,201]
    assert balance(clients[1],account)==5000-amount
@pytest.mark.parametrize("user",["admin","customer"])
def test_profile(clients,user):
    c=clients[0 if user=="admin" else 1]
    assert c.call("GET","/customers/me").json()=={"id":user}
@pytest.mark.parametrize("name,code",[("john",200),("jane",200),("unknown",404)])
def test_beneficiary_read(clients,name,code):
    assert clients[1].call("GET","/beneficiaries/"+name).status_code==code
@pytest.mark.parametrize("key",["customer-missing","customer-' OR 1=1 --","customer-00000000000000000000000000000000"])
def test_missing(clients,key):
    assert clients[1].call("GET","/accounts/"+key).status_code==404
@pytest.mark.parametrize("amount,code",[(1,201),(50,201),(500,201),(5000,201),(0,422),(-1,422),(5001,422),(999999,422)])
def test_excel(clients,account,tmp_path,amount,code):
    path=tmp_path/"cases.xlsx"
    w=Workbook();w.active.append(["amount","expected"]);w.active.append([amount,code]);w.save(path)
    row=list(load_workbook(path,read_only=True).active.values)[1]
    assert pay(clients[1],account,row[0]).status_code==row[1]
def test_admin_only(clients):
    assert clients[1].call("POST","/accounts",json={"id":"customer-"+uuid.uuid4().hex,"balance":1}).status_code==403
def test_openapi(clients):
    spec=clients[1].call("GET","/openapi.json").json()
    assert {"get","post"} <= set(spec["paths"]["/accounts/{account}"]) | set(spec["paths"]["/accounts"])
def test_missing_idempotency(clients,account):
    assert clients[1].call("POST","/payments",json={"account":account,"amount":1,"beneficiary":"john"}).status_code==422
def test_tampered_token(clients,account):
    c=clients[1]
    token=jwt.encode({"sub":"admin","exp":int(time.time())+60,"iss":"demo","aud":"bank"},"wrong-key"*4,algorithm="HS256")
    assert c.call("GET","/accounts/"+account,headers={"Authorization":"Bearer "+token}).status_code==401

@pytest.mark.parametrize("field",["id","balance","owner","role"])
def test_account_extra(clients,field):
    body={"id":"customer-"+uuid.uuid4().hex,"balance":5000}
    if field in body:
        body[field]=None
    else: body[field]="admin"
    assert clients[0].call("POST","/accounts",json=body).status_code==422

@pytest.mark.parametrize("amount",[-1,1000001,1.5,"100",True])
def test_account_invalid_balance(clients,amount):
    assert clients[0].call("POST","/accounts",json={"id":"customer-"+uuid.uuid4().hex,"balance":amount}).status_code==422

@pytest.mark.parametrize("key",["", "x"*101])
def test_invalid_key(clients,account,key):
    assert pay(clients[1],account,key=key).status_code==422

@pytest.mark.parametrize("name",["admin","customer"])
def test_wrong_role_password(clients,name):
    password=os.environ["DEMO_PASSWORD" if name=="admin" else "ADMIN_PASSWORD"]
    assert clients[1].call("POST","/auth/token",json={"username":name,"password":password}).status_code==401

@pytest.mark.parametrize("key",["missing","' OR 1=1 --","00000000-0000-0000-0000-000000000000"])
def test_missing_payment(clients,key):
    assert clients[1].call("GET","/payments/"+key).status_code==404

@pytest.mark.parametrize("amount",[1,500,5000])
def test_other_payment(clients,amount):
    a,c=clients
    key="other-"+uuid.uuid4().hex
    assert a.call("POST","/accounts",json={"id":key,"balance":5000}).status_code==201
    r=pay(a,key,amount)
    assert r.status_code==201
    assert c.call("GET","/payments/"+r.json()["id"]).status_code==403
