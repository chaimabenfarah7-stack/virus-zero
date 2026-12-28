# Virus Zéro (P2) : simulation d'une épidémie informatique

Application interactive qui simule un incident viral dans un parc de machines
**fictives** et compare plusieurs décisions de confinement. Aucune machine réelle,
aucun fichier réel et aucun réseau réel ne sont touchés.

## Installation (Windows)

Prérequis : Python 3.10 ou plus, en 64 bits.

```bash
py -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Sous Linux ou macOS : `python3 -m venv .venv` puis `source .venv/bin/activate`.

## Lancement

```bash
streamlit run main.py
```

L'application s'ouvre sur http://localhost:8501.

## Tests

```bash
python -m pytest -q
```

## Reproduire la démonstration

```bash
python demo.py
```

| Scénario (graine 42) | Postes touchés | Disponibilité du service |
|---|---|---|
| Sans confinement | 8 sur 8 | 40 % |
| Isolation de PC4 à t = 1 | 3 sur 8 | 100 % |

Les journaux sont écrits dans `exports/`.

## Exemple de test : graphe A - B - C

A est infecté au départ, B porte le service prioritaire (`data/cas_abc.json`).

| Décision à t = 0 | Postes touchés | Disponibilité du service |
|---|---|---|
| Isoler A | 1 | 100 % |
| Isoler B | 1 | 0 % |

Le nombre de postes touchés ne suffit pas pour choisir : isoler B coupe le
service prioritaire.

## Règles de la simulation

- Le temps avance par pas. Les décisions de l'instant t s'appliquent avant la propagation.
- Un poste infecté contamine chaque voisin avec une probabilité p.
- Une infection ne progresse que d'un lien par pas.
- Isoler un poste coupe ses liens et interrompt son service.
- Restaurer un poste isolé le nettoie, rétablit ses fichiers fictifs et le reconnecte.
- Un poste est « touché » s'il a été infecté au moins une fois.
- Le service est disponible si son poste n'est ni infecté ni isolé.
- La disponibilité est le pourcentage de pas pendant lesquels le service fonctionne.
- La meilleure décision maximise la disponibilité, puis minimise les postes touchés.

## Reproductibilité

Chaque tirage est calculé à partir de la graine, de l'instant, de la source et de
la cible (SHA-256). Deux exécutions identiques donnent le même journal, et une
décision de confinement ne décale pas les autres tirages.

## Organisation du code

| Fichier | Rôle |
|---|---|
| `main.py` | Interface Streamlit |
| `simulation.py` | Moteur et tirages reproductibles |
| `machine.py` | État d'une machine et de ses fichiers fictifs |
| `network.py` | Graphe des machines (NetworkX) |
| `containment.py` | Isolation et restauration |
| `logger.py` | Journal des événements |
| `metrics.py` | Statistiques, comparaison, divergence |
| `export.py` | Export CSV et JSON |
| `scenarios.py` | Chargement et validation des scénarios |
| `demo.py` | Comparaison dans le terminal |
| `data/` | Scénarios JSON |
| `tests/` | Tests unitaires |

## Format d'un scénario

```json
{
  "nom": "Exemple",
  "machines": ["A", "B", "C"],
  "liens": [["A", "B"], ["B", "C"]],
  "poste_initial": "A",
  "poste_service": "B",
  "graine": 42,
  "probabilite": 1.0,
  "duree": 5,
  "decisions": [{"instant": 0, "action": "isoler", "machine": "A"}]
}
```

## Limites

- Modèle simplifié : une seule probabilité pour tous les liens.
- L'isolation et la restauration sont immédiates.
- Un poste restauré peut être réinfecté par un voisin.

## Aide extérieure

Une IA (Claude, d'Anthropic) a été utilisée pour l'architecture, le code, les
tests, la documentation et la préparation de la présentation.
