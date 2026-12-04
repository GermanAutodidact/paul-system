---
id: diag_pcb_systematic_troubleshooting
title: "Systematische Platinenfehlersuche — von der Energieversorgung bis zur Signalverfolgung"
category: troubleshooting_methods
status: verified
summary: >
  Strukturiertes Vorgehen für die systematische Fehlersuche auf bestückten
  Leiterplatten: Sicherheits- und Sichtprüfung, Eingangsschutz, Sicherungen,
  Versorgungsschienen (Power Tree), Kurzschlüsse/Unterbrechungen, Massepfade,
  Lötstellen, Korrosion, intermittierende Fehler und Baugruppen-Signalverfolgung.
evidence_basis:
  - manufacturer_application_note
  - multiple_independent_sources
  - documented_measurement
safety_level: mixed_signal
related_components:
  - comp_inductors_transformers_fuses
  - comp_capacitors
  - comp_regulators_opamps_ics
  - comp_bjt_mosfet_igbt
related_measurements:
  - measurement_hv_discharge_verify_014
  - measurement_dc_voltage_rail_001
  - measurement_ac_voltage_input_002
  - measurement_voltage_drop_003
  - measurement_dc_current_series_004
  - measurement_resistance_incircuit_005
  - measurement_continuity_007
  - measurement_diode_test_008
  - measurement_ripple_oscilloscope_012
related_architectures:
  - arch_mcu_control_board
  - arch_smps_flyback
  - arch_precision_scale
  - arch_dc_bldc_motor_controller
source_references:
  - SRC-GH-CIRCUITLENS
  - SRC-GH-BDFIX
  - SRC-GH-DEADBOARD
  - SRC-AN-MICROCHIP-AN27
  - SRC-AN-TI-SBVA094
  - SRC-STD-IEC61010-FLUKE
last_reviewed: "2026-11-19"
---

# Systematische Platinenfehlersuche

Eine professionelle Platinendiagnose beginnt niemals mit wahllosem Bauteiletausch oder blindem Durchmessen einzelner ICs. Stattdessen wird eine Leiterplatte **hierarchisch von außen nach innen und von der Energieversorgung zur Signalverarbeitung** untersucht:

1. **Sicherheit, Entladung und Sichtprüfung** (stromlos)
2. **Eingangsspannung, Schutzbeschaltung und Sicherungen**
3. **Versorgungsschienen (Power Tree) und Masseverbindungen**
4. **Eingrenzung von Kurzschlüssen, Unterbrechungen und Spannungsabfällen**
5. **Mechanisch-physikalische Fehler (Lötstellen, Leiterbahnen, Pads, Korrosion, Thermik, Steckverbinder)**
6. **Signalverfolgung zwischen Funktionsgruppen** (Reset, Takt, Enable, Sensoren, Leistungstreiber)

---

## 1. Sicherheitsprüfung und Sichtinspektion vor dem ersten Einschalten

Bevor eine unbekannte Platine bestromt wird:
- **Spannungsfreiheit und Entladung prüfen**: Bei netzgespeisten Geräten, Schaltnetzteilen oder Motorsteuerungen zuerst Restladungen an Zwischenkreiskondensatoren kontrolliert entladen und mit [`measurement_hv_discharge_verify_014`](../measurement_procedures/procedures.yaml) auf 0 V prüfen.
- **Sicht-, Geruchs- und Tastbefund streng von Hypothesen trennen**: Verfärbte Widerstände, geplatzte ICs, gewölbte Elektrolytkondensatoren, ausgelaufener Elektrolyt, weiße/grüne Korrosionsrückstände, lose Steckverbinder oder fehlende SMD-Bauteile werden als **Beobachtung (`OBS-*`)** protokolliert — nicht bereits als vollständige Fehlerursache.

---

## 2. Eingangsspannungsprüfung und Schutzbeschaltungen

Die erste elektrische Frage lautet immer: **Erreicht die vorgesehene Energie überhaupt die Eingangsstufe der Platine?**

- **Vor der Schutzbeschaltung messen**: Liegt am Netzeingang ([`measurement_ac_voltage_input_002`](../measurement_procedures/procedures.yaml)) bzw. an der DC-Eingangsbuchse ([`measurement_dc_voltage_rail_001`](../measurement_procedures/procedures.yaml)) die erwartete Spannung an? Externe Netzteile, Netzkabel, Batteriekontakte und Buchsen-Schaltkontakte sind häufige Primärfehler.
- **Schutzbauteile systematisch prüfen**:
  - **Serienelemente**: Sicherungen, PTC-Polyfuses, NTC-Einschaltstrombegrenzer, Verpolungsschutzdioden oder Verpolungsschutz-MOSFETs.
  - **Parallelelemente**: Varistoren (MOV) im AC-Eingang, TVS-Schutzdioden im DC-Eingang. Eine kurzgeschlossene TVS-Diode schützt nachgelagerte Wandler, löst jedoch zuverlässig die Eingangssicherung aus.
- **Goldene Regel bei ausgelöster Sicherung**: Eine durchgebrannte Sicherung ist fast immer **Symptom, nicht Ursache**. Vor jedem Sicherungsersatz muss stromabwärts im spannungsfreien Zustand ([`measurement_resistance_incircuit_005`](../measurement_procedures/procedures.yaml), [`measurement_diode_test_008`](../measurement_procedures/procedures.yaml)) geprüft werden, ob ein Kurzschluss vorliegt.

---

## 3. Sicherungen, Versorgungspfade und Ermittlung von Versorgungsschienen

Viele moderne Steuerplatinen besitzen einen mehrstufigen **Versorgungsbaum (Power Tree)**:
- Rohversorgung (`+V_IN` → Schutzbeschaltung → `+V_PROT`)
- Primär-/Zwischenwandler (Buck/Boost oder Flyback-Sekundärschiene)
- Nachgelagerte LDOs, Analogversorgungen (`AVDD`), Logik- und Core-Schienen
- Steuer- und Freigabeketten (`EN` / Enable, `PG` / Power-Good)

### So werden Versorgungsschienen ohne Schaltplan sicher identifiziert:
1. **Spulen (Induktivitäten) als Leitpunkte**: Jede Leistungsinduktivität eines Schaltreglers markiert typischerweise eine eigene DC-Versorgungsschiene (auf der Ausgangsseite zum Siebkondensator).
2. **Spannungsregler-Datenblätter heranziehen**: Bauteilaufdruck von Buck-ICs und LDOs ablesen, Pinout (`VIN`, `VOUT`, `GND`, `EN`, `FB`) aus dem Herstellerdatenblatt ermitteln. **Niemals pauschal 3,3 V oder 5 V annehmen!**
3. **Sollspannung korrekt herleiten**: Bei einstellbaren Reglern lässt sich die Nennspannung über den gemessenen Feedback-Spannungsteiler und die Datenblatt-Referenzspannung $V_{\text{FB}}$ berechnen:
   $$V_{\text{OUT}} = V_{\text{FB}} \cdot \left(1 + \frac{R_{\text{top}}}{R_{\text{bot}}}\right)$$
   Dieser Wert wird als `calculated_value` (nicht als frei geschätzter Wert) dokumentiert.
4. **Spannung, Stromaufnahme und Restwelligkeit kombinieren**:
   - Gleichspannung messen ([`measurement_dc_voltage_rail_001`](../measurement_procedures/procedures.yaml)).
   - Stromaufnahme über strombegrenztes Labornetzteil beobachten ([`measurement_dc_current_series_004`](../measurement_procedures/procedures.yaml)).
   - Bei Verdacht auf Instabilität oder alternde Elkos AC-Ripple mit dem Oszilloskop prüfen ([`measurement_ripple_oscilloscope_012`](../measurement_procedures/procedures.yaml)).

---

## 4. Kurzschlüsse und Unterbrechungen gezielt unterscheiden

- **Unterbrechung (Open Circuit)**: Versorgungsspannung liegt vor einem Bauteil/Abschnitt an, dahinter jedoch 0 V bei gleichzeitig unauffälligem (nicht kurzgeschlossenem) Widerstand gegen Masse auf der Lastseite. Typische Ursachen: Sicherung, gerissene Leiterbahn, offener 0-Ohm-Widerstand, gebrochene Lötstelle, fehlendes `EN`-Signal.
- **Kurzschluss (Short Circuit)**: Strombegrenzung greift sofort, Regler geht in Hiccup-/Überstromschutz oder zeigt nahezu 0 V bei extrem niedrigem Widerstand gegen Masse.
- **Wichtige Abgrenzung**: Ein niedriger In-Circuit-Widerstand auf einer bestückten Versorgungsschiene ist **nicht automatisch ein Kurzschluss**. Hochstrom-Core-Schienen, parallele Entkoppelnetzwerke und Halbleiter-Parallelpfade erfordern zwingend eine strukturierte Triage (siehe [rail_short_circuit_triage.md](./rail_short_circuit_triage.md)).

---

## 5. Masseverbindungen und Spannungsabfälle

Fehler in Massepfaden („schlechte Masse“, gerissene Masse-Vias, korrodierte Massekontakte) erzeugen trügerische Symptome:
- **Spannungsabfallmessung unter realer Last** ([`measurement_voltage_drop_003`](../measurement_procedures/procedures.yaml)): Eine Leitung oder ein Steckkontakt kann bei der stromlosen Durchgangsprüfung noch wenige Ohm zeigen und piepen — unter 2 A Laststrom fallen an $1\,\Omega$ jedoch bereits $2\,\text{V}$ ab!
- **Bezugspunkt-Disziplin**: Immer prüfen, ob Leistungs-GND, Analog-GND (`AGND`) und Digital-GND (`DGND`) sternförmig oder über eine Ferritperle/0-Ohm-Brücke verbunden sind. Ein messbarer Gleichspannungsunterschied zwischen zwei scheinbar gleichen Massepunkten deutet auf eine unterbrochene oder hochohmige Masseverbindung hin.
- **Kelvin-Prinzip**: Bei Strommessshunts und präzisen Referenzpfaden führen falsche Masseabgriffe direkt zu Messfehlern und Fehlauslösungen von Überstromschutzschaltungen (`SRC-AN-TI-SBVA094`).

---

## 6. Leiterbahnen, Lötstellen, Lötbrücken und beschädigte Pads

Mechanisch-fertigungsbedingte oder alterungsbedingte Defekte erfordern optische Vergrößerung (Mikroskop/Lupe) in Kombination mit gezielter elektrischer Messung:
- **Kalte und gerissene Lötstellen**: Besonders häufig an schweren Bauteilen (Transformatoren, Relais, großen Elkos, Leistungs-MOSFETs, DC-Buchsen) sowie an thermisch stark wechselbelasteten SMD-Widerständen. Typisch: ringförmiger Riss um den Bauteilpin.
- **Lötbrücken (Solder Bridges)**: Nach Vorreparaturen oder Lotperlenbildung zwischen feinen IC-Pins (QFP/QFN/SOIC). Nachweis durch optische Prüfung und Pin-zu-Pin-Durchgangsmessung ([`measurement_continuity_007`](../measurement_procedures/procedures.yaml)).
- **Beschädigte Pads, Vias und Haarrisse in Leiterbahnen**: Durch Sturz, Platinenbiegung oder korrodierte Durchkontaktierungen (Vias). Durchgang gezielt von Bauteilpin zu nächstem Zielpin (nicht nur von Pad zu Pad) prüfen.

---

## 7. Korrosion und thermisch auffällige Bauteile

- **Korrosion und Flüssigkeitsschäden**: Ausgelaufene Batterien, ausgetretener Elektrolyt oder Kondenswasser bilden leitfähige Dendriten (Leckströme, Kriechpfade) und zersetzen Kupferbahnen sowie Bauteilkappen (Unterbrechungen). Korrodierte Bereiche vor belastbaren Widerstandsmessungen dokumentieren, reinigen und benachbarte Vias auf Durchgang prüfen.
- **Thermisch auffällige Bauteile**:
  - Verfärbtes FR4-Basismaterial oder dunkle Lötstoppmaske weisen auf langfristige Überlastung hin.
  - Ein heiß werdendes Bauteil ist **nicht automatisch die primäre Fehlerursache**: Ein glühender Linearregler (LDO) kann vollkommen intakt sein und lediglich durch einen kurzgeschlossenen Keramikkondensator an seinem Ausgang in die Strombegrenzung getrieben werden!

---

## 8. Intermittierende Fehler und Steckverbindungen

Fehler, die nur sporadisch auftreten („geht manchmal nach Klopfen oder nach 10 Minuten Betrieb aus“), lassen sich systematisch provozieren und eingrenzen:
- **Steckverbinder und Flachbandkabel**: Oxidschichten, geweitete Federkontakte, gebrochene Crimpverbindungen und gelockerte FFC/FPC-Verriegelungen prüfen; Zug-/Bewegungsprobe bei laufender Spannungs- oder Durchgangsüberwachung durchführen.
- **Thermische Provokation**: Gezielte Erwärmung (geregelte Heißluft auf moderater Temperatur) oder lokale Abkühlung (Kältespray) entlarvt temperaturabhängige ESR-Anstiege, Risse in Keramikkondensatoren/Lötstellen und alternde Halbleiter.
- **Mechanische Provokation**: Sanfter isolierter Druck (z. B. Kunststoffspatel, niemals Metall!) auf verdächtige Baugruppen grenzt druckempfindliche Haarrisse und gebrochene BGA-/SMD-Lötstellen ein (`SRC-GH-DEADBOARD`).

---

## 9. Signalverfolgung zwischen Baugruppen

Sobald alle relevanten Versorgungsschienen stabil und rauscharm bestätigt sind, folgt die strukturierte **Signalverfolgung entlang des Blockschaltbilds**:

1. **System-Grundbedingungen (Heartbeat)**:
   - Versorgung (`VDD`, `VDDA`) innerhalb Referenz?
   - `Enable` / `Power-Good` aktiv?
   - `Reset`-Leitung korrekt freigegeben (nicht dauerhaft auf Aktiv-Pegel gehalten)?
   - Taktgeber/Quarz schwingt (mit 10x-Tastkopf prüfen, um Schwingkreis nicht zu bedämpfen)?
2. **Bisektion (Halbierungsverfahren)**: Bei einer Kette aus Sensor → Verstärker → ADC → MCU → Treiber → Aktor wird idealerweise in der **Mitte der Signalkette** gemessen (z. B. direkt am Verstärkerausgang oder Gate-Treiber-Eingang). Eine einzige Messung halbiert sofort den Suchraum!
3. **Treiber- vor Leistungsstufe**: Bei defekten Leistungsendstufen (z. B. Motorcontroller oder Schaltnetzteil) zunächst prüfen, ob das Ansteuersignal (PWM/Gate-Treiber) überhaupt generiert wird und die Schutzlogik (`FAULT`, `OCP`, `OTP`) freigegeben ist, bevor Leistungshalbleiter blind ersetzt werden (`SRC-AN-INFINEON-MOSFET`, `SRC-GH-EMERSONEIMS`).
