"""Laden en afnemen van de vragenlijst, plus berekening van ruwe scores.

De ruwe scores zijn een transparante, deterministische voorberekening. De
uiteindelijke duiding doet de AI (zie profiel.py) - de ruwe scores worden als
hulpcontext meegegeven.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_VRAGENLIJST = Path(__file__).resolve().parent.parent / "vragenlijst.json"


@dataclass
class Vragenlijst:
    """In-memory representatie van de vragenlijst-definitie."""

    titel: str
    schaal_min: int
    schaal_max: int
    schaal_labels: dict[str, str]
    dimensies: dict[str, dict]
    vragen: list[dict]
    open_vragen: list[dict] = field(default_factory=list)

    @classmethod
    def laden(cls, pad: str | Path = DEFAULT_VRAGENLIJST) -> "Vragenlijst":
        data = json.loads(Path(pad).read_text(encoding="utf-8"))
        return cls(
            titel=data["titel"],
            schaal_min=data["schaal_min"],
            schaal_max=data["schaal_max"],
            schaal_labels=data["schaal_labels"],
            dimensies=data["dimensies"],
            vragen=data["vragen"],
            open_vragen=data.get("open_vragen", []),
        )

    # -- afnemen --------------------------------------------------------------

    def vraag_ids(self) -> list[str]:
        return [v["id"] for v in self.vragen]

    def afnemen_interactief(self, invoer=input, uitvoer=print) -> dict[str, object]:
        """Neem de vragenlijst vraag-voor-vraag af via stdin/stdout."""
        antwoorden: dict[str, object] = {}
        uitvoer(f"\n{self.titel}")
        uitvoer(
            f"Beantwoord elke stelling op een schaal van {self.schaal_min} "
            f"({self.schaal_labels[str(self.schaal_min)]}) t/m "
            f"{self.schaal_max} ({self.schaal_labels[str(self.schaal_max)]}).\n"
        )
        for vraag in self.vragen:
            antwoorden[vraag["id"]] = self._vraag_likert(vraag, invoer, uitvoer)
        for vraag in self.open_vragen:
            uitvoer(f"\n{vraag['tekst']}")
            antwoorden[vraag["id"]] = invoer("> ").strip()
        return antwoorden

    def _vraag_likert(self, vraag: dict, invoer, uitvoer) -> int:
        while True:
            uitvoer(f"\n[{vraag['id']}] {vraag['tekst']}")
            ruw = invoer(f"({self.schaal_min}-{self.schaal_max}) > ").strip()
            try:
                waarde = int(ruw)
            except ValueError:
                uitvoer("  Geef een getal op.")
                continue
            if self.schaal_min <= waarde <= self.schaal_max:
                return waarde
            uitvoer(f"  Kies een waarde tussen {self.schaal_min} en {self.schaal_max}.")

    # -- validatie ------------------------------------------------------------

    def valideren(self, antwoorden: dict[str, object]) -> list[str]:
        """Geef een lijst met problemen terug (leeg = geldig)."""
        problemen: list[str] = []
        for vraag in self.vragen:
            vid = vraag["id"]
            if vid not in antwoorden:
                problemen.append(f"Antwoord ontbreekt voor {vid}.")
                continue
            try:
                waarde = int(antwoorden[vid])
            except (TypeError, ValueError):
                problemen.append(f"Antwoord voor {vid} is geen getal.")
                continue
            if not self.schaal_min <= waarde <= self.schaal_max:
                problemen.append(
                    f"Antwoord voor {vid} ({waarde}) valt buiten "
                    f"{self.schaal_min}-{self.schaal_max}."
                )
        return problemen

    # -- scoring --------------------------------------------------------------

    def ruwe_scores(self, antwoorden: dict[str, object]) -> dict[str, dict]:
        """Bereken per dimensie de voorkeur en sterkte uit de likert-antwoorden.

        Per vraag wordt de instemming (1..max) genormaliseerd naar 0..1 in de
        richting van de aangegeven pool. Het gemiddelde bepaalt de voorkeur.
        """
        bereik = self.schaal_max - self.schaal_min
        verzameld: dict[str, list[float]] = {dim: [] for dim in self.dimensies}

        for vraag in self.vragen:
            vid = vraag["id"]
            if vid not in antwoorden:
                continue
            waarde = int(antwoorden[vid])
            richting_b = (waarde - self.schaal_min) / bereik  # 0..1 richting pool_b
            if vraag["naar_pool"] == "a":
                richting_b = 1.0 - richting_b
            verzameld[vraag["dimensie"]].append(richting_b)

        resultaat: dict[str, dict] = {}
        for dim, waarden in verzameld.items():
            info = self.dimensies[dim]
            if not waarden:
                continue
            gem_b = sum(waarden) / len(waarden)  # 0..1 richting pool_b
            naar_b = gem_b >= 0.5
            sterkte = round(abs(gem_b - 0.5) * 2 * 100)
            resultaat[dim] = {
                "naam": info["naam"],
                "voorkeur": info["pool_b"] if naar_b else info["pool_a"],
                "andere_pool": info["pool_a"] if naar_b else info["pool_b"],
                "sterkte": sterkte,
            }
        return resultaat

    def open_antwoorden(self, antwoorden: dict[str, object]) -> dict[str, str]:
        return {
            v["tekst"]: str(antwoorden.get(v["id"], "")).strip()
            for v in self.open_vragen
        }
