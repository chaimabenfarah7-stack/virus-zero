"""Journal des événements : qui, quand, quel changement et pourquoi."""
from dataclasses import dataclass


@dataclass
class Evenement:
    instant: int
    machine: str
    avant: str
    apres: str
    cause: str


class Journal:
    def __init__(self):
        self.evenements = []

    def ajouter(self, instant, machine, avant, apres, cause):
        self.evenements.append(Evenement(instant, machine, avant, apres, cause))
