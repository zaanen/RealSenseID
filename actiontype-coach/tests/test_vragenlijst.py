"""Tests voor het laden, valideren en scoren van de vragenlijst.

Deze tests raken de AI niet aan (geen API-sleutel nodig).
"""

from pathlib import Path

import pytest

from actiontype_coach.vragenlijst import Vragenlijst

VRAGENLIJST = Path(__file__).resolve().parent.parent / "vragenlijst.json"
VOORBEELD = Path(__file__).resolve().parent.parent / "voorbeeld_antwoorden.json"


@pytest.fixture
def vl() -> Vragenlijst:
    return Vragenlijst.laden(VRAGENLIJST)


def test_laden(vl: Vragenlijst):
    assert vl.titel
    assert vl.vragen
    assert set(vl.dimensies) >= {"E_I", "S_N", "T_F", "J_P", "BUIG_STREK", "FOCUS"}


def test_valideren_voorbeeld(vl: Vragenlijst):
    import json

    antwoorden = json.loads(VOORBEELD.read_text(encoding="utf-8"))
    assert vl.valideren(antwoorden) == []


def test_valideren_ontbrekend(vl: Vragenlijst):
    problemen = vl.valideren({})
    assert problemen  # ontbrekende antwoorden worden gemeld


def test_valideren_buiten_bereik(vl: Vragenlijst):
    antwoorden = {v["id"]: 3 for v in vl.vragen}
    antwoorden["EI1"] = 99
    problemen = vl.valideren(antwoorden)
    assert any("EI1" in p for p in problemen)


def test_scores_extreem_pool_b(vl: Vragenlijst):
    # Alles op max -> elke vraag wijst maximaal naar zijn 'naar_pool'.
    antwoorden = {v["id"]: vl.schaal_max for v in vl.vragen}
    scores = vl.ruwe_scores(antwoorden)
    # Voor E_I wijst de meerderheid van de stellingen naar pool_b (Extravert).
    assert scores["E_I"]["voorkeur"] == "Extravert"
    assert scores["E_I"]["sterkte"] > 0


def test_scores_neutraal(vl: Vragenlijst):
    antwoorden = {v["id"]: 3 for v in vl.vragen}  # midden
    scores = vl.ruwe_scores(antwoorden)
    for dim in scores.values():
        assert dim["sterkte"] == 0


def test_open_antwoorden(vl: Vragenlijst):
    import json

    antwoorden = json.loads(VOORBEELD.read_text(encoding="utf-8"))
    open_a = vl.open_antwoorden(antwoorden)
    assert len(open_a) == len(vl.open_vragen)
    assert all(isinstance(v, str) for v in open_a.values())
