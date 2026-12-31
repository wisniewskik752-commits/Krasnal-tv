#!/usr/bin/env python3
import datetime as dt
import email.utils
import os
import re
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

SOURCE = 'https://epg.ovh/pl.xml'
PLAYLIST = Path('krasnal-tv.m3u')
OUTPUT = Path('epg.xml')

def playlist_ids():
    ids = set()
    for line in PLAYLIST.read_text(encoding='utf-8').splitlines():
        if line.startswith('#EXTINF'):
            match = re.search(r'tvg-id="([^"]+)"', line)
            if match:
                ids.add(match.group(1))
    return ids

def main():
    request = urllib.request.Request(SOURCE, headers={'User-Agent': 'KRASNAL-TV-EPG/1.0'})
    with urllib.request.urlopen(request, timeout=60) as response:
        raw = response.read()
    root = ET.fromstring(raw)
    ids = playlist_ids()
    now = dt.datetime.now(dt.timezone.utc)
    end = now + dt.timedelta(hours=36)
    selected = set()
    for programme in root.findall('programme'):
        channel = programme.get('channel', '')
        if channel not in ids:
            continue
        start = programme.get('start', '')
        stop = programme.get('stop', '')
        try:
            start_dt = dt.datetime.strptime(start[:14], '%Y%m%d%H%M%S').replace(tzinfo=dt.timezone.utc)
            stop_dt = dt.datetime.strptime(stop[:14], '%Y%m%d%H%M%S').replace(tzinfo=dt.timezone.utc)
        except ValueError:
            continue
        if stop_dt >= now and start_dt <= end:
            selected.add(channel)
    out = ET.Element('tv', {'source-info-name': 'epg.ovh', 'generator-info-name': 'KRASNAL TV'})
    for channel in root.findall('channel'):
        if channel.get('id') in selected:
            out.append(channel)
    for programme in root.findall('programme'):
        if programme.get('channel') not in selected:
            continue
        try:
            start_dt = dt.datetime.strptime(programme.get('start', '')[:14], '%Y%m%d%H%M%S').replace(tzinfo=dt.timezone.utc)
            stop_dt = dt.datetime.strptime(programme.get('stop', '')[:14], '%Y%m%d%H%M%S').replace(tzinfo=dt.timezone.utc)
        except ValueError:
            continue
        if stop_dt >= now and start_dt <= end:
            out.append(programme)
    if not selected:
        raise RuntimeError('No matching EPG channels found; keeping previous epg.xml unchanged')
    ET.indent(out, space='  ')
    ET.ElementTree(out).write(OUTPUT, encoding='utf-8', xml_declaration=True)
    print(f'Created {OUTPUT}: {len(selected)} channels, {sum(1 for x in out.findall("programme"))} programmes')

if __name__ == '__main__':
    main()