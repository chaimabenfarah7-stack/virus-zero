"""Statistiques d'une simulation terminée et comparaison de deux décisions."""


def postes_touches(sim):
    return sorted(n for n, m in sim.reseau.machines.items() if m.deja_touchee)


def disponibilite(sim):
    """Pourcentage des pas de temps où le service prioritaire a fonctionné."""
    historique = sim.service_historique
    if not historique:
        return 0.0
    return 100 * sum(historique) / len(historique)


def resume(sim):
    return {
        "postes_touches": len(postes_touches(sim)),
        "disponibilite": disponibilite(sim),
    }


def meilleure(sim_a, sim_b):
    """'A', 'B' ou 'égalité' : le service d'abord, puis les postes touchés."""
    def score(sim):
        return (disponibilite(sim), -len(postes_touches(sim)))

    if score(sim_a) == score(sim_b):
        return "égalité"
    return "A" if score(sim_a) > score(sim_b) else "B"


def premiere_divergence(sim_a, sim_b):
    """Premier événement différent entre les deux journaux, ou None."""
    a = sim_a.journal.evenements
    b = sim_b.journal.evenements
    for i in range(max(len(a), len(b))):
        ev_a = a[i] if i < len(a) else None
        ev_b = b[i] if i < len(b) else None
        if ev_a != ev_b:
            return ev_a, ev_b
    return None
