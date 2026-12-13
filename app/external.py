from fastapi import FastAPI, HTTPException
app=FastAPI()
@app.get("/health")
def health(): return {"status":"ok"}
@app.get("/validate/{name}")
def validate(name:str):
    if name=="jane": raise HTTPException(503,"Synthetic outage")
    return {"valid":True}
