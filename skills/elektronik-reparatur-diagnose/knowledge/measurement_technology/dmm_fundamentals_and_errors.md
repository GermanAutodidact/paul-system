---
id: meas_dmm_fundamentals_and_errors
title: "Digitalmultimeter: Aufbau, Innenwiderstand, Bürdenspannung, Messfehler, Messunsicherheit und IEC-61010-Kategorien"
category: measurement_technology
status: verified
summary: "Interner Aufbau von Digitalmultimetern, Einfluss von Innenwiderstand und Bürdenspannung auf die Schaltung, systematische und zufällige Messfehler, Messunsicherheit sowie sichere Einordnung nach IEC 61010 (CAT I–IV)."
evidence_basis:
  - physics_calculation
  - manufacturer_application_note
  - multiple_independent_sources
safety_level: mains_or_high_energy
related_components:
  - comp_resistors_and_potentiometers
  - comp_inductors_transformers_fuses
related_measurements:
  - measurement_dc_voltage_rail_001
  - measurement_ac_voltage_input_002
  - measurement_voltage_drop_003
  - measurement_dc_current_series_004
  - measurement_resistance_incircuit_005
  - measurement_resistance_isolated_006
related_architectures: []
source_references:
  - SRC-STD-IEC61010-FLUKE
  - SRC-GH-EEVBLOG-WIKI
  - SRC-GH-DEADBOARD
  - SRC-GH-BDFIX
last_reviewed: "2026-11-19"
---

# Digitalmultimeter: Aufbau, Innenwiderstand, Bürdenspannung, Messfehler, Messunsicherheit und IEC-61010-Kategorien

## 1. Interner Aufbau und Messprinzip eines Digitalmultimeters (DMM)

Ein Digitalmultimeter misst im Kern fast alle Größen indirekt als **Gleichspannung** an einem hochauflösenden Analog-Digital-Wandler (ADC):

- **Buchsenarchitektur:**
  - `COM`: gemeinsamer Bezugsanschluss (schwarze Messleitung).
  - `V / Ω / Diode / C`: hochohmiger Eingang mit präzisen Eingangsspannungsteilern und Überspannungsschutz (PTC, MOV, Klemmdioden) sowie zuschaltbarer Prüfstromquelle für Ω/Diode.
  - `mA / µA` und `A` (häufig 10 A): niederohmige Stromeingänge über interne Messshunts, abgesichert durch spezielle **Hochleistungs-Schmelzsicherungen (HRC – High Rupturing Capacity)** (`SRC-STD-IEC61010-FLUKE`).
- **Signalaufbereitung:**
  - *DC-Spannung:* Präzisions-Eingangsteiler skaliert die Eingangsspannung auf den ADC-Bereich.
  - *AC-Spannung / AC-Strom:* AC-Kopplung und RMS-Wandler (bei **True-RMS-Geräten** Berechnung des echten Effektivwerts auch für nicht-sinusförmige Signale innerhalb der spezifizierten Bandbreite und des Crest-Faktors).
  - *Strom:* Strom fließt durch einen internen Shunt $R_{\text{Shunt}}$; der ADC misst den resultierenden Spannungsabfall $U_{\text{Burden}} = I \cdot R_{\text{Shunt}}$.
  - *Widerstand / Durchgang / Diode:* Das DMM prägt einen definierten Prüfstrom ein und misst die entstehende Spannung über dem Prüfling.

---

## 2. Rückwirkung des Messgeräts auf die Schaltung

Jedes Messgerät verändert die gemessene Schaltung zumindest geringfügig. Diese Rückwirkung muss bei der Interpretation berücksichtigt werden.

### 2.1 Eingangswiderstand bei Spannungsmessungen ($R_{\text{in}}$)
- **Typischer Bereich (`SRC-STD-IEC61010-FLUKE`):** Viele Werkstatt-DMMs besitzen im V-DC- und V-AC-Bereich einen Eingangswiderstand von etwa $10\ \text{M}\Omega$ (exakter Wert und etwaige abweichende Bereiche wie mV-Direkteingang stehen stets im jeweiligen Gerätehandbuch – **Datenblattwert des Messgeräts**).
- **Auswirkung:** An niederohmigen Versorgungsschienen ($R_{\text{Quelle}} \ll 1\ \text{k}\Omega$) ist der Belastungsfehler vernachlässigbar. An sehr hochohmigen Knoten (z. B. Megaohm-Spannungsteiler, Feedback-Knoten, kapazitiv gekoppelte Leitungen) bildet $R_{\text{in}}$ einen Parallelpfad zur Schaltung und verfälscht die Spannung nach unten (siehe [Massekonzepte & Spannungsteiler](../electrical_fundamentals/grounds_dividers_signals.md)).
- **LoZ-Modus (niedrige Eingangsimpedanz):** Einige Elektroinstallations-DMMs bieten einen LoZ-Modus (niederohmiger Eingang, z. B. im Kiloohm-Bereich laut Handbuch), um kapazitiv eingekoppelte „Geisterspannungen“ (Ghost Voltages) in Hausinstallationen zu unterdrücken. In empfindlicher Elektronik darf LoZ **nicht** unbedacht an hochohmigen Signalknoten eingesetzt werden, da er die Schaltung stark belastet.

### 2.2 Bürdenspannung (Burden Voltage) bei Strommessungen
- **Ursache:** Im Strommessbereich liegen interner Shunt, Sicherung und Buchsenkontakte in Serie zum Stromkreis. Der darüber abfallende Spannungsverlust heißt **Bürdenspannung**:

$$U_{\text{Burden}} = I \cdot R_{\text{Messpfad}}$$

- **Auswirkung in der Praxis (`SRC-GH-EEVBLOG-WIKI`):** Besonders im µA- und mA-Bereich ist der interne Shunt relativ hochohmig (typischerweise laut DMM-Handbuch mehrere Ohm bis über 100 Ω; im 10-A-Bereich deutlich kleiner). Bei batteriebetriebenen Kleinspannungsschaltungen kann eine Bürdenspannung von mehreren hundert Millivolt verhindern, dass ein Regler oder Mikrocontroller überhaupt anläuft – das Messgerät selbst erzeugt dann das beobachtete Fehlverhalten!
- **Abhilfe:** Wenn möglich den nächsthöheren Strombereich prüfen, über ein externes Labornetzteil mit Stromanzeige oder indirekt über einen bekannten niederohmigen Shunt messen ([`measurement_dc_current_series_004`](../../diagnostics/measurement_procedures/procedures.yaml)).

---

## 3. Messfehler, Auflösung und Messunsicherheit

### 3.1 Auflösung vs. Genauigkeit
- **Auflösung (Counts / Digits):** Kleinster anzeigbarer Schritt (z. B. 0,001 V bei einem 6000-Count-DMM im 6-V-Bereich). Eine hohe Auflösung bedeutet **nicht** automatisch hohe Genauigkeit!
- **Genauigkeit / Messunsicherheit:** Hersteller geben DMM-Spezifikationen standardmäßig im Format

$$\pm(\text{Prozent vom Messwert} + \text{Anzahl Digits/Counts})$$

an (gültig für einen definierten Temperatur- und Kalibrierzeitraum laut Gerätehandbuch).

**Rechenbeispiel (Berechneter Wert – kein universeller Gerätewert):**
Angenommen, ein DMM hat im 6-V-DC-Bereich eine laut Handbuch angenommene Spezifikation von $\pm(0{,}5\ \% + 2\ \text{Digits})$ bei einer Auflösung von $0{,}001\ \text{V}$ und zeigt `5.000 V` an. Dann beträgt die maximale Abweichung:

$$\Delta U = 5{,}000\ \text{V} \cdot 0{,}005 + 2 \cdot 0{,}001\ \text{V} = 0{,}025\ \text{V} + 0{,}002\ \text{V} = 0{,}027\ \text{V}$$

Der wahre Wert liegt somit innerhalb $[4{,}973\ \text{V};\ 5{,}027\ \text{V}]$. Ein einzelnes Millivolt Abweichung darf bei dieser Messunsicherheit niemals als Defekt interpretiert werden.

### 3.2 Typische Fehlerquellen in der Werkstatt
1. **Messleitungs- und Kontaktwiderstand:** Standard-Messleitungen und oxidierte Prüfspitzen addieren leicht einige Zehntel Ohm (`0,1–0,5 Ω` als grober Erfahrungswert, geräte- und leitungsabhängig). Bei Messungen unter ~10 Ω zwingend Messspitzen vorher kurzschließen und den Eigenwiderstand abziehen (`REL`-Taste) oder 4-Leiter-Kelvin-Technik nutzen ([`measurement_resistance_isolated_006`](../../diagnostics/measurement_procedures/procedures.yaml)).
2. **Bandbreiten- und Crest-Faktor-Grenzen bei AC:** Viele DMMs messen AC nur bis einige hundert Hertz oder wenige Kilohertz genau (Handbuch prüfen!). Schaltnetzteil-Signale im Bereich von einigen zehn bis hundert Kilohertz werden vom DMM stark gedämpft oder falsch angezeigt.
3. **Thermospannungen und Hautwiderstand:** Im µV-/mV-Bereich können Temperaturunterschiede an Kontaktstellen Thermospannungen erzeugen; im Megaohm-Bereich verfälscht das Berühren beider Prüfspitzen mit den Fingern den Messwert durch den menschlichen Hautwiderstand.
4. **Schwache DMM-Batterie oder defekte interne Sicherung:** Eine fast leere Batterie oder eine durchgebrannte mA-/A-Sicherung führt zu falschen Anzeigen oder „0,000 A“ trotz vorhandenem Strompfad. Vor kritischen Messungen immer Gerät prüfen (Sicherungstest / bekannte Referenzquelle).

---

## 4. Messkategorien nach IEC 61010 (CAT I – CAT IV)

Die Sicherheit eines Multimeters hängt nicht nur von der maximalen Nennspannung ab, sondern vor allem von der **verfügbaren Kurzschlussenergie und Höhe energiereicher Spannungstransienten** am Messort (`SRC-STD-IEC61010-FLUKE`). Die Normreihe IEC 61010-1 / IEC 61010-2-033 unterteilt Messumgebungen in Kategorien (vereinfachte Übersicht; maßgeblich ist stets die aktuelle Norm und das Gerätehandbuch):

| Kategorie | Typische Messumgebung | Energie- / Transientenrisiko |
|---|---|---|
| **CAT I** | Geschützte, sekundäre Elektronikstromkreise mit geringer Energie, nicht direkt mit dem Netz verbunden (z. B. batteriebetriebene Geräte, geschützte Niederspannungselektronik) | Gering |
| **CAT II** | Einphasige, steckbare Verbrauchergeräte und Steckdosenstromkreise (z. B. Netzteile, Haushaltsgeräte, Werkbankgeräte hinter Steckdose) | Mittel bis hoch |
| **CAT III** | Gebäudeinstallation, Verteilerkästen, fest angeschlossene Verbraucher, Leistungsschalter, Industriemotoren | Sehr hoch (hohe Kurzschlussströme, Lichtbogengefahr) |
| **CAT IV** | Ursprung der Niederspannungsinstallation, Hausanschluss, Zählerbereich, Freileitungen / Erdkabel | Extrem hoch |

### Praktische Auswahlregeln (`SRC-STD-IEC61010-FLUKE`)
- **Immer die gesamte Messkette bewerten:** Das schwächste Glied zählt! Ein CAT-III-600-V-Multimeter mit billigen, ungeschützten Messleitungen oder fehlenden Schutzkappen (CAT II) bietet nur die Sicherheit der schwächeren Komponente.
- **Spannungs- und CAT-Angabe zusammen lesen:** Eine höhere CAT-Stufe bei gleicher Nennspannung (z. B. CAT III 600 V gegenüber CAT II 600 V) verlangt eine deutlich höhere Stoßspannungs- und Kurzschlussfestigkeit.
- **HRC-Sicherungen niemals überbrücken:** Das Ersetzen einer defekten HRC-Sicherung durch eine normale Glasrohrsicherung oder Draht macht das Messgerät bei einem Fehler im Netzbereich lebensgefährlich (Lichtbogen- und Explosionsgefahr).

---

## 5. Einordnung der Werte und Quellenbezug

- Alle Formeln ($U_{\text{Burden}}$, Messunsicherheitsberechnung) beruhen auf **physikalischen bzw. metrologischen Grundlagen (`physics_calculation`)**.
- Das Unsicherheitsbeispiel ($\pm(0{,}5\ \% + 2\ \text{Digits})$ bei 5,000 V) ist ein **berechnetes Rechenbeispiel**; die tatsächliche Genauigkeit, Bandbreite, der Eingangswiderstand, die Bürdenspannung und die CAT-Einstufung gelten ausschließlich gemäß dem **Handbuch / Datenblatt des konkret verwendeten Multimeters**.
- Quellenreferenzen: `SRC-STD-IEC61010-FLUKE`, `SRC-GH-EEVBLOG-WIKI`, `SRC-GH-DEADBOARD`, `SRC-GH-BDFIX`.
