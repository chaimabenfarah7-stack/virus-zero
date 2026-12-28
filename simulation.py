"""Moteur de simulation à temps discret."""
import hashlib

import containment
from logger import Journal
from network import Reseau


def tirage(graine, instant, source, cible):
    """Nombre entre 0 et 1 qui ne dépend que de ces quatre valeurs.

    Une décision de confinement ne décale donc pas les autres tirages.
    """
    texte = f"{graine}|{instant}|{source}|{cible}".encode("utf-8")
    valeur = int.from_bytes(hashlib.sha256(texte).digest()[:8], "big")
    return valeur / 2**64


class Simulation:
    def __init__(self, scenario, decisions=None):
        self.scenario = scenario
        # decisions=None : celles du scénario ; [] : aucun confinement.
        self.decisions = scenario.decisions if decisions is None else decisions
        self.reseau = Reseau(scenario.machines, scenario.liens)
        self.journal = Journal()
        self.instant = 0
        self.service_historique = []  # un booléen par pas de temps
        self._blocages_notes = set()
        self._infecter(scenario.poste_initial, "poste initial du scénario")

    def _infecter(self, nom, cause):
        machine = self.reseau.machines[nom]
        avant = machine.description()
        if machine.infecter():
            self.journal.ajouter(self.instant, nom, avant, machine.description(), cause)

    def service_disponible(self):
        machine = self.reseau.machines[self.scenario.poste_service]
        return not machine.isolee and machine.etat.value == "saine"

    def terminee(self):
        return self.instant >= self.scenario.duree

    def avancer(self):
        """Décisions de l'instant courant, puis un pas de propagation."""
        if self.terminee():
            return
        for decision in self.decisions:
            if decision.instant == self.instant:
                containment.appliquer(decision, self.reseau, self.journal)

        machines = self.reseau.machines
        # Liste figée : une machine infectée à ce pas ne propage qu'au suivant.
        sources = [n for n, m in machines.items() if m.etat.value == "infectée"]
        self.instant += 1
        for source in sources:
            for cible in self.reseau.voisins(source):
                if machines[cible].etat.value == "infectée":
                    continue
                essai = tirage(self.scenario.graine, self.instant, source, cible)
                if essai >= self.scenario.probabilite:
                    continue
                if machines[source].isolee or machines[cible].isolee:
                    self._noter_blocage(source, cible)
                else:
                    self._infecter(cible, f"propagation depuis {source}")
        self.service_historique.append(self.service_disponible())

    def _noter_blocage(self, source, cible):
        if (source, cible) in self._blocages_notes:
            return
        self._blocages_notes.add((source, cible))
        etat = self.reseau.machines[cible].description()
        self.journal.ajouter(self.instant, cible, etat, etat,
                             f"propagation depuis {source} bloquée par isolation")

    def executer(self):
        while not self.terminee():
            self.avancer()
        return self
