# Cybertrener – asystent martwego ciągu (KCK)

Cel projektu: stacjonarny asystent, który z dwóch kamer (przód i bok) obserwuje martwy ciąg i
prowadzi ćwiczącego głosem oraz nakładką na obrazie.

## Stan: etap 1

- [x] struktura projektu i konfiguracja
- [x] odczyt dwóch kamer (indeks, URL, plik wideo)
- [x] estymacja pozy (MediaPipe) i szkielet na obrazie
- [x] kąt w biodrze, wygładzanie, fazy i licznik powtórzeń
- [ ] ocena techniki i korekty
- [ ] sterowanie i komunikaty głosowe
- [ ] interfejs sesji, podsumowanie, zapis historii
- [ ] kalibracja progów na nagraniach

## Uruchomienie demo

Demo pokazuje obraz z dwóch kamer, szkielet na obu widokach oraz licznik powtórzeń i fazę ruchu
liczone z widoku bocznego.

### Wymagania

- **Python 3.11 lub 3.12** (nowsze wersje nie zadziałają z użytym MediaPipe),
- dwie kamery: wbudowana, USB, telefon (np. iPhone przez Kamerę Continuity albo adres URL
  strumienia) lub dwa pliki wideo,
- na macOS zgoda na dostęp do kamery dla terminala.

### Instalacja (macOS / Linux)

```bash
git clone https://github.com/MikolajSzmigler/KCK---CyberLift.git
cd KCK---CyberLift
python3.12 -m venv .venv
.venv/bin/python -m pip install -e ".[dev]"
```

Na Windows zamiast `python3.12` użyj `py -3.12`, a zamiast `.venv/bin/` wpisuj `.venv\Scripts\`
(nie sprawdzaliśmy tego na Windows).

### Start

```bash
.venv/bin/cybertrener --front 0 --side 1
```

- `--front` i `--side` przyjmują numer kamery, adres URL albo ścieżkę do pliku wideo, np.
  `--front przod.mp4 --side bok.mp4`.
- Jeśli widoki są zamienione, zamień numery: `--front 1 --side 0`.
- Zakończenie: klawisz `q` w oknie podglądu.

### Ustawienie kamer

- boczna: z boku ćwiczącego, ok. 3 m, na wysokości bioder; musi widzieć bark, biodro i kolano,
- przednia: na wprost, ok. 3 m, na wysokości klatki piersiowej.

### Własna konfiguracja (opcjonalnie)

```bash
cp config/example.toml config/local.toml
```

W `config/local.toml` można na stałe wpisać numery kamer i obrót obrazu (`rotate = 90`, gdy obraz
z telefonu leży na boku). Plik wczytuje się sam, jeśli program jest uruchamiany z katalogu projektu.

### Testy

```bash
.venv/bin/python -m pytest
```

Progi faz są wartościami roboczymi. Stan prac i plan:
[prezentacja](docs/prezentacja-stan-prac.pdf).

## Narzędzia

Przy tworzeniu kodu i dokumentacji korzystamy z asystenta AI (Claude).
