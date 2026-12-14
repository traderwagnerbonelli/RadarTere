"""Collect public institutional post metadata, not a legislative census."""
import json
import time
import html
from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import urlsplit
from wp_probe import get

def collect():
    params={"per_page":20,"after":"2025-01-01T00:00:00","orderby":"id","order":"asc","_fields":"id,date,modified,link,title,categories"}
    first=get("posts",dict(params,page=1))
    total=int(first["total"])
    pages=int(first["pages"])
    if not 1<=pages<=100 or total<1:
        raise ValueError("Unexpected coverage")
    batches=[first]
    for page in range(2,pages+1):
        time.sleep(3)
        batches.append(get("posts",dict(params,page=page)))
    rows=[]
    for b in batches:
        if int(b["total"])!=total or int(b["pages"])!=pages:
            raise ValueError("Collection changed during pagination")
        for p in b["records"]:
            u=urlsplit(p["link"])
            if u.scheme!="https" or u.hostname!="camarateresopolis.com.br":
                raise ValueError("Unexpected source")
            rows.append({"id":p["id"],"published":p["date"],"modified":p["modified"],"source":p["link"],"title":html.unescape(p["title"]["rendered"]),"categories":p["categories"]})
    if len(rows)!=total or len({p["id"] for p in rows})!=total:
        raise ValueError("Incomplete or duplicate collection")
    return {"collected_at":datetime.now(timezone.utc).isoformat(),"coverage":"Publicações retornadas pela API WordPress desde 2025; não equivale a sessões ou proposições.","total":total,"evidence":[{"url":b["url"],"sha256":b["sha256"]} for b in batches],"records":rows}

if __name__=="__main__":
    print(json.dumps(collect(),ensure_ascii=False,indent=2))
