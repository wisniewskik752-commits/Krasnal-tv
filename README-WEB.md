# KRASNAL TV WEB

Lekki odtwarzacz webowy korzystający z publicznej playlisty M3U projektu KRASNAL TV.

## Uruchomienie lokalne
Otwórz stronę przez serwer HTTP/HTTPS. Bezpośrednie otwarcie pliku `index.html` może ograniczać pobieranie playlisty i instalację PWA.

## Publikacja przez GitHub Pages
1. Otwórz repozytorium **Settings → Pages**.
2. W sekcji **Build and deployment** wybierz **Deploy from a branch**.
3. Wybierz branch **main** i folder **/(root)**, następnie **Save**.
4. Po zakończeniu publikacji strona będzie dostępna pod adresem GitHub Pages repozytorium.

## Funkcje
- pobieranie playlisty M3U z repozytorium,
- wyszukiwanie i filtrowanie kategorii oraz dynamiczny katalog polskich kanałów z metadanych IPTV-ORG (również nazwy kanałów premium, jeśli są w katalogu),
- pozycje katalogowe prowadzą do oficjalnych stron nadawców, a nie do prywatnych adresów płatnych transmisji,
- bufor HLS w hls.js: cel 60 s, limit maksymalny 120 s, pamięć bufora do 96 MB oraz automatyczne ponawianie i naprawa błędów,
- odtwarzanie HLS przez hls.js, jeśli źródło pozwala na odtwarzanie w przeglądarce,
- import lokalnego pliku M3U,
- lokalna kontrola składni adresów i powtórzonych nazw,
- manifest i service worker dla instalacji jako PWA.

## Ograniczenia
- Przeglądarka może zablokować źródło przez CORS, DRM, geoblokadę lub wymagane nagłówki.
- Kontrola lokalna nie potwierdza, że stream działa, ani że jego publiczna redystrybucja jest dozwolona.
- Automatyczne pobieranie i indeksowanie kolejnych katalogów wymaga backendu lub źródeł z odpowiednim CORS. Nie należy traktować przypadkowych list M3U jako dowodu praw do retransmisji.
- Niektóre kanały mogą nie mieć danych EPG albo zgodnego identyfikatora XMLTV.

## Automatyczny raport statusu kanałów
- Repozytorium → **Actions** → **KRASNAL TV channel status** → **Run workflow** uruchamia pierwszy test ręcznie.
- Potem raport odświeża się automatycznie co 6 godzin.
- Wynik trafia do `catalog-status.json`; strona pobiera go po kliknięciu **Sprawdź status kanałów**.
- Test wykonuje wyłącznie żądanie HTTP HEAD (a przy wybranych odpowiedziach odmownych pojedyncze GET z zakresem 1 bajtu). Nie pobiera całych transmisji.
- Kanały z grupy `Do weryfikacji` są pomijane i oznaczone jako `NIE TESTOWANO`.
- ONLINE oznacza tylko odpowiedź serwera HTTP. Nie potwierdza obrazu, dźwięku, płynności, zgodności HLS ani prawa do retransmisji.
