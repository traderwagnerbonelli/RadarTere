"""Inspect public WordPress API structure, without publishing extracted claims."""
import json
import hashlib
import time
import urllib.request
from urllib.parse import urlencode

BASE = "https://camarateresopolis.com.br/wp-json/wp/v2/"
def get(resource, params):
    url = BASE + resource + "?" + urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent":"RadarTere/0.1 civic data research"})
    with urllib.request.urlopen(req, timeout=30) as response:
        raw = response.read(4_000_001)
        if len(raw) > 4_000_000 or response.headers.get_content_type() != "application/json":
            raise ValueError("Unexpected response")
        data = json.loads(raw)
        if not isinstance(data, (list, dict)):
            raise ValueError("Expected collection")
        return {"url":url,"sha256":hashlib.sha256(raw).hexdigest(),"total":response.headers.get("X-WP-Total"),"pages":response.headers.get("X-WP-TotalPages"),"records":data}

def main():
    result = {}
    for resource, params in [
        ("categories", {"per_page":100,"_fields":"id,name,slug,count"}),
        ("posts", {"per_page":5,"after":"2025-01-01T00:00:00","_fields":"id,date,modified,link,title,categories"}),
        ("types", {}),
    ]:
        try:
            result[resource] = get(resource, params)
        except (OSError, ValueError) as exc:
            result[resource] = {"error":str(exc)}
        time.sleep(3)
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__ == "__main__":
    main()
