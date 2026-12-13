import os
import requests
class Client:
    def __init__(self,user):
        self.base=os.getenv("BASE_URL","http://localhost:8000")
        self.session=requests.Session()
        r=self.session.post(self.base+"/auth/token",json={"username":user,"password":os.environ["ADMIN_PASSWORD" if user=="admin" else "DEMO_PASSWORD"]},timeout=5)
        r.raise_for_status()
        self.session.headers["Authorization"]="Bearer "+r.json()["access_token"]
    def call(self,method,path,**kwargs):
        return self.session.request(method,self.base+path,timeout=10,**kwargs)
