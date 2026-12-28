"""Le parc de machines, représenté par un graphe."""
import networkx as nx

from machine import Machine


class Reseau:
    def __init__(self, noms, liens):
        self.graphe = nx.Graph()
        self.graphe.add_nodes_from(noms)
        for a, b in liens:
            if a not in self.graphe or b not in self.graphe:
                raise ValueError(f"Lien vers une machine inconnue : {a} - {b}")
            self.graphe.add_edge(a, b)
        self.machines = {nom: Machine(nom) for nom in noms}

    def voisins(self, nom):
        # Ordre trié : même parcours à chaque exécution.
        return sorted(self.graphe.neighbors(nom))
