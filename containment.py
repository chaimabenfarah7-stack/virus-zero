"""Application des décisions de confinement."""


def appliquer(decision, reseau, journal):
    machine = reseau.machines[decision.machine]
    avant = machine.description()
    if decision.action == "isoler":
        change = machine.isoler()
    else:
        change = machine.restaurer()
    cause = f"décision : {decision.action}"
    if not change:
        cause += " (sans effet)"
    journal.ajouter(decision.instant, machine.nom, avant, machine.description(), cause)
