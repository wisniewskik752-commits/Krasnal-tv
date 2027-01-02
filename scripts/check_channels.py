#!/usr/bin/env python3
"""Build a cautious, HLS-aware availability report for KRASNAL TV."""
import concurrent.futures
import json
import re
import time
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen

PLAYLIST = "krasnal-tv.m3u"
OUTPUT = "catalog-status.json"
TIMEOUT = 8
WORKERS = 12
MAX_MANIFEST_BYTES = 256 * 1024
FAILURE_THRESHOLD = 3
USER_AGENT = "KRASNAL-TV-Monitor/2.0"


def parse(text):
    rows, info = [], None
    for raw in text.replace("\ufeff", "").splitlines():
        line = raw.strip()
        if line.startswith("#EXTINF"):
            info = line
        elif line and not line.startswith("#") and info:
            name = info.split(",", 1)[-1].strip() or "Bez nazwy"
            match = re.search(r'group-title="([^"]*)"', info)
            group = match.group(1) if match else "Inne"
            rows.append({"name": name.replace(" [NIEZWERYFIKOWANY]", ""),
                         "group": group, "url": line.split()[0]})
            info = None
    return rows


def _request(url, headers=None):
    return Request(url, headers={"User-Agent": USER_AGENT, **(headers or {})})


def _read_manifest(url):
    with urlopen(_request(url, {"Range": f"bytes=0-{MAX_MANIFEST_BYTES - 1}"}),
                 timeout=TIMEOUT) as response:
        return response.status, response.geturl(), response.read(MAX_MANIFEST_BYTES)


def _is_hls(body):
    return body[:4096].decode("utf-8-sig", errors="replace").lstrip().startswith("#EXTM3U")


def _first_hls_reference(body, base_url):
    lines = [line.strip() for line in body.decode("utf-8-sig", errors="replace").splitlines()
             if line.strip()]
    for index, line in enumerate(lines[:-1]):
        if line.startswith("#EXT-X-STREAM-INF"):
            candidate = lines[index + 1]
            if not candidate.startswith("#"):
                return urljoin(base_url, candidate), "playlist"
    for line in lines:
        if not line.startswith("#"):
            return urljoin(base_url, line), "segment"
    return None, None


def check(item, previous=None):
    previous = previous or {}
    previous_failures = int(previous.get("consecutive_failures", 0) or 0)
    url = item["url"]
    if not re.match(r"^https?://", url, re.I):
        return {**item, "status": "invalid_url", "http_status": None,
                "response_ms": None, "checked": False,
                "consecutive_failures": previous_failures, "recommended_action": "review_url"}
    if item["group"].strip().lower() == "do weryfikacji":
        return {**item, "status": "not_tested", "http_status": None,
                "response_ms": None, "checked": False,
                "consecutive_failures": previous_failures,
                "recommended_action": "verify_authorization_before_testing"}

    started = time.monotonic()
    try:
        code, final_url, body = _read_manifest(url)
        elapsed = round((time.monotonic() - started) * 1000)
        looks_hls = urlsplit(final_url).path.lower().endswith((".m3u8", ".m3u"))
        if _is_hls(body):
            reference, kind = _first_hls_reference(body, final_url)
            detail = "hls_manifest_valid"
            if reference and kind == "playlist":
                _, _, child = _read_manifest(reference)
                if not _is_hls(child):
                    raise ValueError("variant_manifest_invalid")
                detail = "hls_master_and_variant_valid"
            elif reference and kind == "segment":
                with urlopen(_request(reference, {"Range": "bytes=0-0"}), timeout=TIMEOUT) as response:
                    if response.status not in (200, 206):
                        raise ValueError("first_segment_unavailable")
                detail = "hls_manifest_and_first_segment_reachable"
        elif looks_hls:
            raise ValueError("response_is_not_an_hls_manifest")
        else:
            detail = "http_resource_reachable"
        return {**item, "status": "online", "http_status": code,
                "response_ms": elapsed, "checked": True, "check_detail": detail,
                "consecutive_failures": 0, "recommended_action": "keep"}
    except HTTPError as error:
        code = error.code
        status = "blocked_or_restricted" if code in (401, 403, 407, 451) else "http_error"
        elapsed = round((time.monotonic() - started) * 1000)
        failures = previous_failures + 1
        return {**item, "status": status, "http_status": code, "response_ms": elapsed,
                "checked": True, "consecutive_failures": failures,
                "recommended_action": "review_remove" if failures >= FAILURE_THRESHOLD else "keep"}
    except (URLError, TimeoutError, OSError, ValueError) as error:
        elapsed = round((time.monotonic() - started) * 1000)
        failures = previous_failures + 1
        return {**item, "status": "unreachable", "http_status": None,
                "response_ms": elapsed, "checked": True, "error": str(error)[:160],
                "consecutive_failures": failures,
                "recommended_action": "review_remove" if failures >= FAILURE_THRESHOLD else "keep"}


def main():
    with open(PLAYLIST, encoding="utf-8") as file:
        rows = parse(file.read())
    previous_by_url = {}
    try:
        with open(OUTPUT, encoding="utf-8") as file:
            old = json.load(file)
        previous_by_url = {row["url"]: row for row in old.get("channels", [])}
    except (OSError, ValueError, TypeError):
        pass
    seen, unique = set(), []
    for row in rows:
        if row["url"] not in seen:
            seen.add(row["url"])
            unique.append(row)
    with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as pool:
        results = list(pool.map(lambda row: check(row, previous_by_url.get(row["url"])), unique))
    counts = {}
    for row in results:
        counts[row["status"]] = counts.get(row["status"], 0) + 1
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source": PLAYLIST, "monitor_version": 2,
        "policy": {"failure_threshold": FAILURE_THRESHOLD,
                   "automatic_playlist_deletion": False,
                   "discovery": "Only existing playlist URLs are checked; new streams require manual authorization review."},
        "note": ("HLS manifests and one initial child reference are checked where possible. "
                 "Reachability is not proof of smooth playback or redistribution rights. "
                 "Entries in 'Do weryfikacji' are not probed. Three consecutive failures "
                 "recommend manual review; no playlist entry is automatically deleted."),
        "total": len(results), "counts": counts, "channels": results}
    with open(OUTPUT, "w", encoding="utf-8") as file:
        json.dump(payload, file, ensure_ascii=False, indent=2)
        file.write("\n")
    print("Report:", len(results), "unique URLs;", json.dumps(counts, ensure_ascii=False))


if __name__ == "__main__":
    main()
