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

## Uruchomienie

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e ".[dev]"
.venv/bin/cybertrener --front 0 --side 1
.venv/bin/python -m pytest
```

Zakończenie: klawisz `q` w oknie podglądu. Progi faz są wartościami roboczymi.

## Narzędzia

Przy tworzeniu kodu i dokumentacji korzystamy z asystenta AI (Claude).
