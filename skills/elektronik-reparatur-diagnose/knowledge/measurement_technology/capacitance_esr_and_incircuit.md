---
id: meas_capacitance_esr_and_incircuit
title: "Kapazitäts- und ESR-Messung sowie systematische In-Circuit-Messstrategie an Schienen, Signalen und Halbleitern"
category: measurement_technology
status: verified
summary: "Messprinzipien und Fallstricke der Kapazitäts- und ESR-Messung, Praxisregeln für Messungen an Versorgungsschienen, Signalleitungen und Halbleitern in bestückten Schaltungen sowie Entscheidungskriterien für das Isolieren von Bauteilen."
evidence_basis:
  - physics_calculation
  - manufacturer_application_note
  - multiple_independent_sources
safety_level: general_safety
related_components:
  - comp_capacitors
  - comp_diodes_zener_schottky_rectifiers
  - comp_bjt_mosfet_igbt
  - comp_regulators_opamps_ics
  - comp_smps_and_power_stages
related_measurements:
  - measurement_capacitance_009
  - measurement_esr_010
  - measurement_resistance_incircuit_005
  - measurement_resistance_isolated_006
  - measurement_diode_test_008
  - measurement_mosfet_static_011
  - measurement_ripple_oscilloscope_012
  - measurement_hv_discharge_verify_014
related_architectures: []
source_references:
  - SRC-AN-ADI-AN1144
  - SRC-AN-MICROCHIP-AN27
  - SRC-AN-INFINEON-MOSFET
  - SRC-GH-EEVBLOG-WIKI
  - SRC-GH-CIRCUITLENS
  - SRC-STD-IEC61010-FLUKE
last_reviewed: "2026-11-19"
---

# Kapazitäts- und ESR-Messung sowie systematische In-Circuit-Messstrategie an Schienen, Signalen und Halbleitern

## 1. Kapazitätsmessung

Kanonisches Verfahren: [`measurement_capacitance_009`](../../diagnostics/measurement_procedures/procedures.yaml).

### 1.1 Sicherheitsvoraussetzung: Entladen und verifizieren
Vor **jeder** Kapazitäts- oder ESR-Messung muss die Schaltung spannungsfrei sein und der Kondensator kontrolliert entladen werden (bei Hochvolt-/Zwischenkreiskondensatoren über einen bemessenen Entladewiderstand, niemals durch harten Kurzschluss mit Werkzeug). Danach Restspannung im `V DC`-Modus auf 0 V verifizieren ([`measurement_hv_discharge_verify_014`](../../diagnostics/measurement_procedures/procedures.yaml)). Ein noch geladener Kondensator kann das Messgerät zerstören und Personenschäden verursachen (`SRC-STD-IEC61010-FLUKE`).

### 1.2 Was misst das Gerät?
- **DMM-Kapazitätsbereich:** Lädt den Kondensator typischerweise mit einem definierten Konstantstrom auf eine bestimmte Schwellspannung auf (oder misst Lade-/Entladezeitkonstanten) und berechnet daraus $C = \frac{I \cdot \Delta t}{\Delta U}$.
- **LCR-Meter:** Legt eine definierte Wechselspannung bestimmter Frequenz (z. B. 100 Hz, 120 Hz, 1 kHz oder 100 kHz) an und ermittelt Betrag und Phase des Wechselstroms, wodurch Kapazität $C$ sowie Verlustfaktor ($D$), Güte ($Q$) oder $\text{ESR}$ getrennt berechnet werden können.

### 1.3 Typische Fallstricke bei der Kapazitätsmessung
1. **In-Circuit fast immer unbrauchbar auf Versorgungsschienen:** Auf einer Versorgungsschiene liegen viele Entkoppel- und Siebkondensatoren parallel ($C_{\text{ges}} = \sum C_i$), ergänzt durch Halbleiter- und Widerstandspfade. Ein DMM zeigt dort nicht den Einzelkondensator, sondern die Summe aller Parallelkapazitäten – oder bricht mit Fehlmessung ab. **Konsequenz:** Für eine belastbare Kapazitätsmessung mindestens einen Anschluss des Kondensators auslöten!
2. **Leckstrom täuscht zu hohe Kapazität vor (`SRC-GH-EEVBLOG-WIKI`):** Bei der Ladezeitmessung eines DMM fließt ein Teil des Prüfstroms über den internen Leckwiderstand des defekten Kondensators ab. Das Aufladen dauert dadurch länger – das DMM interpretiert dies fälschlich als **extrem hohe Kapazität** oder `OL`!
3. **Kapazität allein genügt bei Elkos nicht:** Ein gealterter Elektrolytkondensator kann bei niedriger Messfrequenz noch eine scheinbar akzeptable Kapazität innerhalb seiner Toleranz (oft z. B. ±20 % laut Datenblatt) aufweisen, aber bereits einen stark erhöhten ESR besitzen und im Schaltnetzteil versagen.
4. **Kleine Kapazitäten (pF / nF):** Leitungskapazitäten der Messkabel verfälschen kleine Werte erheblich; kurze Prüfklemmen nutzen und vorher mit `REL`/Nullabgleich kompensieren.

---

## 2. ESR-Messung (Equivalent Series Resistance)

Kanonisches Verfahren: [`measurement_esr_010`](../../diagnostics/measurement_procedures/procedures.yaml).

### 2.1 Physikalische Bedeutung und Diagnosewert
Der **ESR** (äquivalenter Serienwiderstand) fasst alle ohmschen Verluste eines realen Kondensators (Elektrolyt, Folien, Anschlüsse, Dielektrikumsverluste) bei einer definierten Wechselstrom-Prüffrequenz zusammen.
- In Schaltnetzteilen und DC-DC-Wandlern verursacht ein ansteigender ESR sofort höhere Ausgangs-Restwelligkeit ($\Delta U_{\text{ESR}} = \Delta I \cdot \text{ESR}$), starke Eigenerwärmung ($P = I_{\text{Ripple,rms}}^2 \cdot \text{ESR}$) und instabile Regelkreise bis hin zum Startversagen (`SRC-AN-ADI-AN1144`, `SRC-AN-MICROCHIP-AN27`).
- Austrocknende Elektrolytkondensatoren werden häufig äußerlich **nicht** sichtbar (kein gewölbter Deckel, kein ausgetretenes Elektrolyt), fallen aber über einen stark erhöhten ESR zuverlässig auf.

### 2.2 Funktionsweise und In-Circuit-Grenzen von ESR-Metern
- **Messprinzip:** Ein typisches ESR-Meter speist ein hochfrequentes Wechselspannungssignal (häufig im Bereich um 100 kHz) mit **sehr kleiner Amplitude** (typisch unterhalb der Halbleiter-Flussspannung, z. B. < 100 mV$_{\text{rms}}$, geräteabhängig laut Handbuch) ein. Dadurch öffnen umliegende Dioden und Transistoren nicht.
- **Was In-Circuit funktioniert:** Einzelne Kondensatoren (z. B. Start-up-/VCC-Elko eines PWM-Controllers, Koppel-Elko) lassen sich oft schnell vorprüfen.
- **Wichtige Grenzen der In-Circuit-ESR-Messung:**
  1. **Parallele Kondensatoren maskieren Defekte:** Sind mehrere Kondensatoren auf derselben Versorgungsschiene parallel geschaltet (z. B. zwei Elkos + Keramikkondensatoren), misst das ESR-Meter die Parallelschaltung aller Impedanzen. Ein einzelner hochohmiger/defekter Elko kann dadurch durch einen benachbarten intakten Kondensator komplett „versteckt“ werden!
  2. **Kurzschluss auf der Schiene täuscht „0 Ω ESR“ vor:** Ein kurzgeschlossener Halbleiter oder MLCC auf derselben Schiene lässt jeden angeschlossenen Kondensator scheinbar „sehr guten“ (extrem niedrigen) ESR anzeigen. Deshalb bei verdächtig niedrigem Wert gegenprüfen, ob ein DC-Kurzschluss auf der Schiene vorliegt!
  3. **Temperaturabhängigkeit:** Der ESR von Elektrolytkondensatoren sinkt bei Erwärmung deutlich und steigt bei Kälte stark an. Ein grenzwertiger Elko fällt oft beim **Kaltstart** aus und scheint nach dem Auslöten (erwärmt durch den Lötkolben!) kurzzeitig deutlich besser – vor dem Bewerten erst auf Raumtemperatur abkühlen lassen!
  4. **Referenzwert-Disziplin:** Pauschale „ESR-Tabellen“ auf Gerätegehäusen sind lediglich **grobe Erfahrungswerte** (`experience_value`). Der verbindliche Sollbereich (inkl. Prüffrequenz und Temperatur) hängt stark von Kapazität, Nennspannung, Baugröße und Baureihe (Standard vs. Low-ESR vs. Polymer) ab und stammt ausschließlich aus dem **Herstellerdatenblatt** der jeweiligen Kondensatorserie.

---

## 3. Systematische In-Circuit-Messung an Baugruppen

### 3.1 Messungen an Versorgungsschienen (Power Rails)
1. **Spannungsfrei (Vorprüfung):** Widerstand gegen lokale Masse (`measurement_resistance_incircuit_005`) in beiden Polaritäten und Dioden-Signatur (`measurement_diode_test_008`, Polarität dokumentieren). Beachten: Niederohmige Hochstrom-Schienen (z. B. CPU/SoC-Core) nicht vorschnell als Kurzschluss werten (`SRC-GH-CIRCUITLENS`).
2. **Unter Betriebsspannung (wenn sicher & freigegeben):** DC-Spannung an Ein- und Ausgang jedes Reglers (`measurement_dc_voltage_rail_001`) unter dokumentiertem Betriebszustand.
3. **Dynamik & Filterung:** Bei Instabilität, Brummen oder Hiccup-Verhalten Ausgangs-Ripple mit Oszilloskop und kurzer Massefeder direkt am Ausgangskondensator prüfen (`measurement_ripple_oscilloscope_012`, `SRC-AN-ADI-AN1144`).

### 3.2 Messungen an Signalleitungen (Analog & Digital)
- **Spannungsfrei:** Dioden-Signatur gegen GND und gegen die zugehörige Logik-Versorgungsschiene prüft indirekt die internen ESD-Schutzdioden von IC-Pins auf Kurzschluss oder offenen Pin (z. B. gebrochene Lötstelle).
- **Im Betrieb:**
  - Statische Steuerleitungen (`EN`, `RESET`, `PG`, `FAULT`): DC-Spannungsmessung unter Berücksichtigung des Betriebszustands.
  - Hochohmige analoge Knoten (z. B. Feedback-Teiler, Sensorbrücken): Eingangswiderstand des DMM berücksichtigen; bei Differenzsignalen (z. B. Wägezellen) direkt zwischen `S+` und `S-` messen (`measurement_load_cell_bridge_013`).
  - Schnelle Bus-/Takt-/PWM-Leitungen: DMM liefert nur einen Mittelwert; für die eigentliche Signalbewertung Oszilloskop oder Logikanalysator nutzen.

### 3.3 Messungen an Halbleitern in bestückten Schaltungen
- **Dioden / Gleichrichter:** In-Circuit-Diodentest deckt harte Kurzschlüsse oft rasch auf, aber parallele Transformatorwicklungen, niederohmige Widerstände oder andere Halbleiter können eine intakte Diode wie „kurzgeschlossen“ wirken lassen.
- **Leistungs-MOSFETs (`SRC-AN-INFINEON-MOSFET`, `measurement_mosfet_static_011`):**
  - In-Circuit sinnvoll als schnelle Grob-Triage (z. B. harter Drain-Source- oder Gate-Source-Kurzschluss, offener Gate-Widerstand $R_G$).
  - Parallele MOSFET-Bänke, Gate-Pulldown-Widerstände, Snubber-Netzwerke und der angeschlossene Gate-Treiber beeinflussen jedoch alle drei Anschlüsse! Eine eindeutige Einzelbewertung erfordert Ausbau des MOSFETs (und bei defektem MOSFET zwingend die anschließende Prüfung von $R_G$, Gate-Treiber, Kühlung und Lastursache).

---

## 4. Entscheidungsmatrix: Wann In-Circuit genügt vs. wann elektrisch isoliert werden muss

| Fragestellung / Befund | In-Circuit ausreichend? | Maßnahme zur Isolation |
|---|---|---|
| Gibt es auf einer Versorgungsschiene überhaupt Spannung? | **Ja** (erfordert bestückten Betrieb) | Keine Isolation nötig. |
| Welcher Zweig verursacht einen bestätigten Kurzschluss auf einer gemeinsamen Schiene? | Nur bis zur Schienen-Ebene | **Zweig-Isolation:** Vorhandene Lötbrücke, Serien-Ferritperle, Sicherung oder Induktivität an einem Anschluss anheben, um Quelle vs. Lastseite bzw. Unterzweige sauber zu trennen (`SRC-AN-MICROCHIP-AN27`). |
| Ist ein verdächtiger Kondensator wirklich kapazitätsarm oder hoch-ESR? | ESR nur als Vorprüfung (bei Einzel-Elko); Kapazität meist **nein** | Mindestens ein Bein (oder kompletten Elko) auslöten, auf Raumtemperatur abkühlen lassen und isoliert auf $C$ (`measurement_capacitance_009`) und ESR (`measurement_esr_010`) prüfen. |
| Ist ein Widerstand kleiner als sein Nennwert (In-Circuit)? | **Nein** | Einseitig auslöten und isoliert gegen Datenblatt-Toleranz messen (`measurement_resistance_isolated_006`). |
| Ist ein Halbleiter (Diode, BJT, MOSFET) wirklich kurzgeschlossen oder nur durch Parallelpfad überbrückt? | **Nein** (nur Vorverdacht) | Bauteil isolieren / auslöten und isoliert prüfen (`measurement_diode_test_008`, `measurement_mosfet_static_011`). |
| Ist ein IC-Ausgang selbst kurzgeschlossen oder wird er von einer externen Komponente heruntergezogen? | **Nein** | Serienwiderstand / Koppelelement zwischen IC-Pin und nachgeschalteter Stufe öffnen und beide Seiten getrennt gegen GND messen. |

**Leitprinzip:** Niemals Bauteile auf bloßen Verdacht „blind tauschen“ – aber gezielt **isolieren**, sobald parallele Schaltungspfade eine eindeutige Bestätigung oder Widerlegung einer Hypothese verhindern.

---

## 5. Einordnung der Werte und Quellenbezug

- Alle genannten Beispielwerte (z. B. 100 kHz Prüffrequenz, < 100 mV$_{\text{rms}}$ Prüfspannung, ±20 % Elko-Toleranz) sind **typische Erfahrungswerte bzw. Geräte-/Baureihenbeispiele** und ersetzen niemals das konkrete Datenblatt des verbauten Kondensators oder Messgeräts.
- Quellenreferenzen: `SRC-AN-ADI-AN1144`, `SRC-AN-MICROCHIP-AN27`, `SRC-AN-INFINEON-MOSFET`, `SRC-GH-EEVBLOG-WIKI`, `SRC-GH-CIRCUITLENS`, `SRC-STD-IEC61010-FLUKE`.
