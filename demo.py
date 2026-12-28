"""Comparaison des deux scénarios dans le terminal : python demo.py"""
from pathlib import Path

import export
import metrics
from scenarios import charger
from simulation import Simulation

RACINE = Path(__file__).parent


def lancer(fichier):
    scenario = charger(RACINE / "data" / fichier)
    sim = Simulation(scenario).executer()
    export.enregistrer(sim.journal, RACINE / "exports" / fichier.replace(".json", ".csv"))
    print(f"{scenario.nom} : {metrics.resume(sim)}")
    return sim


a = lancer("scenario1_sans_confinement.json")
b = lancer("scenario2_isolation.json")
print("Meilleure décision :", metrics.meilleure(a, b))
ev_a, ev_b = metrics.premiere_divergence(a, b)
print("Première divergence :")
print("  A :", ev_a)
print("  B :", ev_b)
