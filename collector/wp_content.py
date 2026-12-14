"""Collect full published texts for review, never infer legislative acts."""
import json
import time
from html.parser import HTMLParser
from wp_probe import get
from wp_collect import collect

class PlainText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts=[]
        self.skip=0
    def handle_starttag(self,tag,attrs):
        if tag in ("script","style"): self.skip+=1
        if tag in ("p","br","li","h2","h3","div"): self.parts.append("\n")
    def handle_endtag(self,tag):
        if tag in ("script","style"): self.skip=max(0,self.skip-1)
        if tag in ("p","li","div"): self.parts.append("\n")
    def handle_data(self,data):
        if not self.skip: self.parts.append(data)
    def text(self):
        return "\n".join(x.strip() for x in "".join(self.parts).splitlines() if x.strip())

def run():
    index=collect()
    result=[]
    evidence=[]
    for offset in range(0,len(index["records"]),5):
        group=index["records"][offset:offset+5]
        ids={r["id"]:r for r in group}
        response=get("posts",{"include":",".join(map(str,ids)),"per_page":5,"_fields":"id,modified,link,content"})
        found=set()
        for row in response["records"]:
            i=row["id"]
            if i not in ids or i in found or row["link"]!=ids[i]["source"] or row["modified"]!=ids[i]["modified"]:
                raise ValueError("Publication changed or duplicate ID")
            found.add(i)
            parser=PlainText()
            parser.feed(row["content"]["rendered"])
            body=parser.text()
            result.append(dict(ids[i],text=body or None,content_status="available" if body else "empty_rendered_text",source_response_sha256=response["sha256"]))
        if found!=set(ids): raise ValueError("Missing publication")
        evidence.append({"url":response["url"],"sha256":response["sha256"]})
        time.sleep(3)
    return {"coverage":index["coverage"],"collected_at":index["collected_at"],"total":len(result),"text_available":sum(r["text"] is not None for r in result),"text_missing_ids":[r["id"] for r in result if r["text"] is None],"evidence":evidence,"records":result}
if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
