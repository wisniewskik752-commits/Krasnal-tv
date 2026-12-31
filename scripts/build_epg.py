#!/usr/bin/env python3
import datetime as dt
import re
import unicodedata
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

SOURCE = 'https://epg.ovh/pl.xml'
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

def main():
    request = urllib.request.Request(SOURCE, headers={'User-Agent': 'KRASNAL-TV-EPG/1.0'})
    with urllib.request.urlopen(request, timeout=60) as response:
        raw = response.read()
    root = ET.fromstring(raw)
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
            start_dt = dt.datetime.strptime(programme.get('start', '')[:14], '%Y%m%d%H%M%S').replace(tzinfo=dt.timezone.utc)
            stop_dt = dt.datetime.strptime(programme.get('stop', '')[:14], '%Y%m%d%H%M%S').replace(tzinfo=dt.timezone.utc)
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