# KRASNAL TV Android

Natywna aplikacja Android dla telefonów i urządzeń Android TV. To nie jest strona WWW opakowana w WebView.

## Co zawiera prototyp

- odtwarzacz HLS oparty na AndroidX Media3,
- pobieranie playlisty M3U z repozytorium,
- wyszukiwanie kanałów,
- pamięć podręczna playlisty na wypadek braku internetu,
- pobieranie i lokalna pamięć podręczna pliku XMLTV EPG.

## Jak pobrać APK na telefonie

1. Otwórz zakładkę **Actions** w repozytorium.
2. Wybierz **Build KRASNAL TV Android**.
3. Uruchom **Run workflow** albo otwórz najnowszy przebieg uruchomiony po zmianie kodu.
4. Poczekaj, aż wszystkie kroki zakończą się statusem **Success**.
5. W sekcji **Artifacts** pobierz **KRASNAL-TV-APK** i rozpakuj ZIP.
6. Zainstaluj plik `app-debug.apk` na telefonie.

Gotowy plik APK jest też dołączany do wersji beta w zakładce **Releases**. Link do pobrania pojawi się dopiero po udanym buildzie.

## Budowanie

Projekt używa Android Gradle Plugin 8.7.3, Gradle 8.9 i JDK 17. Workflow konfiguruje te wersje automatycznie i uruchamia `gradle clean assembleDebug`.

## Ważne

To testowa kompilacja debug, nie podpisane wydanie do Google Play. Odtwarzanie kanałów zależy od dostępności i zgodności źródeł. Aplikacja nie omija DRM, geoblokad ani ograniczeń dostawców.
