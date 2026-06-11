# Ważka 🜻 — dziennik wagi

Najprostszy możliwy dziennik wagi jako PWA: otwierasz, wpisujesz jedną liczbę, gotowe.
Trend, średnie tygodniowe i tempo zmian rysują się same.

**Aplikacja:** https://jarkol01.github.io/wazka/

## Filozofia

- **Zero liczenia kalorii, zero formularzy** — jedna liczba dziennie, wpis zajmuje 5 sekund.
- **Patrzymy na średnią 7-dniową, nie na pojedyncze pomiary** — dzienne wahania wody to szum.
- Działa **offline** (service worker), instaluje się na telefonie jak normalna aplikacja.

## Jak zainstalować na telefonie

1. Otwórz adres aplikacji w przeglądarce telefonu.
2. **iPhone (Safari):** Udostępnij → „Dodaj do ekranu początkowego".
   **Android (Chrome):** menu ⋮ → „Dodaj do ekranu głównego" / „Zainstaluj aplikację".

## Dane

- Wpisy trzymane są **lokalnie w przeglądarce** (localStorage), klucz `wazka_state`.
- Opcjonalna synchronizacja między urządzeniami przez **prywatny GitHub Gist**
  (token z zakresem `gist`, wklejany raz na urządzenie — patrz zakładka „Więcej").
- Eksport/import JSON i eksport CSV w zakładce „Więcej".

## Struktura

```
index.html        # cała aplikacja (HTML+CSS+JS inline, bez zależności)
sw.js             # service worker — offline
site.webmanifest  # manifest PWA
icon-*.png        # ikony (generowane przez gen_icons.py)
gen_icons.py      # generator ikon (Pillow)
```
