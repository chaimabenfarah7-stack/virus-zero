"""Chargement des scénarios depuis des fichiers JSON."""
import json
from dataclasses import dataclass, field

ACTIONS = ("isoler", "restaurer")


@dataclass
class Decision:
    instant: int
    action: str
    machine: str


@dataclass
class Scenario:
    nom: str
    machines: list
    liens: list
    poste_initial: str
    poste_service: str
    graine: int
    probabilite: float
    duree: int
    decisions: list = field(default_factory=list)


def valider(s):
    for nom in [s.poste_initial, s.poste_service] + [d.machine for d in s.decisions]:
        if nom not in s.machines:
            raise ValueError(f"Machine inconnue : {nom}")
    if not 0 <= s.probabilite <= 1:
        raise ValueError("La probabilité doit être entre 0 et 1")
    for d in s.decisions:
        if d.action not in ACTIONS:
            raise ValueError(f"Action inconnue : {d.action}")
        if not 0 <= d.instant < s.duree:
            raise ValueError(f"Instant hors simulation : {d.instant}")


def depuis_dict(donnees):
    donnees = dict(donnees)
    donnees["decisions"] = [Decision(**d) for d in donnees.get("decisions", [])]
    scenario = Scenario(**donnees)
    valider(scenario)
    return scenario


def charger(chemin):
    with open(chemin, encoding="utf-8") as f:
        return depuis_dict(json.load(f))
