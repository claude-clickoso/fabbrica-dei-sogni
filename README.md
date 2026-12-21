# La Fabbrica dei Sogni – Il Natale di Marsala 2026

Generatori dei materiali grafici per «La Fabbrica dei Sogni», il Natale di Marsala
(dall'8 dicembre 2026 al 6 gennaio 2027), un'iniziativa del Comune di Marsala.

Tutti i materiali sono composti in Python a partire dagli stessi dati del programma
(`src/cartello.py`), così una modifica ai testi si propaga a cartello, carosello e locandine.

| Uscita | Script | Formato |
| --- | --- | --- |
| Cartello di affissione | `src/build_cartello.py` | PDF esecutivo 145×96 cm + 0,5 cm di abbondanza, CMYK FOGRA39, OutputIntent PDF/X |
| Carosello social | `src/social.py` | 11 PNG 1080×1350 (4:5), RGB |
| Locandina promozionale apertura 8 dicembre | `src/opening.py` | PNG 1080×1920 (9:16) per WhatsApp e Stato |
| Marsala C'è 18 dicembre (L'Albero dei Sogni + programma dal 20/12) e 23 dicembre (Capodanno con Mario Venuti + programma dal 23/12) | `src/marsala_ce.py` | PDF 220×140 mm + 3 mm di abbondanza, CMYK FOGRA39 |

## Requisiti

- Python 3.9 o successivo
- `pip install -r requirements.txt`
- Per il cartello: profilo colore Coated FOGRA39 (su macOS con Adobe:
  `/Library/Application Support/Adobe/Color/Profiles/Recommended/CoatedFOGRA39.icc`)

## Uso

Da dentro `src/`:

```bash
python3 build_cartello.py ../out/Cartello.pdf   # esecutivo di stampa
python3 verify.py ../out/Cartello.pdf           # controlla TrimBox, OutputIntent, maschere e colori
python3 social.py ../out/social                 # carosello
python3 opening.py ../out/apertura.png          # locandina dell'apertura
python3 marsala_ce.py 23dic <cartella materiale> ../out/marsala_ce.pdf   # pagina Marsala C'è, uscita 18dic | 23dic (locandina e loghi del cliente non sono nel repo)
```

Le risorse grafiche vengono lette da `assets/`; per usarne altre impostare `FDS_ASSETS=/percorso/assets`.

## Dove si cambiano i testi

In `src/cartello.py`:

- `REGNI`: i Regni della Fabbrica (luogo e descrizione)
- `PALCO`, `PALCO_NOTE`: il Palco dei Sogni
- `TEATRI`: i Teatri del Natale
- `TUTTI`: tutti i giorni dalle 17 alle 20
- `CANTIERE`: il Cantiere dei Sogni
- `WEEKEND`: le Meraviglie
- `CONTRADE`: fuori dal centro, nelle contrade

La locandina dell'apertura ha i suoi testi in cima a `src/opening.py`.
Il programma della pagina Marsala C'è è in `DAYS_*`, `VISITARE_*` e `PRESEPI_*` (una serie per uscita, elenco in `USCITE`) dentro `src/marsala_ce.py`, preso dal sito.

## Risorse (`assets/`)

- `font/`: Antonio (Google Fonts, SIL Open Font License 1.1)
- `sfondo_cmyk.jpg`, `med/`, `declinazioni.pdf`, `banner_79x300.pdf`: grafica del progetto
  (sfondo, medaglioni dei Regni, logo, QR code e stemma), estratte dall'esecutivo originale
  con `src/extract_assets.py`

```bash
python3 extract_assets.py <esecutivo_originale.pdf> ../assets
```

## Note tecniche

- Le maschere di trasparenza (SMask) delle immagini devono essere `/DeviceGray`, senza `DecodeParms`:
  altrimenti Acrobat, Anteprima e i RIP non mostrano le immagini. Ci pensa `fix_smask.py`, chiamato da `build_cartello.py`.
- Alcuni moduli (`compose2`, `island`, `monuments`, `streets`, `stylize`, `vec`, `village`) vengono dal
  progetto della mappa dei Regni, poi abbandonato. Restano perché `render.py` li importa.
