from sqlalchemy import text
from fastapi import HTTPException
MODULES=["clientes","fornecedores","grupos","tipos","servicos","produtos","unidades","ordens_servico","orcamentos","orcamento_precos","orcamento_descontos","orcamento_envio","orcamento_decisao","os_liberacao","os_execucao"]
OPS=["consultar","incluir","editar","excluir"]
def matrix(db,perfil):
    if perfil=="ADMIN": return {m:OPS[:] for m in MODULES}
    rows=db.execute(text("SELECT modulo,operacao FROM perfil_permissao WHERE perfil_id=:p"),{"p":perfil})
    result={m:[] for m in MODULES}
    for m,o in rows:
        if m in result and o in OPS: result[m].append(o)
    return result
def check(db,actor,module,operation):
    if operation not in matrix(db,actor.perfil_id).get(module,[]): raise HTTPException(403,"Permissão insuficiente")
