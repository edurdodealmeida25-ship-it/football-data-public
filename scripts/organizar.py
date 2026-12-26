"""Materializa a entrega pública já sanitizada e seu índice. Nenhum acesso privado."""
import json
import re
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

BRT=ZoneInfo("America/Sao_Paulo")
IDENTITY=("mandante","visitante","competicao","inicio_utc")

def instant(value):
    return datetime.fromisoformat(value.replace("Z","+00:00"))

def read(path):
    if path.is_symlink(): raise ValueError("Link inválido")
    return json.loads(path.read_bytes())

def save(path,obj):
    if path.is_symlink(): raise ValueError("Link inválido")
    path.write_text(json.dumps(obj,ensure_ascii=False,sort_keys=True,allow_nan=False,separators=(",",":"))+"\n",encoding="utf-8")

def day_index(d):
    day=d["data"]
    date.fromisoformat(day)
    games={}
    feed=d.get("agenda",{})
    official=set()
    def add(row):
        key=row["jid"]
        if not isinstance(key,str) or not key: raise ValueError("ID inválido")
        item=games.setdefault(key,dict(jid=key,projecoes=None,entradas=None))
        for field in IDENTITY:
            val=row.get(field)
            if not isinstance(val,str) or not val: raise ValueError("Identidade ausente")
            if field in item and item[field]!=val:
                if field!="inicio_utc" or instant(item[field])!=instant(val):
                    raise ValueError("Identidade conflitante: "+key)
            item[field]=val
        start=instant(item["inicio_utc"])
        if start.tzinfo is None or start.astimezone(BRT).date().isoformat()!=day: raise ValueError("Data incorreta")
        return item
    for row in feed.get("jogos",[]): add(row)
    for row in d.get("previa",{}).get("jogos",[]): add(row)
    for row in d.get("times",[]):
        add(row)
        official.add(row["jid"])
    for row in d.get("palpites",{}).get("itens",[]):
        item=add(row)
        official.add(row["jid"])
        item["projecoes"]=(item["projecoes"] or 0)+1
    for row in d.get("entradas",{}).get("itens",[]):
        item=add(row)
        official.add(row["jid"])
        item["entradas"]=(item["entradas"] or 0)+1
    for key in official:
        for block, field in (("palpites","projecoes"),("entradas","entradas")):
            if games[key][field] is None and d.get(block,{}).get("status") in ("ok","sem_entradas"):
                games[key][field]=0
    for key,name in d.get("arbitros",{}).items():
        if not isinstance(name,str) or not name.strip(): raise ValueError("Árbitro inválido")
        if key in games: games[key]["arbitro"]=name
    out=dict(data=day,jogos=sorted(games.values(),key=lambda g:(g["inicio_utc"],g["jid"])))
    if feed:
        out.update({k:feed[k] for k in ("cobertura","agenda_utc","gerado_utc") if k in feed})
    return out

def organize(base=Path(".")):
    for name in ("dados","entrega","agenda"):
        if (base/name).is_symlink(): raise ValueError("Link inválido")
        (base/name).mkdir(exist_ok=True)
    root=base/"dados"
    for file in (base/"entrega").glob("*.json"):
        if not re.fullmatch(r"(?:\d{4}-\d{2}-\d{2}|desempenho)\.json",file.name): raise ValueError(file)
        src=read(file)
        if file.stem=="desempenho":
            save(root/file.name,dict(simulacao=True,grupos=src["grupos"]))
            continue
        new=src["blocos"]
        old=read(root/file.name) if (root/file.name).exists() else {}
        # Legacy writers may omit the new supplemental blocks. Keep the last known
        # public snapshot until replaced, never present its timestamp as current.
        retained={k:old[k] for k in ("agenda","previa_liga","arbitros") if k in old and k not in new}
        save(root/file.name,dict(versao=1,data=file.stem,**retained,**new))
    index=[]
    for file in sorted(root.glob("????-??-??.json")):
        day=date.fromisoformat(file.stem).isoformat()
        d=read(file)
        if d["data"]!=day: raise ValueError("Data divergente")
        agenda=day_index(d)
        save(base/"agenda"/file.name,agenda)
        item=dict(data=day,jogos=len(agenda["jogos"]),arquivo="dados/"+file.name,agenda="agenda/"+file.name)
        if "cobertura" in agenda: item["cobertura"]=agenda["cobertura"]
        index.append(item)
    if not index: raise ValueError("Sem edições")
    save(base/"indice.json",index)

if __name__=="__main__":
    organize()
