# CLAUDE.md

Wskazówki dla Claude Code przy pracy w tym repozytorium.

## Co to jest

**Ważka** — PWA do codziennego zapisywania wagi ciała. Cała aplikacja to jeden plik
`index.html` (HTML+CSS+JS inline, zero zależności, działa z dwukliku). Użytkownik
waży się rano, wpisuje jedną liczbę; aplikacja liczy średnią 7-dniową, tempo (kg/tydz.,
regresja z 21 dni), serię dni i średnie tygodniowe.

## Architektura i konwencje

- **Stan:** localStorage, klucz `wazka_state` = `{ entries: { "RRRR-MM-DD": kg }, goal: number|null }`.
  Jeden wpis na dzień, nadpisywany. Daty zawsze **lokalne** (funkcje `keyOf`/`parseKey`) — nigdy `toISOString()`.
- **Sync:** prywatny GitHub Gist, plik `wazka-dane.json`, payload `{ ts, data }`.
  Klucze localStorage: `wazka_sync_token|gist|auto|ts|done`. Wzorzec przejęty z projektu Bankobranie,
  ale **pull SCALA wpisy per dzień** (suma dni z obu stron; konflikt dnia wygrywa strona z nowszym `ts`;
  po scaleniu różnica jest odsyłana pushem) — pełne nadpisanie LWW gubiło wpisy zrobione offline na
  drugim urządzeniu. Świadomy kompromis: usunięty wpis może „wrócić" po sync z urządzenia, które go ma.
  Dane z Gista i importu przechodzą przez wspólną bramę `cleanEntries()` (regex klucza + `parseW`) —
  to ochrona przed XSS przez `innerHTML` i przed korupcją stanu; nie wpuszczaj danych z zewnątrz inną drogą.
  Push używa `keepalive: true` i jest dopychany (`flushAutoPush`) przy `visibilitychange → hidden`.
  Żądania do `api.github.com` celowo NIE przechodzą przez service workera.
- **Offline:** `sw.js` — nawigacje network-first (fallback do cache), zasoby własne i czcionki
  Google cache-first. Przy każdej zmianie zasobów podbij `CACHE = "wazka-vN"`.
- **Design:** ciepły krem `#F5F0E6` + atrament `#213027` + mech `#3F6B4F` + morela `#CE6A45`
  (spadki = mech, wzrosty = morela). Fonty: Fraunces (display) + Instrument Sans (UI).
  Wykres to ręcznie składany SVG — bez bibliotek. Tak ma zostać: zero zależności.
- **Ikony:** generowane przez `python3 gen_icons.py` (Pillow). Po zmianie ikon przegeneruj wszystkie.
- Język UI: polski. Liczby w UI z przecinkiem dziesiętnym (`fmt`/`parseW` akceptuje oba separatory).

## Wdrożenie (GitHub Pages)

- Repo: **github.com/jarkol01/wazka** — PUBLICZNE (darmowy Pages). Adres: **https://jarkol01.github.io/wazka/**.
- Hosting: GitHub Pages, źródło: gałąź `main`, katalog `/`. Wszystkie ścieżki w aplikacji względne
  (`./sw.js`, `start_url: "."`) — muszą takie zostać, bo apka żyje w podkatalogu `/wazka/`.
- **Aktualizacja:** edytuj → `git add -A && git commit && git push` → Pages przebuduje się samo (~1–2 min).
  Przy zmianie `index.html`/zasobów podbij wersję cache w `sw.js`, inaczej telefony zobaczą starą wersję
  dopiero po dwóch otwarciach.
- `gh` i `git` zalogowane jako `jarkol01` (SSH).

## Testy ręczne (minimum po zmianach)

- `node --check sw.js` + kompilacja inline JS (`new Function`) — składnia.
- `python3 -m http.server` → smoke test w przeglądarce: zapis wagi, strzałki dat (wczoraj),
  wykres przy 0/1/2+ wpisach, eksport/import.
- Wahania dat: aplikacja otwarta przez północ — obsługa w `checkDayRollover()` (wołane z
  `visibilitychange`, `setInterval` co minutę i na początku `saveWeight`); flaga `inputDirty`
  chroni wpisaną, niezapisaną wagę przed nadpisaniem przy re-renderach.
