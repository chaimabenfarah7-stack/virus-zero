from pathlib import Path

from scenarios import Decision, charger
from simulation import Simulation

DATA = Path(__file__).parent.parent / "data"


def scenario(nom):
    return charger(DATA / nom)


def lancer(nom, decisions=None):
    return Simulation(scenario(nom), decisions).executer()


def touchees(sim):
    return [n for n, m in sim.reseau.machines.items() if m.deja_touchee]


def test_propagation_un_pas_a_la_fois():
    sim = Simulation(scenario("cas_abc.json"), [])
    sim.avancer()
    assert touchees(sim) == ["A", "B"]
    sim.avancer()
    assert touchees(sim) == ["A", "B", "C"]


def test_isoler_A_garde_le_service():
    sim = lancer("cas_abc.json", [Decision(0, "isoler", "A")])
    assert touchees(sim) == ["A"]
    assert all(sim.service_historique)


def test_isoler_B_coupe_le_service():
    sim = lancer("cas_abc.json", [Decision(0, "isoler", "B")])
    assert touchees(sim) == ["A"]
    assert not any(sim.service_historique)


def test_restauration():
    decisions = [Decision(0, "isoler", "A"), Decision(1, "restaurer", "A")]
    sim = lancer("cas_abc.json", decisions)
    a = sim.reseau.machines["A"]
    assert a.etat.value == "saine" and not a.isolee and a.deja_touchee
    assert set(a.fichiers.values()) == {"sain"}


def test_reproductibilite():
    nom = "scenario1_sans_confinement.json"
    assert lancer(nom).journal.evenements == lancer(nom).journal.evenements


def test_journal_explique_la_divergence():
    sim = lancer("scenario2_isolation.json")
    causes = [e.cause for e in sim.journal.evenements]
    assert "décision : isoler" in causes
    assert any("bloquée" in c for c in causes)
