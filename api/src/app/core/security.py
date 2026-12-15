import os, jwt
from datetime import datetime, timezone, timedelta
from pwdlib import PasswordHash
password_hash = PasswordHash.recommended()
def secret():
    value = os.environ["JWT_SECRET"]
    if len(value) < 32: raise RuntimeError("JWT_SECRET precisa de 32 caracteres ou mais")
    return value
def token(user):
    return jwt.encode({"sub":str(user.id),"ver":user.token_version,"exp":datetime.now(timezone.utc)+timedelta(hours=1)},secret(),algorithm="HS256")
