import os,json,urllib.request,html
from fastapi import HTTPException
def enabled():
    return os.getenv("MAILERSEND_ENABLED","false").lower()=="true"
def send(email,subject,message):
    key=os.getenv("MAILERSEND_API_KEY")
    sender=os.getenv("MAILERSEND_FROM_EMAIL")
    if not enabled() or not key or not sender: raise HTTPException(503,"Envio de e-mail indisponível")
    body={"from":{"email":sender,"name":"Zelo360"},"to":[{"email":email}],"subject":subject,"text":message,"html":"<h2 style='color:#16836D'>Zelo360</h2><p>"+html.escape(message).replace("\n","<br>")+"</p>"}
    req=urllib.request.Request("https://api.mailersend.com/v1/email",data=json.dumps(body).encode(),headers={"Authorization":"Bearer "+key,"Content-Type":"application/json","Accept":"application/json"},method="POST")
    try:
        with urllib.request.urlopen(req,timeout=15) as response:
            if response.status!=202: raise RuntimeError("unexpected response")
    except Exception:
        raise HTTPException(503,"Não foi possível enviar o e-mail")
