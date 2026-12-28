"""Interface de Virus Zéro : streamlit run main.py"""
import json
from pathlib import Path

import networkx as nx
import plotly.graph_objects as go
import streamlit as st
from pyvis.network import Network

import export
import metrics
from scenarios import Decision, depuis_dict
from simulation import Simulation

DATA = Path(__file__).parent / "data"

st.set_page_config(page_title="Virus Zéro", layout="wide")


def dessiner(sim):
    """Graphe : rouge = infectée, gris = isolée, vert = saine, étoile = service."""
    graphe = sim.reseau.graphe
    positions = nx.spring_layout(graphe, seed=1)  # dessin stable entre deux pas
    reseau = Network(height="430px", width="100%", cdn_resources="in_line")
    for nom, machine in sim.reseau.machines.items():
        couleur = "#2e9e5b"
        if machine.etat.value == "infectée":
            couleur = "#d64545"
        if machine.isolee:
            couleur = "#8a8f98"
        x, y = positions[nom]
        fichiers = ", ".join(f"{f} : {e}" for f, e in machine.fichiers.items())
        reseau.add_node(
            nom, label=nom, color=couleur, x=float(x) * 350, y=float(y) * 220,
            shape="star" if nom == sim.scenario.poste_service else "dot",
            title=f"{machine.description()} | {fichiers}",
        )
    for a, b in graphe.edges():
        coupe = sim.reseau.machines[a].isolee or sim.reseau.machines[b].isolee
        reseau.add_edge(a, b, dashes=coupe)
    reseau.toggle_physics(False)
    st.iframe(reseau.generate_html(), height=450)


def lignes_journal(journal):
    return [vars(e) for e in journal.evenements]


def charger_scenario(donnees):
    scenario = depuis_dict(donnees)
    st.session_state.scenario = scenario
    st.session_state.sim = Simulation(scenario, [])
    st.session_state.strategies = {
        "Sans confinement": [],
        "Décisions du fichier": list(scenario.decisions),
    }


if "scenario" not in st.session_state:
    charger_scenario(json.loads(
        (DATA / "scenario2_isolation.json").read_text(encoding="utf-8")))

st.title("🦠 Virus Zéro")
st.caption("Simulation pédagogique : machines et fichiers entièrement fictifs.")
onglet_scenario, onglet_sim, onglet_comp, onglet_journal = st.tabs(
    ["Scénario", "Simulation", "Comparaison", "Journal et export"])

with onglet_scenario:
    fichier = st.selectbox("Scénario fourni", sorted(p.name for p in DATA.glob("*.json")))
    importe = st.file_uploader("Ou importer un graphe inédit (JSON)", type="json")
    try:
        texte = (importe.getvalue().decode("utf-8") if importe
                 else (DATA / fichier).read_text(encoding="utf-8"))
        donnees = json.loads(texte)
        c1, c2, c3 = st.columns(3)
        cle = importe.name if importe else fichier
        machines = donnees["machines"]
        donnees["graine"] = c1.number_input(
            "Graine", value=donnees["graine"], step=1, key=f"g{cle}")
        donnees["probabilite"] = c2.slider(
            "Probabilité de propagation", 0.0, 1.0, float(donnees["probabilite"]), key=f"p{cle}")
        donnees["duree"] = c3.number_input(
            "Durée (pas)", 1, 100, donnees["duree"], key=f"d{cle}")
        donnees["poste_initial"] = c1.selectbox(
            "Premier poste touché", machines,
            machines.index(donnees["poste_initial"]), key=f"i{cle}")
        donnees["poste_service"] = c2.selectbox(
            "Poste du service prioritaire", machines,
            machines.index(donnees["poste_service"]), key=f"s{cle}")
        if st.button("Charger ce scénario", type="primary"):
            charger_scenario(donnees)
            st.success("Scénario chargé.")
    except (ValueError, KeyError, TypeError) as erreur:
        st.error(f"Scénario invalide : {erreur}")

scenario = st.session_state.scenario

with onglet_sim:
    st.subheader(scenario.nom)
    # La place des commandes est avant les indicateurs, pour les mettre à jour.
    sim = st.session_state.sim
    c1, c2, c3 = st.columns(3)
    machine = c1.selectbox("Machine", scenario.machines)
    if c2.button("Isoler", disabled=sim.terminee()):
        sim.decisions.append(Decision(sim.instant, "isoler", machine))
    if c3.button("Restaurer", disabled=sim.terminee()):
        sim.decisions.append(Decision(sim.instant, "restaurer", machine))

    c1, c2, c3 = st.columns(3)
    if c1.button("Avancer d'un pas", type="primary", disabled=sim.terminee()):
        sim.avancer()
    if c2.button("Aller à la fin", disabled=sim.terminee()):
        sim.executer()
    if c3.button("Recommencer"):
        sim = st.session_state.sim = Simulation(scenario, [])

    attente = [f"{d.action} {d.machine}" for d in sim.decisions if d.instant == sim.instant]
    if attente and not sim.terminee():
        st.info("Appliqué au prochain pas : " + ", ".join(attente))

    c1, c2, c3 = st.columns(3)
    c1.metric("Instant", f"{sim.instant} / {scenario.duree}")
    c2.metric("Postes touchés", f"{len(metrics.postes_touches(sim))} / {len(scenario.machines)}")
    c3.metric("Service prioritaire", "disponible" if sim.service_disponible() else "indisponible")
    dessiner(sim)
    st.caption("Vert : saine · Rouge : infectée · Gris : isolée · Étoile : service prioritaire")

    nom_strategie = st.text_input("Nom de mes décisions", "Ma stratégie")
    if st.button("Enregistrer pour la comparaison"):
        st.session_state.strategies[nom_strategie] = list(sim.decisions)
        st.success(f"« {nom_strategie} » enregistrée.")

with onglet_comp:
    st.write("Les deux décisions sont rejouées avec le même graphe et la même graine.")
    strategies = st.session_state.strategies
    noms = list(strategies)
    c1, c2 = st.columns(2)
    nom_a = c1.selectbox("Décision A", noms, 0)
    nom_b = c2.selectbox("Décision B", noms, 1)
    sim_a = Simulation(scenario, strategies[nom_a]).executer()
    sim_b = Simulation(scenario, strategies[nom_b]).executer()
    for colonne, nom, s in ((c1, nom_a, sim_a), (c2, nom_b, sim_b)):
        colonne.metric("Postes touchés", len(metrics.postes_touches(s)))
        colonne.metric("Disponibilité du service", f"{metrics.disponibilite(s):.0f} %")

    gagnant = metrics.meilleure(sim_a, sim_b)
    if gagnant == "égalité":
        st.info("Égalité entre les deux décisions.")
    else:
        st.success(f"Meilleure décision : {nom_a if gagnant == 'A' else nom_b} "
                   "(service d'abord, puis postes touchés).")

    figure = go.Figure()
    for nom, s in ((f"A : {nom_a}", sim_a), (f"B : {nom_b}", sim_b)):
        figure.add_bar(name=nom, x=["Postes touchés (%)", "Disponibilité (%)"],
                       y=[100 * len(metrics.postes_touches(s)) / len(scenario.machines),
                          metrics.disponibilite(s)])
    st.plotly_chart(figure)

    divergence = metrics.premiere_divergence(sim_a, sim_b)
    if divergence:
        st.write("**Première divergence des journaux**")
        for lettre, evenement in zip("AB", divergence):
            st.write(f"{lettre} :", vars(evenement) if evenement else "aucun événement")

    st.subheader("Quel poste isoler ?")
    instant = st.number_input("Instant de l'isolation", 0, scenario.duree - 1, 0)
    intermediaire = nx.betweenness_centrality(sim_a.reseau.graphe)
    essais = []
    for nom in scenario.machines:
        s = Simulation(scenario, [Decision(instant, "isoler", nom)]).executer()
        essais.append({
            "Poste isolé": nom,
            "Disponibilité (%)": round(metrics.disponibilite(s)),
            "Postes touchés": len(metrics.postes_touches(s)),
            "Rôle intermédiaire (0 à 1)": round(intermediaire[nom], 2),
        })
    essais.sort(key=lambda e: (-e["Disponibilité (%)"], e["Postes touchés"]))
    st.dataframe(essais, hide_index=True)

with onglet_journal:
    choix = st.selectbox("Journal", ["Simulation en cours"] + list(st.session_state.strategies))
    journal = (st.session_state.sim.journal if choix == "Simulation en cours"
               else Simulation(scenario, st.session_state.strategies[choix]).executer().journal)
    st.dataframe(lignes_journal(journal), hide_index=True)
    c1, c2 = st.columns(2)
    c1.download_button("Télécharger en CSV", export.journal_csv(journal).encode("utf-8-sig"),
                       "journal.csv", "text/csv")
    c2.download_button("Télécharger en JSON", export.journal_json(journal),
                       "journal.json", "application/json")
