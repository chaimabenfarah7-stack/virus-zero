from pathlib import Path

from streamlit.testing.v1 import AppTest

APPLI = str(Path(__file__).parent.parent / "main.py")


def bouton(appli, texte):
    return next(b for b in appli.button if b.label == texte)


def test_interface_demarre_et_avance():
    appli = AppTest.from_file(APPLI, default_timeout=30).run()
    assert not appli.exception
    bouton(appli, "Avancer d'un pas").click().run()
    assert not appli.exception
    assert appli.session_state["sim"].instant == 1
