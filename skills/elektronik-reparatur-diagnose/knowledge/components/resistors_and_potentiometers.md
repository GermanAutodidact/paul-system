---
id: comp_resistors_and_potentiometers
title: "Festwiderstände und Potentiometer"
category: components
component_family: "Passive Widerstandsbauelemente (Festwiderstände, Leistungswiderstände, Shunts, Potentiometer, Trimmer)"
status: verified
summary: "Systematische Bauteildiagnostik für Festwiderstände, Sicherheits- und Messwiderstände sowie Potentiometer inklusive In-Circuit-Grenzen, Fehlerbildern und Bewertung unter realer Last."
evidence_basis:
  - manufacturer_datasheet
  - manufacturer_application_note
  - physics_calculation
  - multiple_independent_sources
safety_level: mixed_signal
terminals:
  - "Anschluss A (Festwiderstand, unpolarisiert)"
  - "Anschluss B (Festwiderstand, unpolarisiert)"
  - "Endanschluss 1 / Anfang der Widerstandsbahn (Potentiometer)"
  - "Schleifer / Wiper (Potentiometer, typisch mittlerer Anschluss)"
  - "Endanschluss 2 / Ende der Widerstandsbahn (Potentiometer)"
typical_failure_modes:
  - "Hochohmige Wertedrift durch thermische Überlastung, Impulsbelastung oder Alterung"
  - "Vollständige Unterbrechung (Open Circuit), häufig als Folgeschaden eines nachgelagerten Kurzschlusses"
  - "Mechanischer Bruch, abgelöste SMD-Endkappen oder Riss in der Lötstelle"
  - "Kratzen, Kontaktunterbrechung oder erhöhter Übergangswiderstand am Potentiometer-Schleifer durch Verschleiß, Oxidation oder Verschmutzung"
  - "Spannungsdurchschlag oder Kriechstrom bei Hochvolt-Anlauf- und Entladewiderständen durch Feuchtigkeit, Staub oder überschrittene maximale Betriebsspannung"
in_circuit_test_limits: "Parallele Schaltungspfade, entladene Kondensatoren und leitende Halbleiterübergänge verfälschen In-Circuit-Widerstandsmessungen fast immer nach unten. Ein im eingebauten Zustand deutlich höherer Messwert als der Nennwert ist jedoch ein starkes Indiz für Drift oder Unterbrechung; eine verbindliche Bestätigung erfordert das elektrische Isolieren mindestens eines Anschlusses."
related_measurements:
  - measurement_resistance_incircuit_005
  - measurement_resistance_isolated_006
  - measurement_voltage_drop_003
  - measurement_dc_voltage_rail_001
  - measurement_dc_current_series_004
source_references:
  - SRC-STD-IEC61010-FLUKE
  - SRC-AN-TI-SBVA094
  - SRC-GH-EEVBLOG-WIKI
  - SRC-GH-DEADBOARD
  - SRC-GH-CIRCUITLENS
last_reviewed: "2026-11-19"
---

# Festwiderstände und Potentiometer

## 1. Funktion und physikalisches Prinzip

Festwiderstände begrenzen elektrische Ströme, erzeugen definierte Spannungsabfälle, bilden Spannungsteiler, legen Arbeitspunkte fest, entladen Kondensatoren oder dienen als präzise Strommess-Shunts. Physikalisch gilt im linearen Betrieb das Ohmsche Gesetz $U = R \cdot I$, während die in Wärme umgesetzte Verlustleistung durch

$$P = U \cdot I = I^2 \cdot R = \frac{U^2}{R}$$

bestimmt ist. In realen Schaltungen ist ein Widerstand nicht nur über seinen Nennwert $R$ charakterisiert, sondern auch über seine zulässige Verlustleistung, seine maximale Betriebsspannung, seine Impulsfestigkeit, seinen Temperaturkoeffizienten (TCR) und seine Bauart.

Potentiometer und Trimmer (Einstellregler) besitzen eine durchgehende Widerstandsbahn zwischen zwei Endanschlüssen sowie einen mechanisch beweglichen Schleifer (Wiper). Dadurch lassen sie sich als veränderlicher Spannungsteiler (3-Pol-Beschaltung) oder als variabler Vorwiderstand / Rheostat (2-Pol-Beschaltung, Schleifer ggf. mit einem Endanschluss verbunden) einsetzen.

## 2. Einsatzbereiche in realen Geräten

- **Spannungsteiler und Rückkopplung (Feedback):** Festlegung der Ausgangsspannung an Linear- und Schaltreglern, Messbereichsteiler in Multimetern, Referenzspannungsteiler in Sensorstufen.
- **Strombegrenzung und Arbeitspunkte:** LED-Vorwiderstände, Basis- und Gate-Vorwiderstände ($R_G$), Pull-up- und Pull-down-Widerstände an Mikrocontroller- und Logikleitungen.
- **Strommessung (Shunts):** Niederohmige, temperaturstabile Widerstände in Schaltnetzteilen (Source-Shunt für Strombegrenzung), Motorsteuerungen und Ladegeräten.
- **Schutz- und Sonderfunktionen:** Sicherungswiderstände (Fusible Resistors) in Netzeingängen, Anlauf- und Entladewiderstände (Bleeder) an Zwischenkreiskondensatoren, 0-Ohm-Brücken als Konfigurations- oder Trennstellen.
- **Potentiometer und Trimmer:** Sollwertgeber (Drehzahl, Lautstärke, Helligkeit, Temperatur), analoger Nullpunkt- oder Verstärkungsabgleich in älteren Messgeräten und Netzteilen.

## 3. Anschlüsse, Bauformen und Kennzeichnung

- **Festwiderstände (unpolarisiert):** Bedrahtete Bauformen (THT: Kohleschicht, Metallschicht, Metalloxid, Draht-/Zementwiderstände) sowie Oberflächenmontage (SMD: Dickschicht, Dünnschicht, Metallfolie, Baugrößen z. B. 0402, 0603, 0805, 1206, 2512).
- **Kennzeichnung:** Farbringe bei THT (4-, 5- oder 6-Ring-Code inklusive Toleranz und ggf. TCR), 3-/4-stellige Zifferncodes oder EIA-96-Codes bei SMD. Bei kleinen Bauformen (z. B. 0402 und kleiner) fehlt häufig jeder Aufdruck — hier sind Schaltplan, Stückliste oder Referenzplatine erforderlich.
- **4-Leiter-Präzisionsshunts:** Besitzen getrennte Stromanschlüsse (Force) und Spannungsabgriffe (Sense/Kelvin), damit Lötstellen- und Leiterbahnwiderstände die Strommessung nicht verfälschen (`SRC-AN-TI-SBVA094`).
- **Potentiometer / Trimmer:** Drei Anschlüsse (Bahnende 1, Schleifer, Bahnende 2). Die Kennlinie (linear `B`/`lin`, logarithmisch `A`/`log`) und der Gesamtwiderstand sind dem Gehäuseaufdruck oder dem konkreten Datenblatt zu entnehmen.

## 4. Elektrische Eigenschaften und Datenblattparameter

> [!IMPORTANT]
> Pauschale Grenzwerte für Toleranz, Leistung oder Spannungsfestigkeit existieren nicht. Jeder Prüfwert muss dem konkreten Bauteildatenblatt, dem Schaltplan oder dem Bauteilaufdruck entnommen und als **Datenblattwert** bzw. **schaltungsabhängiger Referenzwert** klassifiziert werden.

Relevante Parameter bei der Diagnose und Ersatzteilauswahl:

- **Nennwiderstand und Toleranz:** Typische Toleranzklassen reichen von sehr engen Präzisionstoleranzen (z. B. ±0,1 % in Mess- und Feedback-Kreisen) bis zu ±5 % bei einfachen Standardwiderständen — entscheidend ist die Angabe des konkreten Typs.
- **Nennleistung und thermisches Derating:** Die im Datenblatt angegebene Nennleistung gilt nur bis zu einer definierten Umgebungstemperatur (z. B. 70 °C laut jeweiligem Datenblatt); darüber muss die zulässige Leistung linear reduziert werden.
- **Maximale Betriebsspannung (Limiting Element Voltage):** Besonders bei hochohmigen Widerständen in Primärkreisen (Anlauf- und Entladewiderstände) begrenzt die zulässige Spannung — nicht die Verlustleistung — die Belastbarkeit. Deshalb werden oft mehrere Widerstände in Serie geschaltet.
- **Impulsfestigkeit und Sicherungscharakteristik:** Sicherungswiderstände (flammhemmend, definiertes Abschaltverhalten) dürfen niemals durch beliebige Standard-Metallschichtwiderstände ersetzt werden (Brand- und Sicherheitsrisiko).
- **Temperaturkoeffizient (TCR) und Langzeitstabilität:** Entscheidend in Brücken-, Mess- und Regelkreisen.
- **Kontaktwiderstandsschwankung (CRV) bei Potentiometern:** Maß für Schleifergeräusche und Übergangswiderstand unter Bewegung.

## 5. Typische Fehlerbilder und Ausfallmechanismen

1. **Hochohmige Wertedrift:** Kohleschicht-, Metalloxid- und hochohmige Dickschichtwiderstände (insbesondere Anlaufwiderstände an hohen Spannungen oder thermisch hoch belastete Leistungswiderstände) driften häufig zu deutlich höheren Werten, oft ohne äußerlich verbrannt auszusehen.
2. **Vollständige Unterbrechung (Open Circuit):** Tritt bei Überlastung, Impulsspitzen oder als **Folgeschaden** auf — beispielsweise brennt ein niederohmiger Source-Shunt oder Gate-Vorwiderstand oft erst durch, nachdem der zugehörige Leistungs-MOSFET kurzgeschlossen wurde.
3. **Mechanische Schäden und Lötstellenrisse:** Große SMD-Leistungswiderstände und schwere Zementwiderstände neigen bei Temperaturwechseln oder Platinendurchbiegung zu Rissen in den Lötstellen oder zur Ablösung der Endmetallisierung.
4. **Potentiometer-Schleiferfehler:** Abrieb der Kohle- oder Cermet-Bahn, Korrosion, Staub oder ausgetrocknetes Kontaktfett führen zu Aussetzern (kurzzeitig `OL`), springenden Messwerten, kratzenden Audiosignalen oder instabiler Regelung.
5. **Kriechstrom / Unterwanderung:** Verunreinigungen, Flussmittelreste oder Elektrolyt aus benachbarten defekten Kondensatoren bilden parallele Leitpfade unter hochohmigen SMD-Widerständen und verfälschen Spannungsteiler.

## 6. Geeignete Messverfahren

| Ziel der Prüfung | Messverfahren | Betriebszustand | Hinweis |
|---|---|---|---|
| Orientierende Prüfung in bestückter Schaltung | `measurement_resistance_incircuit_005` | Spannungsfrei & entladen | Immer in beiden Polaritäten messen; Parallelpfade berücksichtigen |
| Verbindliche Einzelbauteilprüfung | `measurement_resistance_isolated_006` | Spannungsfrei, mind. 1 Anschluss isoliert | Bei niederohmigen Widerständen/Shunts Leitungswiderstand per `REL` abziehen oder 4-Leiter-Messung nutzen |
| Prüfung unter realem Betriebsstrom (z. B. Shunt, Vorwiderstand) | `measurement_voltage_drop_003` | Eingeschaltet (Lastbetrieb) | Über $I = U / R$ lässt sich der reale Zweigstrom prüfen |
| Prüfung von Spannungsteilern und Potentiometer-Ausgang | `measurement_dc_voltage_rail_001` | Eingeschaltet | Prüft das reale Teilerverhältnis und deckt Schleiferaussetzer unter Betriebsspannung auf |
| Prüfung auf Stromaufnahme / Unterbrechung im Pfad | `measurement_dc_current_series_004` | Eingeschaltet (strombegrenzt) | Zeigt, ob überhaupt Strom über den Vorwiderstand oder Reglerpfad fließt |

### Spezifische Sicherheitsanforderungen

- Widerstands- und Durchgangsmessungen dürfen ausschließlich an spannungsfreien und sicher entladenen Schaltungen erfolgen (`SRC-STD-IEC61010-FLUKE`).
- An Entlade- und Anlaufwiderständen im Primärkreis von Schaltnetzteilen vorab zwingend Spannungsfreiheit des Zwischenkreises prüfen (`measurement_hv_discharge_verify_014`).
- Leistungswiderstände können im Betrieb sehr hohe Oberflächentemperaturen erreichen (Verbrennungsgefahr; niemals ungeschützt berühren).

### Prüfung von Potentiometern

1. **Gesamtbahn prüfen:** Widerstand zwischen den beiden Endanschlüssen (vorzugsweise isoliert) messen und mit dem Nennwert vergleichen.
2. **Schleiferverlauf prüfen:** Widerstand zwischen einem Endanschluss und dem Schleifer über den gesamten Dreh-/Schiebeweg langsam verstellen. Der Wert muss stetig und ohne Sprünge Richtung `OL` variieren.
3. **Prüfung im Betrieb (Spannungsteiler):** Gleichspannung am Schleifer gegen den Bezugspunkt während langsamer Betätigung messen (mit DMM-Bargraph oder Oszilloskop zur Erkennung kurzer Kontaktunterbrechungen).

## 7. Grenzen der Messverfahren

- **Parallele Schaltungspfade (In-Circuit):** Eine In-Circuit-Widerstandsmessung liefert niemals mehr als den Gesamtwiderstand der Parallelschaltung $R_\text{mess} \le R_\text{Bauteil}$. Ein zu niedriger Wert in der Schaltung beweist daher **keinen** Defekt des Widerstands.
- **Halbleiter-Einfluss durch DMM-Prüfspannung:** Öffnet die Prüfspannung des Multimeters einen parallelen PN-Übergang, ändert sich der Messwert beim Umpolen der Messspitzen.
- **Niederohm-Grenze (< 10 Ohm):** Messleitungs- und Kontaktwiderstände (oft mehrere hundert Milliohm) dominieren bei Shunts und 0-Ohm-Brücken die normale 2-Leiter-Messung. Hier sind Relativmessung (`REL`), 4-Leiter-Kelvin-Messung oder eine Spannungsabfallmessung unter definiertem Prüfstrom notwendig.
- **Hochohm-Grenze (> 1 MOhm):** Hautwiderstand bei Berührung der Messspitzen, Flussmittelreste oder Luftfeuchtigkeit verfälschen das Ergebnis nach unten.
- **Spannungs- und Temperaturabhängigkeit:** Ein Anlauf- oder Hochvoltwiderstand kann bei wenigen Volt DMM-Prüfspannung unauffällig wirken, unter hoher Betriebsspannung oder Erwärmung jedoch driften oder durchschlagen.

## 8. Interpretation möglicher Messergebnisse

| Beobachtetes Messergebnis | Fachliche Interpretation | Wirkung auf Hypothesenstatus |
|---|---|---|
| Isolierter Messwert innerhalb Bauteiltoleranz + DMM-Unsicherheit | Statischer Gleichstromwiderstand bei Raumtemperatur plausibel | Hypothese „Widerstandswert defekt“ wird `weakened` bzw. `contradicted` (dynamische/thermische Effekte ggf. separat prüfen) |
| In-Circuit-Wert deutlich **höher** als Nennwert (bei korrekter Kennzeichnung) | Sehr starkes Indiz für hochohmige Drift, Unterbrechung oder kalte Lötstelle, da Parallelpfade den Wert nicht erhöhen können | Hypothese „Widerstand hochohmig/offen“ wird `supported`; durch isolierte Messung bestätigen |
| In-Circuit-Wert deutlich **niedriger** als Nennwert | Kann normaler Parallelpfad sein (IC, Spule, anderer Widerstand) ODER Kurzschluss im Parallelzweig | `unresolved` — Bauteil erst einseitig isolieren, bevor Schlüsse gezogen werden |
| Isolierter Messwert `OL` oder stark erhöht | Bauteil unterbrochen oder thermisch/elektrisch geschädigt | Defekt des Widerstands `supported` (bestätigt); zwingend nachgelagerte Kurzschlussursache prüfen |
| Potentiometer springt beim Verstellen kurzzeitig auf `OL` oder schwankt sprunghaft | Verschmutzte/verschlissene Widerstandsbahn oder mangelnder Schleiferandruck | Hypothese „Schleiferfehler“ wird `supported` |

## 9. Typische Fehldiagnosen und Fallstricke

- **Vermeintlich „zu niedriger“ Widerstand im eingebauten Zustand:** Der häufigste Anfängerfehler bei In-Circuit-Messungen; Ursache sind fast immer parallele Widerstände, Induktivitäten oder Halbleiter.
- **Blinder Austausch eines durchgebrannten Widerstands:** Ein verbrannter Gate-, Shunt- oder Sicherungswiderstand ist sehr oft nur das Opfer eines kurzgeschlossenen Transistors, Gleichrichters oder Reglers. Ohne Ursachenklärung brennt das Ersatzteil beim ersten Einschalten sofort wieder durch.
- **Verwechslung von 0-Ohm-Brücken, Sicherungen und Induktivitäten:** Optisch ähnliche SMD-Bauteile haben völlig unterschiedliche Funktionen; Bauform, Bestückungsdruck (`R`, `F`, `L`, `FB`) und Schaltplan beachten.
- **Falsches Ersatzteil bei Sicherheits- oder Präzisionswiderständen:** Einsetzen eines Standardwiderstands anstelle eines Sicherungswiderstands oder eines ±5-%-Typs in einem ±0,1-%-Feedback-Teiler führt zu Sicherheitsrisiken oder Regelfehlern.
- **Übersehen von Schleiferaussetzern durch träge DMM-Anzeige:** Ein langsames Digitalmultimeter mittelt kurze Unterbrechungen beim Drehen eines Potentiometers weg; ein Oszilloskop oder schneller Bargraph deckt sie deutlich zuverlässiger auf.

## 10. Sinnvolle Folgemessungen

1. **Bei auffälligem In-Circuit-Wert:** Mindestens einen Anschluss des Widerstands auslöten und `measurement_resistance_isolated_006` durchführen; gleichzeitig die freien Leiterbahn-Pads auf Kurzschluss oder Leckpfade prüfen.
2. **Bei verbranntem oder unterbrochenem Widerstand:** Stromabwärts liegende Halbleiter, Kondensatoren und Versorgungsschienen spannungsfrei prüfen (`measurement_resistance_incircuit_005`, `measurement_diode_test_008`, `measurement_mosfet_static_011`), bevor Spannung angelegt wird.
3. **Bei Verdacht auf Feedback- oder Teilerfehler:** Im eingeschalteten Zustand Eingangs- und Ausgangsspannung des Spannungsteilers messen (`measurement_dc_voltage_rail_001`) und rechnerisch mit dem Teilerverhältnis vergleichen.
4. **Bei Verdacht auf thermische Drift oder Übergangswiderstand:** Spannungsabfall direkt über dem Widerstand unter realer Last messen (`measurement_voltage_drop_003`) und Bauteiltemperatur beobachten.

## 11. Statische Basisprüfung vs. Beurteilung unter realen Betriebsbedingungen

| Prüfebene | Was wird erfasst? | Was bleibt unerkannt? |
|---|---|---|
| **Statische Basisprüfung (DMM im Ohm-Bereich, Raumtemperatur)** | Gleichstromwiderstand bei sehr kleiner Prüfspannung und minimalem Prüfstrom; grobe Unterbrechungen und starke Wertedrift | Thermische Drift unter Verlustleistung, Spannungsdurchschlag bei Hochvolt-Widerständen, Aussetzer unter mechanischer/thermischer Ausdehnung, Impulsfestigkeit, parasitäre Induktivität (Drahtwiderstände bei HF) |
| **Beurteilung unter realen Betriebsbedingungen** | Tatsächlicher Spannungsabfall unter Nennstrom (`measurement_voltage_drop_003`), Stabilität des Spannungsteilers unter Betriebsspannung, thermisches Verhalten (Wärmebild/Temperaturmessung), stetiger Signalverlauf von Potentiometern im Betrieb (Oszilloskop) | Erfordert Kenntnis von Schaltungstopologie, zulässigem Laststrom und Sicherheitsgrenzen |

Eine bestandene Ohm-Messung bei Raumtemperatur belegt lediglich, dass der Widerstand im kalten, nahezu stromlosen Zustand seinen Grundwert besitzt. Erst die Kombination aus isolierter Wertprüfung, Sichtprüfung (Verfärbung, Risse, Korrosion) und Bewertung unter realer elektrischer sowie thermischer Betriebsbelastung erlaubt eine vollständige Beurteilung.

## 12. Quellenbasis und Evidenzeinordnung

- **Primäre technische Grundlagen:** Physikalische Gesetze (`physics_calculation`), Hersteller-Applikationsschriften zu Kelvin-Sensing und Masseführung (`SRC-AN-TI-SBVA094`) sowie Sicherheitsnormen für Multimetermessungen (`SRC-STD-IEC61010-FLUKE`).
- **Diagnostische Methodik:** Trennung von In-Circuit-Beobachtung und isolierter Bestätigung (`SRC-GH-CIRCUITLENS`, `SRC-GH-DEADBOARD`, `SRC-GH-EEVBLOG-WIKI`).
- **Datenblattpflicht:** Nennwert, Toleranz, Bauform, Nennleistung, maximale Betriebsspannung und Sicherheitszulassung sind stets dem Datenblatt des tatsächlich verbauten Typs zu entnehmen.
