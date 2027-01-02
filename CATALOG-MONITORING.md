# KRASNAL TV catalog monitoring

GitHub Actions checks URLs already present in `krasnal-tv.m3u` every six
hours and can also be started manually from the Actions tab.

## Checks
- Bounded HTTP GET requests rather than HEAD-only checks.
- HLS manifest signature validation.
- For master playlists, validation of the first variant manifest.
- For media playlists, a one-byte range request for the first segment.
- Consecutive failure tracking across report runs.

Results are written to `catalog-status.json`. Three consecutive failures
produce a `review_remove` recommendation. This is intentionally not an
automatic deletion: temporary CDN, network, geo, and anti-bot failures must
not silently erase channels.

## Discovery and paid channels
The monitor does not scrape IPTV lists, guess stream URLs, bypass DRM, or
add third-party feeds. New channels require a source and redistribution
permission review before they are added. Paid channels should be represented
by the broadcaster/operator's official viewing page and a clear
subscription-required label, not unofficial stream URLs.

## Run locally
```sh
python -m unittest discover -s tests -v
python3 scripts/check_channels.py
```

Technical reachability does not certify playback quality or legal rights.
