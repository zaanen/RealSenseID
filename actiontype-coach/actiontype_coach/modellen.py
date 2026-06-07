"""Datamodellen voor het AI-profiel.

Deze pydantic-modellen vormen het schema dat aan Claude wordt meegegeven via
structured outputs, zodat het antwoord altijd een voorspelbare structuur heeft.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class DimensieScore(BaseModel):
    """Score van de persoon op een enkele dimensie."""

    dimensie: str = Field(description="Naam van de dimensie, bv. 'Energierichting'.")
    voorkeur: str = Field(description="De pool waar de voorkeur naar uitgaat, bv. 'Extravert'.")
    sterkte: int = Field(description="Hoe uitgesproken de voorkeur is, 0-100.")
    toelichting: str = Field(description="Korte uitleg van wat dit voor deze persoon betekent.")


class CoachAdvies(BaseModel):
    """Concreet coachadvies voor een specifiek gebied."""

    gebied: str = Field(description="Gebied, bv. 'Training', 'Communicatie', 'Omgaan met druk'.")
    advies: str = Field(description="Concreet, toepasbaar advies voor dit gebied.")


class Profiel(BaseModel):
    """Het volledige getypeerde profiel van een persoon."""

    typecode: str = Field(description="Korte typecode/label dat het profiel samenvat.")
    samenvatting: str = Field(description="Bondige samenvatting van het type in 3-5 zinnen.")
    dimensies: list[DimensieScore] = Field(description="Score per dimensie.")
    sterke_punten: list[str] = Field(description="Belangrijkste sterke punten.")
    valkuilen: list[str] = Field(description="Belangrijkste valkuilen/aandachtspunten.")
    coachadviezen: list[CoachAdvies] = Field(description="Coachadvies per gebied.")
    disclaimer: str = Field(description="Korte nuancering: dit is indicatief, geen diagnose.")
