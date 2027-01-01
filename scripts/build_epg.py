#!/usr/bin/env python3
import datetime as dt
import gzip
import re
import unicodedata
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

SOURCES = ['https://epg.ovh/pl.xml', 'https://epg.today/free/centraleurope.xml.gz']
PLAYLIST = Path('krasnal-tv.m3u')
OUTPUT = Path('epg.xml')

def norm(value):
    value = unicodedata.normalize('NFKD', value).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '', value)

def playlist_names_and_ids():
    names, ids = set(), set()
    for line in PLAYLIST.read_text(encoding='utf-8').splitlines():
        if not line.startswith('#EXTINF'):
            continue
        name = line.split(',', 1)[-1].strip()
        if name:
            names.add(norm(name))
        match = re.search(r'tvg-name="([^"]+)"', line)
        if match:
            names.add(norm(match.group(1)))
        match = re.search(r'tvg-id="([^"]+)"', line)
        if match:
            ids.add(match.group(1))
    return names, ids

def parse_xmltv_datetime(value):
    """Parse XMLTV time with its optional numeric timezone offset."""
    match = re.fullmatch(r"(\d{14})(?:\s*([+-])(\d{2})(\d{2}))?", (value or "").strip())
    if not match:
        raise ValueError(f"Invalid XMLTV timestamp: {value!r}")
    instant = dt.datetime.strptime(match.group(1), "%Y%m%d%H%M%S")
    sign, hours, minutes = match.group(2), match.group(3), match.group(4)
    if sign:
        offset = (int(hours) * 60 + int(minutes)) * (1 if sign == "+" else -1)
        instant = instant.replace(tzinfo=dt.timezone(dt.timedelta(minutes=offset)))
    else:
        instant = instant.replace(tzinfo=dt.timezone.utc)
    return instant.astimezone(dt.timezone.utc)


def main():
    raw = None
    errors = []
    for source in SOURCES:
        try:
            request = urllib.request.Request(source, headers={
                'User-Agent': 'Mozilla/5.0 (compatible; KRASNAL-TV-EPG/1.0)',
                'Accept': 'application/xml,text/xml,application/gzip,*/*'
            })
            with urllib.request.urlopen(request, timeout=90) as response:
                raw = response.read()
            if raw[:2] == b'\x1f\x8b':
                raw = gzip.decompress(raw)
            root = ET.fromstring(raw)
            print(f'EPG source selected: {source}')
            break
        except Exception as error:
            errors.append(f'{source}: {error}')
            raw = None
    if raw is None:
        raise RuntimeError('All EPG sources failed: ' + '; '.join(errors))
    names, ids = playlist_names_and_ids()
    matched = set()
    for channel in root.findall('channel'):
        cid = channel.get('id', '')
        display_names = [norm(x.text or '') for x in channel.findall('display-name')]
        if cid in ids or any(x and x in names for x in display_names):
            matched.add(cid)
    now = dt.datetime.now(dt.timezone.utc)
    end = now + dt.timedelta(hours=36)
    out = ET.Element('tv', {'source-info-name': 'epg.ovh', 'generator-info-name': 'KRASNAL TV'})
    for channel in root.findall('channel'):
        if channel.get('id') in matched:
            out.append(channel)
    count = 0
    for programme in root.findall('programme'):
        if programme.get('channel') not in matched:
            continue
        try:
            start_dt = parse_xmltv_datetime(programme.get('start', ''))
            stop_dt = parse_xmltv_datetime(programme.get('stop', ''))
        except ValueError:
            continue
        if stop_dt >= now and start_dt <= end:
            out.append(programme)
            count += 1
    if not matched or not count:
        raise RuntimeError(f'No EPG matches: {len(matched)} channels, {count} programmes. Previous epg.xml left untouched.')
    ET.indent(out, space='  ')
    ET.ElementTree(out).write(OUTPUT, encoding='utf-8', xml_declaration=True)
    print(f'Created {OUTPUT}: {len(matched)} channels, {count} programmes')

if __name__ == '__main__':
    main()