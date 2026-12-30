# KRASNAL TV Android

Native Android application project for phones and Android TV devices.

## Prototype 0.1.0
- Native Android screen, not a browser wrapper.
- Reads the project's public M3U playlist.
- Searchable channel list with category metadata.
- HLS playback through AndroidX Media3.
- Local M3U cache: refreshed after 6 hours; saved list remains available offline.
- EPG XML cache: refreshed after 12 hours.

This first prototype caches the catalogue and EPG file only. It does not cache live HLS segments yet, because stale live segments can delay playback or break live timelines. Playback depends on the stream provider, network, DRM and regional restrictions.

## Build APK
Open GitHub Actions and run the workflow named Build KRASNAL TV Android. Download the krasnal-tv-debug-apk artifact after a successful run. This is a debug build for testing, not a signed Play Store release.

Playlist: https://raw.githubusercontent.com/wisniewskik752-commits/Krasnal-tv/main/krasnal-tv.m3u
EPG: https://epg.ovh/pl.xml
