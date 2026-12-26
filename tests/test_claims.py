"""Jede gemessene Zahl aus den Texten der Demo (README und App): neu gerechnet und als Text gesucht."""

from itertools import combinations
from pathlib import Path

import gcpp_solver as S
from gcpp_scenario import baue_strassennetz

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")
APP = (ROOT / "app.py").read_text(encoding="utf-8")

EXAKT = "Exakt (Minimum-Weight Matching)"
SUCHE = "Metaheuristik (Simulated Annealing)"


def _vergleich(groessen, seeds):
    """(Netze mit gleicher Leerfahrtenlänge, Netze, größter Mehrweg der Suche in Prozent)."""
    gleich, mehr = 0, []
    for n in groessen:
        for seed in seeds:
            netz = baue_strassennetz(n, 3, 0.2, seed)
            exakt = S.loese(netz, EXAKT, seed).leerfahrten
            suche = S.loese(netz, SUCHE, seed).leerfahrten
            gleich += suche - exakt <= 1e-6
            mehr.append(100 * (suche - exakt) / exakt)
    return int(gleich), len(mehr), max(mehr)


def test_metaheuristik_bei_kleinen_und_mittleren_netzen():
    gleich, netze, groesster = _vergleich((10, 20, 30, 40), range(75))
    # Windows: 295 Netze, bis 9,8 %; Linux (CI): 296 Netze, bis 6,2 %.
    assert netze == 300 and gleich >= 295 and groesster <= 10
    for text in (README, APP):
        assert "300 Netze) dieselbe Leerfahrtenlänge wie das exakte Verfahren in mindestens 295 Netzen, sonst bis 10 % mehr (beides je nach Rechner leicht verschieden)" in text


def test_metaheuristik_bei_grossen_netzen():
    gleich, netze, groesster = _vergleich((100, 150, 200), range(4))
    assert (gleich, netze, round(groesster)) == (2, 12, 23)
    for text in (README, APP):
        assert "12 Netze) in 2 Netzen, sonst bis 23 % mehr" in text


def _laenge(paare, wege):
    return sum(wege[p][0] for p in paare)


def _gierig_mit_strassenweg(knoten, wege):
    offen, paare = list(knoten), []
    while offen:
        a = offen.pop(0)
        b = min(offen, key=lambda c: wege[(a, c)][0])
        offen.remove(b)
        paare.append((a, b))
    return paare


def _kuerzestes_paar_zuerst(knoten, wege):
    offen, paare = set(knoten), []
    for _, a, b in sorted((wege[(a, b)][0], a, b) for a, b in combinations(knoten, 2)):
        if a in offen and b in offen:
            offen -= {a, b}
            paare.append((a, b))
    return paare


def test_ursachen_des_rueckstands_der_gierigen_paarung_bei_20_kreuzungen():
    laenger, strasse, luft, ohne_reihenfolge = 0, [], [], []
    for seed in range(100):
        netz = baue_strassennetz(20, 3, 0.2, seed)
        knoten = S._ungerade_knoten(S._pflicht_multigraph(netz))
        wege = S._kuerzeste_wege_zwischen(netz.zu_graph(), knoten)
        exakt = _laenge(S._paarung_exakt(knoten, wege), wege)
        gierig = _laenge(_gierig_mit_strassenweg(knoten, wege), wege)
        laenger += gierig > exakt + 1e-9
        strasse.append(100 * (gierig / exakt - 1))
        luft.append(100 * (_laenge(S._paarung_gierig(knoten, wege, netz), wege) / exakt - 1))
        ohne_reihenfolge.append(100 * (_laenge(_kuerzestes_paar_zuerst(knoten, wege), wege) / exakt - 1))
    assert (laenger, round(sum(strasse) / 100, 1), round(sum(luft) / 100, 1), round(sum(ohne_reihenfolge) / 100, 1)) == (73, 23.6, 37.7, 19.8)
    assert "in 73 von 100 Netzen länger als exakt; Mittel 23,6 % gegen 37,7 % mit Luftlinie, eine reihenfolgefreie Variante bleibt bei 19,8 %" in README
