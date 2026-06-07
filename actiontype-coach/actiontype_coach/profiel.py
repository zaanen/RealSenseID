"""AI-analyse: laat Claude de antwoorden duiden tot een profiel."""

from __future__ import annotations

import json

import anthropic

from .modellen import Profiel
from .vragenlijst import Vragenlijst

STANDAARD_MODEL = "claude-opus-4-8"

SYSTEM_PROMPT = """\
Je bent een ervaren coach die werkt vanuit de gedachte achter ActionType en \
TotaalCoachen XL. Je combineert twee invalshoeken:

1. Cognitieve/persoonlijkheidsvoorkeuren (vergelijkbaar met MBTI): \
energierichting (introvert/extravert), informatieverwerking (concreet/conceptueel), \
beslissen (logica/gevoel) en structuur (plannend/flexibel).
2. Bewegings- en lichaamsvoorkeuren: buig- vs strekvoorkeur en interne vs externe \
aandachtsfocus. Deze bepalen hoe iemand het prettigst beweegt, leert en coaching ontvangt.

Je krijgt de ruwe scores en open antwoorden van een persoon. Maak hiervan een \
helder, respectvol en praktisch profiel:
- Schrijf in het Nederlands, in de je/jij-vorm, warm maar concreet.
- Vertaal de scores naar herkenbaar gedrag; plak geen labels zonder uitleg.
- Geef coachadvies dat past bij de voorkeuren (bv. iemand met externe focus coach \
je op het doel/resultaat, iemand met interne focus op techniek/lichaamsgevoel).
- Wees genuanceerd: voorkeuren zijn geen hokjes en geen waardeoordeel.
- Neem in 'disclaimer' op dat dit een indicatieve typering op basis van \
zelfrapportage is, geen diagnose, en dat een echte ActionType-meting met fysieke \
testen door een gecertificeerde coach hoort te gebeuren.
"""


def _gebruikersprompt(
    naam: str,
    ruwe_scores: dict[str, dict],
    open_antwoorden: dict[str, str],
) -> str:
    regels = [f"Persoon: {naam or 'onbekend'}", "", "Ruwe scores per dimensie:"]
    for dim in ruwe_scores.values():
        regels.append(
            f"- {dim['naam']}: voorkeur '{dim['voorkeur']}' "
            f"(t.o.v. '{dim['andere_pool']}'), sterkte {dim['sterkte']}/100"
        )
    regels.append("")
    regels.append("Open antwoorden:")
    for vraag, antwoord in open_antwoorden.items():
        regels.append(f"- {vraag}\n  {antwoord or '(geen antwoord)'}")
    regels.append("")
    regels.append(
        "Stel op basis hiervan het profiel samen. Gebruik de sterktes om te bepalen "
        "hoe uitgesproken je een voorkeur beschrijft."
    )
    return "\n".join(regels)


def genereer_profiel(
    naam: str,
    antwoorden: dict[str, object],
    vragenlijst: Vragenlijst,
    model: str = STANDAARD_MODEL,
    client: anthropic.Anthropic | None = None,
) -> Profiel:
    """Roep Claude aan en geef een gevalideerd Profiel terug.

    Vereist dat ANTHROPIC_API_KEY in de omgeving staat (of een meegegeven client).
    """
    client = client or anthropic.Anthropic()

    ruwe_scores = vragenlijst.ruwe_scores(antwoorden)
    open_antwoorden = vragenlijst.open_antwoorden(antwoorden)
    prompt = _gebruikersprompt(naam, ruwe_scores, open_antwoorden)

    response = client.messages.parse(
        model=model,
        max_tokens=16000,
        thinking={"type": "adaptive"},
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}],
        output_format=Profiel,
    )

    if response.parsed_output is None:
        reden = getattr(response, "stop_reason", "onbekend")
        raise RuntimeError(
            f"Kon geen gestructureerd profiel genereren (stop_reason={reden}). "
            "Probeer het opnieuw of controleer je invoer."
        )
    return response.parsed_output


def profiel_naar_dict(profiel: Profiel) -> dict:
    """Handig voor opslag/serialisatie."""
    return json.loads(profiel.model_dump_json())
