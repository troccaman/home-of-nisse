# Home of Nisse

Ett enkelt webbprojekt byggt med Python och Flask. Projektet består av flera webbsidor och är skapat som ett mindre utbildningsprojekt för att öva på webbutveckling med Python.

Webbplatsen innehåller bland annat en startsida, en om-sida och en kontaktsida. Projektet hämtar också information från externa källor, till exempel röda dagar, händelser från Polisen och elpriser. Informationen visas sedan på webbplatsen med hjälp av Flask, HTML och templates.

Syftet med projektet är att träna på att bygga en enkel webbapplikation, hantera routes, använda formulär, arbeta med externa API:er och presentera data på en webbsida.

## Funktioner

- Startsida
- Om-sida
- Kontaktsida
- 404-sida
- Sök röda dagar via API
- Visa polisens händelser i Stockholms län via RSS
- Visa elpriser för valt datum och elområde via API

## Installation

Installera moduler:

```bash
pip install -r requirements.txt
```

## Kör programmet

Starta Flask-appen från projektets huvudmapp.

### PowerShell / Windows

```powershell
.\venv\Scripts\activate
python application/app.py
```

### Linux / macOS

```bash
source venv/bin/activate
python3 application/app.py
```

Öppna sedan sidan i webbläsaren:

```text
http://127.0.0.1:5000
```

## Moduler

Projektet använder främst:

```text
Flask
requests
pandas
lxml
```

Om tester ska köras används även:

```text
pytest
```