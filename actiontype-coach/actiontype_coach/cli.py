"""Command-line interface voor de ActionType Coach."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

from .profiel import STANDAARD_MODEL, genereer_profiel
from .rapport import naar_markdown
from .vragenlijst import DEFAULT_VRAGENLIJST, Vragenlijst


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        prog="actiontype_coach",
        description="Typeer een persoon met behulp van AI (ActionType-gedachte).",
    )
    p.add_argument("--naam", default="", help="Naam/label van de persoon (optioneel).")
    bron = p.add_mutually_exclusive_group()
    bron.add_argument(
        "--interactief", action="store_true",
        help="Neem de vragenlijst vraag-voor-vraag af.",
    )
    bron.add_argument(
        "--antwoorden", type=Path,
        help="Pad naar een JSON-bestand met antwoorden (id -> waarde).",
    )
    p.add_argument(
        "--vragenlijst", type=Path, default=DEFAULT_VRAGENLIJST,
        help="Pad naar een aangepaste vragenlijst-definitie.",
    )
    p.add_argument("--model", default=STANDAARD_MODEL, help="Claude-model.")
    p.add_argument(
        "--uitvoer", type=Path,
        help="Sla het rapport op in dit bestand (Markdown). Anders naar scherm.",
    )
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    load_dotenv()
    args = _parse_args(argv)

    vragenlijst = Vragenlijst.laden(args.vragenlijst)

    # 1. Antwoorden verkrijgen
    if args.antwoorden:
        antwoorden = json.loads(args.antwoorden.read_text(encoding="utf-8"))
    elif args.interactief:
        antwoorden = vragenlijst.afnemen_interactief()
    else:
        print(
            "Geef --interactief of --antwoorden <bestand> op. "
            "Zie --help voor details.",
            file=sys.stderr,
        )
        return 2

    # 2. Valideren
    problemen = vragenlijst.valideren(antwoorden)
    if problemen:
        print("De antwoorden zijn niet geldig:", file=sys.stderr)
        for prob in problemen:
            print(f"  - {prob}", file=sys.stderr)
        return 2

    # 3. API-sleutel controleren
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print(
            "ANTHROPIC_API_KEY ontbreekt. Zet hem in je omgeving of in een .env-bestand "
            "(zie .env.example).",
            file=sys.stderr,
        )
        return 1

    # 4. AI-analyse
    print("Bezig met AI-analyse...", file=sys.stderr)
    try:
        profiel = genereer_profiel(
            naam=args.naam,
            antwoorden=antwoorden,
            vragenlijst=vragenlijst,
            model=args.model,
        )
    except Exception as exc:  # noqa: BLE001 - nette CLI-foutmelding
        print(f"Fout tijdens AI-analyse: {exc}", file=sys.stderr)
        return 1

    # 5. Rapport
    markdown = naar_markdown(profiel, naam=args.naam)
    if args.uitvoer:
        args.uitvoer.write_text(markdown, encoding="utf-8")
        print(f"Rapport opgeslagen: {args.uitvoer}", file=sys.stderr)
    else:
        print(markdown)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
