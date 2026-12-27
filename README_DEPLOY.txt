BRICKFORGE 0.9.1 – SAMMLUNGSFIX

Was neu ist:
- Fehler beim Hinzufügen zur Sammlung behoben: Sets werden jetzt angezeigt und lokal gespeichert
- Sammlung zeigt Setanzahl und Setkarten; Sets können entfernt und für das Teilelager ausgewählt werden
- Set-Suche direkt über den Rebrickable-Katalog
- Setbilder, Namen, Setnummern, Jahr und Teileanzahl aus den Katalogdaten
- echte Set-Inventare mit Teilnamen, Farben, Mengen und verfügbaren Teilebildern
- Teile aus mehreren Sets werden nach Teil + Farbe zusammengezählt
- Sammlung und einfacher Editor-Entwurf werden lokal im Browser gespeichert
- API-Key bleibt serverseitig und wird nicht in den Browser ausgeliefert

WICHTIG – API-Key einrichten:
1. In Rebrickable einen neuen API-Key erzeugen, falls der bisherige Key in einer URL geteilt wurde.
2. In Render den BrickForge-Webservice öffnen.
3. Unter Environment eine Variable hinzufügen:
   Name: REBRICKABLE_API_KEY
   Value: DEIN_NEUER_API_KEY
4. Speichern und den Service neu deployen lassen.

Der Key gehört NICHT in index.html, GitHub-Dateien oder öffentliche URLs.

Technik:
- Render startet server.py.
- server.py leitet Set-Suche und Inventar-Anfragen an Rebrickable weiter.
- Der Key wird ausschließlich als Authorization-Header serverseitig verwendet.
- Rebrickable begrenzt die Anfragerate. Bei mehreren Sets wartet BrickForge zwischen den Inventar-Anfragen.

Grenzen dieses Entwicklungsstands:
- Die Sammlung und der Editor speichern lokal in diesem Browser, noch nicht in einem Cloud-Konto.
- Der 3D-Editor enthält weiterhin einfache Platzhalterformen und ist KEIN vollständiges LDraw/BrickLink-Studio-CAD.
- Vorschau und Bauplan sind weiterhin Konzeptfunktionen, keine geprüfte, teilgenaue Bauanleitung.
