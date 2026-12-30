#!/usr/bin/env python3
"""Build a cautious HTTP availability report for the public KRASNAL TV M3U."""
import concurrent.futures, json, re, time
from datetime import datetime, timezone
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

PLAYLIST = "krasnal-tv.m3u"
OUTPUT = "catalog-status.json"
TIMEOUT = 8
WORKERS = 12

def parse(text):
    rows=[]; info=None
    for raw in text.replace("\\ufeff","").splitlines():
        line=raw.strip()
        if line.startswith("#EXTINF"):
            info=line
        elif line and not line.startswith("#") and info:
            name=info.split(",",1)[-1].strip() or "Bez nazwy"
            group=(re.search(r'group-title="([^"]*)"', info) or [None,"Inne"])[1]
            rows.append({"name":name.replace(" [NIEZWERYFIKOWANY]",""),"group":group,"url":line})
            info=None
    return rows

def check(item):
    url=item["url"]
    if not re.match(r"^https?://",url,re.I):
        return {**item,"status":"invalid_url","http_status":None,"response_ms":None,"checked":False}
    # Entries explicitly placed in the unverified group are reported but not probed.
    if item["group"].strip().lower()=="do weryfikacji":
        return {**item,"status":"not_tested","http_status":None,"response_ms":None,"checked":False}
    started=time.monotonic()
    try:
        req=Request(url, method="HEAD", headers={"User-Agent":"KRASNAL-TV-StatusCheck/1.0"})
        try:
            with urlopen(req, timeout=TIMEOUT) as response:
                code=response.status
        except HTTPError as e:
            code=e.code
            if code in (403,405,501):
                req=Request(url, headers={"Range":"bytes=0-0","User-Agent":"KRASNAL-TV-StatusCheck/1.0"})
                with urlopen(req, timeout=TIMEOUT) as response: code=response.status
        elapsed=round((time.monotonic()-started)*1000)
        status="online" if 200 <= code < 400 or code==206 else ("blocked_or_restricted" if code in (401,403,407,451) else "http_error")
        return {**item,"status":status,"http_status":code,"response_ms":elapsed,"checked":True}
    except Exception as e:
        elapsed=round((time.monotonic()-started)*1000)
        reason=type(e).__name__
        return {**item,"status":"unreachable","http_status":None,"response_ms":elapsed,"checked":True,"error":reason}

def main():
    with open(PLAYLIST,encoding="utf-8") as f: rows=parse(f.read())
    seen=set(); unique=[]
    for row in rows:
        key=row["url"]
        if key not in seen: seen.add(key); unique.append(row)
    with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as pool:
        results=list(pool.map(check,unique))
    counts={}
    for row in results: counts[row["status"]]=counts.get(row["status"],0)+1
    payload={"generated_at":datetime.now(timezone.utc).isoformat(),"source":"krasnal-tv.m3u","note":"HTTP check only. HTTP 200 does not prove that video plays smoothly, that HLS segments work, or that redistribution is authorized. Entries in 'Do weryfikacji' are deliberately not probed.","total":len(results),"counts":counts,"channels":results}
    with open(OUTPUT,"w",encoding="utf-8") as f: json.dump(payload,f,ensure_ascii=False,indent=2)
    print("Report:",len(results),"unique URLs;",json.dumps(counts,ensure_ascii=False))
if __name__=="__main__": main()
