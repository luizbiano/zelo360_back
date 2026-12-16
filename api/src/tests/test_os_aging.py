from datetime import datetime,timezone,timedelta
from types import SimpleNamespace
from app.service.os_service import aging

def test_aging_by_stage():
    start=datetime(2026,1,1,tzinfo=timezone.utc)
    row=SimpleNamespace(dt_inclusao=start,status="EM_AVALIACAO",prazo_previsto=start+timedelta(hours=2))
    events=[SimpleNamespace(ocorrido_em=start,status_novo="ABERTA"),SimpleNamespace(ocorrido_em=start+timedelta(hours=1),status_novo="EM_AVALIACAO")]
    result=aging(row,events,start+timedelta(hours=3))
    assert result["etapas"]=={"ABERTA":3600,"EM_AVALIACAO":7200}
    assert result["segundos_total"]==10800
    assert result["atrasada"]

def test_cancelled_stops_clock():
    start=datetime(2026,1,1,tzinfo=timezone.utc)
    row=SimpleNamespace(dt_inclusao=start,status="CANCELADA",prazo_previsto=start)
    events=[SimpleNamespace(ocorrido_em=start+timedelta(hours=1),status_novo="CANCELADA")]
    result=aging(row,events,start+timedelta(days=1))
    assert result["segundos_total"]==3600
    assert not result["atrasada"]
