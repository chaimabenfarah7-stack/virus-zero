"""Une machine fictive du parc (aucune action sur de vraies machines)."""
from dataclasses import dataclass, field
from enum import Enum


class Etat(Enum):
    SAINE = "saine"
    INFECTEE = "infectée"


def fichiers_par_defaut():
    # Fichiers factices : un nom et un état, rien n'existe sur le disque.
    return {"rapport.docx": "sain", "base.db": "sain"}


@dataclass
class Machine:
    nom: str
    etat: Etat = Etat.SAINE
    isolee: bool = False
    deja_touchee: bool = False
    fichiers: dict = field(default_factory=fichiers_par_defaut)

    def infecter(self):
        """Infecte la machine. Renvoie True si son état a changé."""
        if self.isolee or self.etat == Etat.INFECTEE:
            return False
        self.etat = Etat.INFECTEE
        self.deja_touchee = True
        for nom in self.fichiers:
            self.fichiers[nom] = "altéré"
        return True

    def isoler(self):
        if self.isolee:
            return False
        self.isolee = True
        return True

    def restaurer(self):
        """Nettoie et reconnecte une machine isolée."""
        if not self.isolee:
            return False
        self.isolee = False
        self.etat = Etat.SAINE
        for nom in self.fichiers:
            self.fichiers[nom] = "sain"
        return True

    def description(self):
        return f"{self.etat.value}, {'isolée' if self.isolee else 'connectée'}"
