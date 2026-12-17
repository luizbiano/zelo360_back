"""Commercial state rules. Persistence and OS transitions belong to the workflow service."""
from fastapi import HTTPException

TRANSITIONS={
    "RASCUNHO":{"ENVIADO","SUBSTITUIDO","CANCELADO"},
    "ENVIADO":{"APROVADO","REJEITADO","CANCELADO"},
    "APROVADO":set(),
    "REJEITADO":set(),
    "SUBSTITUIDO":set(),
    "CANCELADO":set(),
}
REASON_REQUIRED={"REJEITADO","CANCELADO"}
def validate_transition(current,target,reason=None):
    if target not in TRANSITIONS.get(current,set()):
        raise HTTPException(409,"Transição de orçamento não permitida")
    if target in REASON_REQUIRED and not (reason or "").strip():
        raise HTTPException(422,"Justificativa obrigatória")
