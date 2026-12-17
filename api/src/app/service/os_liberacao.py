from fastapi import HTTPException

def validate_release(status,requires_budget,budget_statuses,target):
    if target=="APROVADA":
        if status not in ("ABERTA","EM_AVALIACAO") or requires_budget:
            raise HTTPException(409,"Liberação direta permitida somente para OS sem orçamento obrigatório")
        if any(s in ("RASCUNHO","ENVIADO","APROVADO") for s in budget_statuses):
            raise HTTPException(409,"Resolva o orçamento existente antes da liberação direta")
    elif target=="EM_EXECUCAO":
        if status!="APROVADA":
            raise HTTPException(409,"OS precisa estar aprovada")
        if requires_budget and budget_statuses.count("APROVADO")!=1:
            raise HTTPException(409,"Orçamento aprovado obrigatório")
        if any(s in ("RASCUNHO","ENVIADO") for s in budget_statuses):
            raise HTTPException(409,"Existe orçamento pendente")
    else:
        raise HTTPException(409,"Transição inválida")
