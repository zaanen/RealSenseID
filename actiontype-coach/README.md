# ActionType Coach (AI)

Een tool om personen met behulp van AI te **typeren** volgens de gedachte achter
**ActionType** en **TotaalCoachen XL**. De tool neemt een korte vragenlijst af,
laat **Claude** de antwoorden analyseren en levert een persoonlijk profiel met
concreet coachadvies.

> ⚠️ **Belangrijk / disclaimer.** Dit is een *indicatieve* tool op basis van
> zelfrapportage. Een volwaardige ActionType-analyse gebeurt door een
> gecertificeerde coach met fysieke bewegingstesten. Gebruik de uitkomst als
> startpunt voor een gesprek, niet als diagnose of definitief oordeel over een
> persoon. Vraag altijd toestemming aan degene die je typeert en ga zorgvuldig
> om met de gegevens (AVG).

## Wat het doet

1. **Vragenlijst** – cognitieve voorkeuren (energie, informatie, beslissen,
   structuur) + bewegings-/lichaamsvoorkeuren (buig/strek, interne/externe focus).
2. **AI-analyse** – Claude synthetiseert de antwoorden tot een typecode,
   dimensiescores, sterke punten, valkuilen en coachadvies per gebied.
3. **Rapport** – een leesbaar Markdown-rapport dat je kunt opslaan of delen.

## Installatie

```bash
cd actiontype-coach
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # vul je ANTHROPIC_API_KEY in
```

Een API-sleutel haal je op via https://platform.claude.com.

## Gebruik

### Interactief (vraag voor vraag)

```bash
python -m actiontype_coach --naam "Jansen" --interactief
```

### Vanuit een antwoordenbestand

```bash
python -m actiontype_coach --naam "Jansen" --antwoorden voorbeeld_antwoorden.json
```

### Rapport opslaan

```bash
python -m actiontype_coach --antwoorden voorbeeld_antwoorden.json --uitvoer rapport.md
```

## Projectstructuur

```
actiontype-coach/
├── vragenlijst.json            # de vragenlijst (data-gedreven, makkelijk uit te breiden)
├── voorbeeld_antwoorden.json   # voorbeeldinvoer
├── actiontype_coach/
│   ├── modellen.py             # datamodellen (pydantic) voor het AI-profiel
│   ├── vragenlijst.py          # laden/afnemen + ruwe scores
│   ├── profiel.py              # AI-analyse via Claude
│   ├── rapport.py              # rapport-rendering
│   └── cli.py                  # command-line interface
└── tests/
```

## Model

Gebruikt standaard `claude-opus-4-8` met adaptive thinking. Aan te passen via
`--model`.

## Licentie

MIT – zie `LICENSE`.
