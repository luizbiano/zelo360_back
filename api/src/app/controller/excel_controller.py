from io import BytesIO
from fastapi import APIRouter,Depends,UploadFile,File,HTTPException
from fastapi.responses import StreamingResponse
from openpyxl import Workbook,load_workbook
from openpyxl.worksheet.datavalidation import DataValidation
from sqlalchemy import select
from app.core.database import get_db
from app.core.dependencies import require_active_session
from app.core.permissions import check
from app.model.cadastro_model import Cadastro
from app.data.unidade_data import UnidadeData
from app.schema.cadastro_schema import CadastroInput
from app.service.cadastro_service import CadastroService
from app.schema.unidade_schema import UnidadeInput
from app.service.unidade_service import UnidadeService
router=APIRouter(prefix="/excel",tags=["Excel"])
FIELDS={"clientes":["nome","documento","email","telefone","endereco"],"fornecedores":["nome","documento","email","telefone","endereco"],"grupos":["nome"],"tipos":["nome","grupo"],"servicos":["nome","grupo","tipo","unidade","preco"],"produtos":["nome","unidade","preco"],"unidades":["sigla","descricao"]}
EXAMPLES={"nome":"Exemplo","documento":"12345678900","email":"exemplo@example.com","telefone":"34999999999","endereco":"Rua Exemplo, 10","grupo":"Pintura","tipo":"Pintura interna","unidade":"M²","preco":10,"sigla":"KM","descricao":"Quilômetro"}
def rows(db,c):
    return db.scalars(select(Cadastro).where(Cadastro.categoria==c,Cadastro.fl_delete=="0")).all()
def workbook(db,c,export):
    w=Workbook();s=w.active;s.title="Dados";s.append(FIELDS[c]);i=w.create_sheet("Instruções");i.append(["Preencha apenas Dados. Exemplo abaixo."]);i.append(FIELDS[c]);i.append([EXAMPLES[k] for k in FIELDS[c]])
    if "unidade" in FIELDS[c]:
        l=w.create_sheet("Listas")
        for u in UnidadeData.list(db): l.append([u.sigla])
        if l.max_row:
            from openpyxl.workbook.defined_name import DefinedName
            w.defined_names.add(DefinedName("Unidades",attr_text="'Listas'!$A$1:$A$"+str(l.max_row)))
            d=DataValidation(type="list",formula1="Unidades",allow_blank=False,showErrorMessage=True);s.add_data_validation(d);col=chr(65+FIELDS[c].index("unidade"));d.add(col+"2:"+col+"5001")
    if export:
        for r in (UnidadeData.list(db) if c=="unidades" else rows(db,c)):
            values=[]
            for k in FIELDS[c]:
                if k in ("grupo","tipo"):
                    parent=db.get(Cadastro,r.pai_id)
                    if k=="grupo" and c=="servicos": parent=db.get(Cadastro,parent.pai_id) if parent else None
                    values.append(parent.nome if parent else "")
                else: values.append(getattr(r,k))
            s.append(values)
            for cell in s[s.max_row]:
                if isinstance(cell.value,str): cell.data_type="s"
    out=BytesIO();w.save(out);out.seek(0);return StreamingResponse(out,media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",headers={"Content-Disposition":f'attachment; filename="{c}.xlsx"'})
@router.get("/{c}/{mode}")
def download(c:str,mode:str,db=Depends(get_db),actor=Depends(require_active_session)):
    if c not in FIELDS or mode not in ("template","export"): raise HTTPException(404)
    check(db,actor,c,"consultar");return workbook(db,c,mode=="export")
def process(c,file,db,actor,apply):
    if c not in FIELDS: raise HTTPException(404)
    check(db,actor,c,"incluir")
    raw=file.file.read(5*1024*1024+1)
    if len(raw)>5*1024*1024: raise HTTPException(413,"Arquivo muito grande")
    try:
        w=load_workbook(BytesIO(raw),read_only=True,data_only=False);s=w["Dados"]
        it=s.iter_rows(values_only=True)
        if list(next(it))!=FIELDS[c]: raise ValueError()
    except Exception: raise HTTPException(422,"Template inválido")
    errors=[];valid=[];seen=set()
    def lookup(cat,name,parent=None):
        found=[r for r in rows(db,cat) if r.nome.casefold()==str(name).strip().casefold() and r.pai_id==parent]
        if len(found)!=1: raise ValueError("Vínculo inexistente ou ambíguo: "+str(name))
        return found[0].id
    for n,line in enumerate(it,2):
        if n>5001: raise HTTPException(422,"Limite de 5000 linhas")
        if not any(v is not None for v in line): continue
        try:
            if any(isinstance(v,str) and v.startswith("=") for v in line): raise ValueError("Fórmulas não permitidas")
            d={k:(str(v).strip() if v is not None and k!="preco" else v) for k,v in zip(FIELDS[c],line)}
            if c=="unidades":
                obj=UnidadeInput(**d);key=obj.sigla.strip().upper()
                if not obj.descricao.strip() or not key or any(x.isspace() for x in key) or "/" in key: raise ValueError("Sigla ou descrição inválida")
                if any(u.sigla==key for u in UnidadeData.list(db)): raise ValueError("Sigla duplicada")
            else:
                parent=None
                if c in ("tipos","servicos"): parent=lookup("grupos",d.pop("grupo"))
                if c=="servicos": parent=lookup("tipos",d.pop("tipo"),parent)
                obj=CadastroInput(**d,pai_id=parent);key=(obj.nome.strip().casefold(),parent)
                if not obj.nome.strip(): raise ValueError("Nome obrigatório")
                if c in ("servicos","produtos") and (obj.preco is None or not obj.unidade or obj.unidade.upper() not in {u.sigla for u in UnidadeData.list(db)}): raise ValueError("Preço ou unidade inválida")
                if any((r.nome.strip().casefold(),r.pai_id)==key for r in rows(db,c)): raise ValueError("Registro duplicado")
            if key in seen: raise ValueError("Duplicidade no arquivo")
            seen.add(key);valid.append((n,obj))
        except Exception as e: errors.append({"linha":n,"erro":str(e)})
    if apply and not errors:
        for n,obj in valid:
            try:
                if c=="unidades": UnidadeService.save(db,actor,obj)
                else: CadastroService.save(db,actor,c,obj)
            except Exception as e:
                db.rollback();errors.append({"linha":n,"erro":getattr(e,"detail",str(e))});break
    return {"validos":len(valid),"erros":errors,"importados":(len(valid) if not errors else 0) if apply else 0}
@router.post("/{c}/validar")
def validate(c:str,file:UploadFile=File(...),db=Depends(get_db),actor=Depends(require_active_session)): return process(c,file,db,actor,False)
@router.post("/{c}/importar")
def import_file(c:str,file:UploadFile=File(...),db=Depends(get_db),actor=Depends(require_active_session)): return process(c,file,db,actor,True)
