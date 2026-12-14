"""Stage a restricted preview. The repository retains contextual samples for audit."""
import json
import shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def stage(destination):
    source=ROOT/"site"
    dest=Path(destination).resolve()
    if dest==source or source in dest.parents or dest.exists():
        raise ValueError("Destination must be a new directory outside site")
    config=json.loads((source/"data/release.json").read_text(encoding="utf-8"))
    if config.get("mode")!="preview" or config.get("publish_contextual_records") is not False:
        raise ValueError("No validated release policy implemented")
    shutil.copytree(source,dest)
    for filename in ("propostas.json","bairros.json"):
        (dest/"data"/filename).write_text(json.dumps({"coverage":"Registros contextuais temporariamente indisponíveis para auditoria documental. Ausência de dados não equivale a zero.","records":[]},ensure_ascii=False,indent=2),encoding="utf-8")
if __name__=="__main__":
    import sys
    stage(sys.argv[1])
