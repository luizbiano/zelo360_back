from sqlalchemy import text
from fastapi import HTTPException
MODULES=["clientes","fornecedores","grupos","tipos","servicos","produtos","unidades","ordens_servico","orcamentos","orcamento_precos","orcamento_descontos","orcamento_envio","orcamento_decisao","os_liberacao","os_execucao","almoxarifados","estoque_localizacoes","estoque_parametros","estoque_saldos"]
OPS=["consultar","incluir","editar","excluir"]
def allowed_ops(module):
    return ['consultar'] if module=='estoque_saldos' else OPS
def matrix(db,perfil):
    if perfil=="ADMIN": return {m:allowed_ops(m)[:] for m in MODULES}
    rows=db.execute(text("SELECT modulo,operacao FROM perfil_permissao WHERE perfil_id=:p"),{"p":perfil})
    result={m:[] for m in MODULES}
    for m,o in rows:
        if m in result and o in allowed_ops(m): result[m].append(o)
    return result
def check(db,actor,module,operation):
    if operation not in matrix(db,actor.perfil_id).get(module,[]): raise HTTPException(403,"Permissão insuficiente")

