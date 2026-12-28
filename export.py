"""Export du journal en CSV (tableur) ou en JSON."""
import csv
import io
import json
from dataclasses import asdict
from pathlib import Path

COLONNES = ["instant", "machine", "avant", "apres", "cause"]


def journal_csv(journal):
    sortie = io.StringIO()
    # Point-virgule : ouverture directe dans un Excel en français.
    ecrivain = csv.DictWriter(sortie, fieldnames=COLONNES, delimiter=";", lineterminator="\n")
    ecrivain.writeheader()
    for evenement in journal.evenements:
        ecrivain.writerow(asdict(evenement))
    return sortie.getvalue()


def journal_json(journal):
    return json.dumps([asdict(e) for e in journal.evenements], ensure_ascii=False, indent=2)


def enregistrer(journal, chemin):
    chemin = Path(chemin)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    if chemin.suffix == ".json":
        chemin.write_text(journal_json(journal), encoding="utf-8")
    else:
        # utf-8-sig : les accents s'affichent correctement dans Excel.
        chemin.write_text(journal_csv(journal), encoding="utf-8-sig")
