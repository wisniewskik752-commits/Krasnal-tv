# KRASNAL TV — aplikacja PWA

Lekka aplikacja webowa/PWA do odtwarzania legalnie udostępnionych źródeł M3U. Działa w przeglądarce na telefonie i komputerze.

## Funkcje wydania FINAL

- responsywny interfejs na telefon i komputer,
- wyszukiwanie nazw kanałów z obsługą polskich znaków i rankingiem wyników,
- podczas wyszukiwania wyświetlane są wyłącznie transmisje, które przejdą test odtwarzania w bieżącej sesji,
- testowanie do 12 pasujących źródeł, z limitem trzech testów jednocześnie,
- osobna zakładka „Działające”, ulubione i historia,
- odtwarzanie HLS przez hls.js z ponawianiem błędów i naprawą problemów mediów,
- profile buforowania: oszczędny, stabilny i większy,
- wybór jakości HLS, gdy źródło udostępnia warianty,
- pełny ekran, Picture-in-Picture (jeśli przeglądarka i źródło obsługują),
- import własnej playlisty M3U,
- przewodnik EPG XMLTV,
- instalacja jako PWA i podstawowa obsługa pamięci podręcznej,
- sterowanie klawiaturą: spacja odtwarzanie/pauza, F pełny ekran, strzałki przewijanie.

## Uruchomienie

Aplikacja produkcyjna: https://krasnal-tv.vercel.app

Można ją zainstalować z menu przeglądarki, jeśli przeglądarka udostępnia opcję instalacji aplikacji.

## Ważne ograniczenia

- Test działa po stronie przeglądarki. CORS, DRM, geoblokada, wymagane nagłówki lub ograniczenia autoplay mogą spowodować negatywny wynik mimo dostępności serwera.
- Status „działa” oznacza, że przeglądarka zdołała rozpocząć odtwarzanie podczas testu. Nie gwarantuje ciągłej dostępności.
- Bufor jest limitem docelowym, a nie gwarancją czasu bez przerw. Duży bufor zwiększa zużycie pamięci i może nie pomóc przy słabym źródle.
- Katalog IPTV-ORG dostarcza metadane kanałów, nie gwarantuje adresów transmisji. Pozycje bez streamu mogą prowadzić do oficjalnych stron nadawców.
- Nie dodawaj źródeł bez uprawnień. Aplikacja nie omija DRM, płatnych dostępów ani zabezpieczeń platform.

## PWA i pamięć podręczna

Service worker buforuje podstawowe pliki aplikacji. Playlisty i EPG są pobierane z sieci, aby nie utrwalać starych danych transmisji.


## Instalacja na Androidzie

1. Otwórz adres produkcyjny w Chrome.
2. Naciśnij przycisk „Zainstaluj aplikację” w nagłówku albo menu Chrome (⋮) → „Zainstaluj aplikację”.
3. Potwierdź instalację. KRASNAL TV uruchomi się z ikoną i w trybie standalone, bez zwykłego paska adresu.

To aplikacja PWA instalowana przez przeglądarkę, a nie osobny pakiet APK. Do instalacji wymagany jest HTTPS i zgodna przeglądarka.
