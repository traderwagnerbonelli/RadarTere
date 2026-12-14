"""Read-only discovery of current profile image candidates; never publishes."""
import hashlib
import json
import time
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit

ROOT = Path(__file__).resolve().parents[1]
HOST = "camarateresopolis.com.br"

def allowed(url):
    u = urlsplit(url)
    return u.scheme == "https" and u.hostname == HOST and not u.username and not u.password

class NoExternalRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not allowed(newurl):
            raise ValueError("redirect outside official host")
        return super().redirect_request(req, fp, code, msg, headers, newurl)

class Images(HTMLParser):
    def __init__(self, base):
        super().__init__()
        self.base, self.candidates = base, []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "img":
            values = [(k, a.get(k)) for k in ("src", "data-src", "data-lazy-src")]
        elif tag == "meta" and a.get("property") == "og:image":
            values = [("og:image", a.get("content"))]
        else:
            return
        for kind, raw in values:
            if not raw:
                continue
            url = urljoin(self.base, raw)
            if allowed(url) and "/wp-content/uploads/" in urlsplit(url).path:
                item = {"url": url, "kind": kind, "alt": a.get("alt", ""), "class": a.get("class", "")}
                if item not in self.candidates:
                    self.candidates.append(item)

def inspect(url):
    if not allowed(url) or not urlsplit(url).path.startswith("/vereador/"):
        raise ValueError("unexpected profile URL")
    request = urllib.request.Request(url, headers={"User-Agent": "RadarTere/0.1 (public civic data research)"})
    with urllib.request.build_opener(NoExternalRedirect()).open(request, timeout=20) as response:
        body = response.read(2_000_001)
        if len(body) > 2_000_000 or response.headers.get_content_type() != "text/html":
            raise ValueError("unexpected response")
        parser = Images(response.geturl())
        parser.feed(body.decode(response.headers.get_content_charset() or "utf-8", errors="replace"))
        return {"status": response.status, "final_url": response.geturl(), "sha256": hashlib.sha256(body).hexdigest(), "candidates": parser.candidates}

def main():
    roster = json.loads((ROOT / "site/data/vereadores.json").read_text(encoding="utf-8"))
    results = []
    for record in roster["records"]:
        row = {"name": record["name"], "source": record["profile_url"]}
        try:
            row.update(inspect(row["source"]))
        except (OSError, ValueError) as exc:
            row["error"] = str(exc)
        results.append(row)
        time.sleep(3)
    print(json.dumps(results, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
