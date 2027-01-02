import unittest

from scripts.check_channels import parse, _is_hls, _first_hls_reference, check


class PlaylistParsingTests(unittest.TestCase):
    def test_parse_name_and_group(self):
        rows = parse('#EXTINF:-1 group-title="Regionalne",TV Test\nhttps://example.org/live.m3u8\n')
        self.assertEqual(rows[0]["name"], "TV Test")
        self.assertEqual(rows[0]["group"], "Regionalne")

    def test_parse_strips_trailing_attributes(self):
        rows = parse('#EXTINF:-1,Test\nhttps://example.org/live.m3u8 url-tvg="https://epg.example/pl.xml"\n')
        self.assertEqual(rows[0]["url"], "https://example.org/live.m3u8")

    def test_unverified_entries_are_not_probed(self):
        row = {"name": "Test", "group": "Do weryfikacji", "url": "https://example.org/live.m3u8"}
        result = check(row)
        self.assertEqual(result["status"], "not_tested")
        self.assertFalse(result["checked"])


class HlsHelpersTests(unittest.TestCase):
    def test_detect_hls_manifest(self):
        self.assertTrue(_is_hls(b"#EXTM3U\n#EXT-X-VERSION:3\n"))
        self.assertFalse(_is_hls(b"<html>not a stream</html>"))

    def test_find_variant_playlist(self):
        body = b"#EXTM3U\n#EXT-X-STREAM-INF:BANDWIDTH=800000\nlow/index.m3u8\n"
        self.assertEqual(_first_hls_reference(body, "https://example.org/master.m3u8"),
                         ("https://example.org/low/index.m3u8", "playlist"))

    def test_find_first_segment(self):
        body = b"#EXTM3U\n#EXTINF:5,\nseg-1.ts\n"
        self.assertEqual(_first_hls_reference(body, "https://example.org/live/index.m3u8"),
                         ("https://example.org/live/seg-1.ts", "segment"))


if __name__ == "__main__":
    unittest.main()
