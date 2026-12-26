# 🚜 Winterdienst-Tourenplanung

**[→ Demo live ausprobieren](https://sebastianhanisch-gcpp-demo.streamlit.app/)**

Interaktive Demo zum (verallgemeinerten) Chinesischen Postbotenproblem: Ein Räumfahrzeug muss in seinem Bezirk jede Straße mindestens einmal räumen — Hauptstraßen sogar zweimal pro Schicht. Gesucht ist die kürzeste geschlossene Rundtour, die das erfüllt.

## Worum geht's?

Logistik-Anwendung des Eulerpfad-Klassikers "Haus vom Nikolaus" (dort: jede Kante genau 1x) auf beliebige Pflicht-Häufigkeiten je Straße — in der Literatur das **Chinesische Postbotenproblem** (Chinese Postman Problem, auch Route Inspection Problem). Dieselbe Modellierung passt auf Straßenreinigung, Briefzustellung oder Zählerablesung — überall dort, wo ein Fahrzeug jede Kante eines Netzwerks bedienen muss, statt nur bestimmte Punkte anzufahren (der Unterschied zum klassischen Fahrzeugrouting in `vrp_demo`).

Kernthema der Demo: Anders als die meisten Tourenplanungsprobleme in diesem Portfolio (z. B. `vrp_demo`) ist dieses Problem — alle Straßen sind Pflicht — **polynomiell exakt lösbar** (Edmonds & Johnson 1973). Der Trick steckt allein darin, wie man die Kreuzungen mit ungerader Straßenanzahl paart, um das Netzwerk "eulersch" zu machen. Eine naive Paarung nach Luftlinie kann dabei deutlich schlechter sein als die mathematisch optimale Paarung — bei den zufällig gestreuten Straßennetzen dieser Demo tritt das schon bei kleinen bis mittleren Bezirksgrößen regelmäßig auf. Ursache sind die Luftlinie und die Reihenfolge der gierigen Regel (gierig mit Straßenweg ist bei 20 Kreuzungen noch in 73 von 100 Netzen länger als exakt; Mittel 23,6 % gegen 37,7 % mit Luftlinie, eine reihenfolgefreie Variante bleibt bei 19,8 %).

Schwesterdemo zu [arc-routing-demo](https://github.com/sebastian-hanisch/arc-routing-demo) (dasselbe Lösungsverfahren, aber mit festen, aus der Strukturoptimierungs-Linie übernommenen Netzen statt frei einstellbarer Problemgröße) und Gegenstück zu [vrp-demo](https://github.com/sebastian-hanisch/vrp-demo) im Sinne von Kantenrouting (jede Straße bedienen) vs. Knotenrouting (bestimmte Stopps anfahren).

## Methodik

- **Einstellbare Problemgröße** (wie in `vrp_demo`): Anzahl Kreuzungen, Netzdichte (Straßen je Kreuzung) und Anteil Hauptstraßen sind frei per Slider wählbar, das Straßennetz wird für jeden Zufalls-Seed neu erzeugt — keine festen, benannten Szenarien
- Straßennetz-Generator: zufällig gestreute Kreuzungen, verbunden mit ihren k nächsten Nachbarn (k-Nearest-Neighbor-Graph, dasselbe Erzeugungsprinzip wie das Hintergrundnetz in `vrp_demo`) — realistischer und variabler als ein starres Raster, insbesondere weil Luftlinien- und Netzwerkdistanz hier öfter auseinanderfallen
- Gemeinsames algorithmisches Gerüst (Edmonds & Johnson 1973) für alle drei Methoden: Pflicht-Multigraph aufbauen, Kreuzungen mit ungerader Straßenanzahl bestimmen, kürzeste Wege dazwischen berechnen, Paarung wählen, Eulerkreis (Hierholzer) extrahieren — die Methoden unterscheiden sich nur in der Paarungsstrategie
- Drei Lösungsverfahren: gierige Paarung nach Luftliniendistanz, exaktes Minimum-Weight Perfect Matching (`networkx.min_weight_matching` auf einem selbst aufgebauten, gewichtsrichtigen Hilfsgraphen — bewusst NICHT `networkx.eulerize()`, das nach Kantenanzahl statt echter Distanz paart), Metaheuristik (Simulated Annealing über den Paarungsraum, Iterationsbudget skaliert mit der Anzahl ungerader Kreuzungen)
- Brute-Force-Kreuzcheck in den Tests: die exakte Methode wird gegen die vollständige Enumeration aller perfekten Paarungen verifiziert
- PDF-Export, Permalink
- Mathematische Herleitung (inkl. Beweis der Optimalität über die Matching-Formulierung) im Expander „Mathematische Formulierung“

## Wie nah kommt die Metaheuristik heran?

Gemessen mit 3 Straßen je Kreuzung und 20 % Hauptstraßen: bei 10, 20, 30 und 40 Kreuzungen (Zufalls-Seeds 0 bis 74, 300 Netze) dieselbe Leerfahrtenlänge wie das exakte Verfahren in mindestens 295 Netzen, sonst bis 10 % mehr (beides je nach Rechner leicht verschieden); bei 100, 150 und 200 Kreuzungen (Zufalls-Seeds 0 bis 3, 12 Netze) in 2 Netzen, sonst bis 23 % mehr.
Nachgerechnet in `tests/test_claims.py`.

## Quellen

R. C. Larson, A. R. Odoni, *Urban Operations Research*, [Abschnitt 6.4.4, Algorithmus 6.5](https://web.mit.edu/urban_or_book/www/book/chapter6/6.4.4.html): ungerade Kreuzungen kürzestmöglich paaren, dann ein Eulerkreis. Das Buch stützt das auf die Matching-Theorie vor allem von J. Edmonds und verweist auf J. Edmonds, E. L. Johnson, *Matching, Euler tours and the Chinese postman*, Mathematical Programming 5 (1973), 88-124.

## Lokal ausführen

```bash
pip install -r requirements-dev.txt
streamlit run app.py
```

Tests: `pytest tests/ -v`

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zum Thema: [Tourenplanung optimieren](https://sebastianhanisch.net/tourenplanung-optimierung.html).
