from pathlib import Path

import export
import metrics
from scenarios import Decision, charger
from simulation import Simulation

CAS = Path(__file__).parent.parent / "data" / "cas_abc.json"


def lancer(machine):
    return Simulation(charger(CAS), [Decision(0, "isoler", machine)]).executer()


def test_le_service_passe_avant_le_nombre_de_postes():
    a, b = lancer("A"), lancer("B")
    assert metrics.resume(a) == {"postes_touches": 1, "disponibilite": 100.0}
    assert metrics.resume(b) == {"postes_touches": 1, "disponibilite": 0.0}
    assert metrics.meilleure(a, b) == "A"


def test_divergence():
    ev_a, ev_b = metrics.premiere_divergence(lancer("A"), lancer("B"))
    assert ev_a.machine == "A" and ev_b.machine == "B"


def test_export():
    journal = lancer("A").journal
    lignes = export.journal_csv(journal).splitlines()
    assert lignes[0] == "instant;machine;avant;apres;cause"
    assert len(lignes) == len(journal.evenements) + 1
