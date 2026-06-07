"""Render een Profiel naar een leesbaar Markdown-rapport."""

from __future__ import annotations

from datetime import date

from .modellen import Profiel


def _balk(sterkte: int, breedte: int = 20) -> str:
    gevuld = round(sterkte / 100 * breedte)
    return "█" * gevuld + "░" * (breedte - gevuld)


def naar_markdown(profiel: Profiel, naam: str = "") -> str:
    kop = f"# ActionType-profiel{f' - {naam}' if naam else ''}"
    regels: list[str] = [
        kop,
        "",
        f"_Gegenereerd op {date.today().isoformat()}_",
        "",
        f"## Type: {profiel.typecode}",
        "",
        profiel.samenvatting,
        "",
        "## Dimensies",
        "",
    ]
    for dim in profiel.dimensies:
        regels.append(f"**{dim.dimensie} - {dim.voorkeur}** ({dim.sterkte}/100)")
        regels.append("")
        regels.append(f"`{_balk(dim.sterkte)}`")
        regels.append("")
        regels.append(dim.toelichting)
        regels.append("")

    regels.append("## Sterke punten")
    regels.append("")
    regels.extend(f"- {punt}" for punt in profiel.sterke_punten)
    regels.append("")

    regels.append("## Valkuilen / aandachtspunten")
    regels.append("")
    regels.extend(f"- {punt}" for punt in profiel.valkuilen)
    regels.append("")

    regels.append("## Coachadvies")
    regels.append("")
    for advies in profiel.coachadviezen:
        regels.append(f"### {advies.gebied}")
        regels.append("")
        regels.append(advies.advies)
        regels.append("")

    regels.append("---")
    regels.append("")
    regels.append(f"> {profiel.disclaimer}")
    regels.append("")
    return "\n".join(regels)
