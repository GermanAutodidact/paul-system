---
id: meas_voltage_and_current_measurement
title: "Spannungs-, Spannungsabfall- und Strommessung in der Elektronikdiagnostik"
category: measurement_technology
status: verified
summary: "Verfahren, physikalische Messgrößen, Messaufbau, Grenzen und diagnostische Interpretation für DC-/AC-Spannungsmessung, Spannungsabfallmessung unter Last sowie Strommessung in Serie, per Shunt und über Labornetzteile."
evidence_basis:
  - physics_calculation
  - manufacturer_application_note
  - multiple_independent_sources
safety_level: mains_or_high_energy
related_components:
  - comp_resistors_and_potentiometers
  - comp_regulators_opamps_ics
  - comp_inductors_transformers_fuses
  - comp_relays_and_optocouplers
related_measurements:
  - measurement_dc_voltage_rail_001
  - measurement_ac_voltage_input_002
  - measurement_voltage_drop_003
  - measurement_dc_current_series_004
  - measurement_ripple_oscilloscope_012
related_architectures: []
source_references:
  - SRC-STD-IEC61010-FLUKE
  - SRC-AN-TI-SBVA094
  - SRC-AN-ADI-SMPS-LAB
  - SRC-GH-DEADBOARD
  - SRC-GH-BDFIX
  - SRC-GH-EEVBLOG-WIKI
last_reviewed: "2026-11-19"
---

# Spannungs-, Spannungsabfall- und Strommessung in der Elektronikdiagnostik

## 1. Was misst das Gerät tatsächlich?

| Verfahren | Elektrisch erfasste Größe | Schaltungsanschluss | Betriebszustand |
|---|---|---|---|
| DC-Spannung (`V DC`) | Zeitlicher Gleichmittelwert der Potenzialdifferenz zwischen Messpunkt und Bezugspunkt | Parallel zum Prüfabschnitt | Eingeschaltet (Zustand dokumentieren) |
| AC-Spannung (`V AC`) | Wechselanteil (bei True-RMS echter Effektivwert innerhalb DMM-Bandbreite) | Parallel zum Prüfabschnitt | Eingeschaltet |
| Spannungsabfall (`V DC` / `mV` / `V AC`) | Lokale Potenzialdifferenz über genau ein stromdurchflossenes Verbindungselement ($U = I \cdot R$) | Parallel über das einzelne Element | Unter realem Betriebsstrom |
| Strom in Serie (`A` / `mA`) | Spannungsabfall über internen DMM-Shunt, umgerechnet in Strom | In Serie im aufgetrennten Stromkreis | Eingeschaltet (idealerweise strombegrenzt) |
| Indirekte Strommessung (Shunt / Labornetzteil) | Spannungsabfall über bekanntem Schaltungs-Shunt oder interne Strommessung des Labornetzteils | Parallel über Shunt bzw. Speisung durch Netzteil | Eingeschaltet |

---

## 2. Gleichspannungsmessung (DC Voltage)

Kanonisches Verfahren: [`measurement_dc_voltage_rail_001`](../../diagnostics/measurement_procedures/procedures.yaml).

### 2.1 Vorgehen und Messbedingungen
- **Anschluss:** Schwarze Messleitung in `COM` an den eindeutig identifizierten Bezugspunkt derselben Potenzialdomäne (z. B. Sekundär-GND); rote Messleitung in `V`-Buchse an den Messpunkt.
- **Dokumentation (`SRC-GH-BDFIX`):** Messpunkt, Bezugspunkt, Betriebszustand (Standby, eingeschaltet, unter Last), Versorgungsquelle (Akku/Netzteil) und Multimeter-Modus festhalten.
- **Referenzwert-Disziplin:** Sollspannungen dürfen niemals geraten werden; sie stammen aus Schaltplan, Typenschild, Regler-Datenblatt oder dokumentierter Vergleichsmessung.

### 2.2 Grenzen der DC-Spannungsmessung
- **Mittelwertbildung verdeckt Störungen:** Ein DMM im V-DC-Modus integriert typischerweise über dutzende Millisekunden. Hohe Restwelligkeit (Ripple), kurze Spannungseinbrüche (Brown-outs) oder hochfrequente Schaltspitzen bleiben unsichtbar oder zeigen sich nur als leichtes Zittern der letzten Stellen.
  - **Diagnosekonsequenz:** Ist die DC-Spannung scheinbar korrekt, das Gerät aber instabil, zwingend zusätzlich AC-Ripple bzw. Oszilloskopmessung ([`measurement_ripple_oscilloscope_012`](../../diagnostics/measurement_procedures/procedures.yaml)) durchführen (`SRC-AN-ADI-SMPS-LAB`).
- **Hiccup-Modus:** Pulst ein Schaltnetzteil periodisch an und ab, schwankt die DMM-Anzeige träge zwischen 0 V und Teilwerten – das bedeutet nicht zwingend eine „zu niedrige konstante Spannung“, sondern oft eine periodische Schutzabschaltung.

---

## 3. Wechselspannungsmessung (AC Voltage)

Kanonisches Verfahren: [`measurement_ac_voltage_input_002`](../../diagnostics/measurement_procedures/procedures.yaml).

### 3.1 Anwendungsfelder
- Netzspannungseingang (nur mit geeignetem CAT-II/III-True-RMS-DMM und entsprechender Qualifikation, siehe [Elektrische Sicherheit](../safety/electrical_and_bench_safety.md)).
- Sekundärwicklungen von Netztransformatoren vor dem Gleichrichter.
- Orientierende Vorprüfung auf niederfrequenten Brumm (50/60/100/120 Hz) auf einer DC-Schiene im AC-gekoppelten `V AC`-Modus (Achtung: manche einfache DMMs haben keine echte AC-Kopplung im V-AC-Bereich und zeigen eine reine Gleichspannung fehlerhaft als Wechselspannung an – vorher an bekannter Gleichspannungsquelle wie einer Batterie prüfen!).

### 3.2 Grenzen
- **Signalform und Frequenz:** Nicht-sinusförmige Signale (Phasenanschnitt, PWM, Schaltknoten) erfordern ein True-RMS-Messgerät; bei Frequenzen oberhalb der spezifizierten DMM-AC-Bandbreite (oft wenige kHz) ist ein Oszilloskop notwendig.

---

## 4. Spannungsabfallmessung (Voltage Drop Testing)

Kanonisches Verfahren: [`measurement_voltage_drop_003`](../../diagnostics/measurement_procedures/procedures.yaml).

### 4.1 Warum sie oft besser ist als eine stromlose Durchgangsprüfung
Eine stromlose Durchgangs- oder Widerstandsprüfung belastet einen Kontakt nur mit wenigen Milliampere. Ein korrodierter Steckkontakt, ein abgebrannter Relaiskontakt oder eine fast durchtrennte Litze kann bei 1 mA Prüfstrom noch scheinbar „gut“ wirken, bricht aber unter realem Betriebsstrom zusammen.

Die Spannungsabfallmessung prüft die Verbindung **unter realem Betriebsstrom** direkt parallel über das verdächtige Element (z. B. Eingang zu Ausgang einer Sicherung, Relaiskontakt A zu B, Batterie-Minuspol zu Platinen-GND):

$$U_{\text{drop}} = I_{\text{Last}} \cdot R_{\text{Element}}$$

### 4.2 Interpretation
- **$U_{\text{drop}} \approx 0\ \text{V}$ (bei nachgewiesenem Laststrom $I_{\text{Last}} > 0$):** Element ist niederohmig leitfähig.
- **$U_{\text{drop}} \approx U_{\text{Versorgung}}$:** Element ist vollständig offen / unterbrochen (ausgelöste Sicherung, offener Schalter/Relaiskontakt, Kabelbruch).
- **Erhöhter Teilspannungsabfall (z. B. mehrere hundert mV bis mehrere Volt je nach Stromkreis):** Hochohmiger Übergangswiderstand – akute Ursache für Unterspannung an der Last und lokale Erhitzung (`SRC-AN-TI-SBVA094`).
- **Wichtige Falle:** Misst man 0 mV über einen Schalter oder eine Sicherung, obwohl dahinter nichts funktioniert, muss zunächst geprüft werden, ob überhaupt Strom fließt ($I = 0 \Rightarrow U_{\text{drop}} = 0$ auch bei schlechtem Kontakt!).

---

## 5. Strommessung (Serie, Shunt und Labornetzteil)

Kanonisches Verfahren: [`measurement_dc_current_series_004`](../../diagnostics/measurement_procedures/procedures.yaml).

### 5.1 Methode A (bevorzugt im Kleinspannungsbereich): Strombegrenztes Labornetzteil
- **Prinzip:** Das Gerät wird im Kleinspannungsbereich über ein Labornetzteil mit eingestellter Strombegrenzung (CC – Constant Current) versorgt (`SRC-GH-DEADBOARD`, `SRC-GH-EEVBLOG-WIKI`).
- **Vorteile:**
  - Kein Auftrennen von Leiterbahnen oder Leitungen nötig.
  - Keine DMM-Bürdenspannung im Messpfad.
  - Schützt die Platine bei Kurzschlüssen vor Folgeschäden und Rauchentwicklung.
  - Sofortige Sichtbarkeit typischer Zustände: 0 mA (Unterbrechung), plausibler Standby-/Betriebsstrom oder sofortiges Ansprechen der Strombegrenzung (Kurzschluss/Überlast).

### 5.2 Methode B: Indirekte Strommessung über bekannten Shunt
- **Prinzip:** Liegt in der Schaltung bereits ein bekannter Messwiderstand (Shunt, z. B. an einer Strommessstufe, einer Motor-Endstufe oder einem definierten Serienwiderstand) vor, wird dessen exakter Widerstandswert aus Schaltplan/Aufdruck ermittelt und die Spannung $U_{\text{Shunt}}$ direkt parallel über den Shunt gemessen (ideal: Kelvin-Punkte, `SRC-AN-TI-SBVA094`).
- **Berechnung:** $I = U_{\text{Shunt}} / R_{\text{Shunt}}$.
- **Vorteil:** Keine Unterbrechung der Schaltung, keine Fehlschaltungsgefahr über die DMM-Strombuchse, minimale Rückwirkung.

### 5.3 Methode C: Direkte DMM-Strommessung in Serie
- **Vorgehen:** Stromkreis im spannungsfreien Zustand öffnen, rote Messleitung in passende Strombuchse (`10 A` zuerst bei unbekanntem Strom, erst danach ggf. `mA`), DMM **in Serie** zwischen Quelle und Last einschleifen.
- **Zwingende Sicherheitsregel (`SRC-STD-IEC61010-FLUKE`):**
  - Ein DMM im Strommessbereich ist elektrisch fast ein **Kurzschluss**! Es darf **niemals** parallel an eine Spannungsquelle gehalten werden.
  - Unmittelbar nach Abschluss der Strommessung die rote Messleitung wieder zurück in die `V`-Buchse stecken, um gefährliche Fehlschaltungen bei der nächsten Spannungsmessung zu verhindern.
- **Grenzen:** Bürdenspannung im mA/µA-Bereich beachten; Einschaltstromspitzen (z. B. Laden von Eingangskondensatoren oder Motoranlauf) können die DMM-Sicherung auslösen, selbst wenn der Dauerstrom im Messbereich liegt.

### 5.4 Methode D: Stromzange (AC / Hall-Sensor für DC)
- Für hohe Ströme oder geschlossene Leiter im Netz- und Leistungsbereich geeignet, da berührungslos und galvanisch getrennt. Wichtig: Immer nur **einen** einzelnen Leiter umschließen (Hin- und Rückleiter gemeinsam heben ihr Magnetfeld auf → Anzeige 0 A).

---

## 6. Typische Fehldiagnosen

| Beobachtung | Fehlschluss | Korrekte Diagnose |
|---|---|---|
| 0 V DC an einer Sicherungsseite gegen GND, 0 V auf der anderen Seite | „Sicherung defekt“ | Versorgung fehlt bereits *vor* der Sicherung (Kabel, Schalter, Netzteil davor prüfen). |
| 0,000 A bei DMM-Serienmessung, obwohl Gerät nicht läuft | „Gerät zieht keinen Strom / Unterbrechung im Gerät“ | Prüfen, ob die interne mA-/A-Sicherung des DMM durchgebrannt ist! |
| Schaltung startet mit DMM im mA-Bereich nicht, läuft aber ohne DMM | „Intermittierender Wackelkontakt“ | Hohe Bürdenspannung im mA-Bereich verhindert Regler-/MCU-Anlauf; im höheren A-Bereich oder über Labornetzteil messen. |
| DC-Schiene zeigt Nennspannung am DMM, aber Gerät stürzt ab | „Spannungsversorgung ist sicher in Ordnung“ | Ripple/Lastverhalten prüfen (`measurement_ripple_oscilloscope_012`, `measurement_voltage_drop_003`). |

---

## 7. Einordnung der Werte und Quellenbezug

- Die physikalischen Beziehungen ($U_{\text{drop}} = I \cdot R$, $I = U_{\text{Shunt}} / R_{\text{Shunt}}$) sind **physikalische Gesetzmäßigkeiten (`physics_calculation`)**.
- Konkrete Zielspannungen, zulässige Stromaufnahmen und maximale Spannungsabfälle sind stets **geräte-, schaltungs- oder bauteilabhängig** und dürfen nicht pauschalisiert werden.
- Quellenreferenzen: `SRC-STD-IEC61010-FLUKE`, `SRC-AN-TI-SBVA094`, `SRC-AN-ADI-SMPS-LAB`, `SRC-GH-DEADBOARD`, `SRC-GH-BDFIX`, `SRC-GH-EEVBLOG-WIKI`.
