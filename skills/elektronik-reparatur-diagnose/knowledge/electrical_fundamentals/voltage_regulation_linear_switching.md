---
id: fund_voltage_regulation_linear_switching
title: "Spannungsregelung: Linear- und LDO-Regler im Vergleich zu getakteten Schaltreglern"
category: electrical_fundamentals
status: verified
summary: "Funktionsprinzip, Kenngrößen, Stabilitätsbedingungen, Verlustleistung und typische Fehlerbilder von Linear-/LDO-Reglern und Schaltreglern (Buck, Boost, Buck-Boost, isolierte SMPS) für die systematische Diagnose."
evidence_basis:
  - physics_calculation
  - manufacturer_application_note
  - multiple_independent_sources
safety_level: mixed_signal
related_components:
  - comp_regulators_opamps_ics
  - comp_smps_and_power_stages
  - comp_capacitors
  - comp_inductors_transformers_fuses
related_measurements:
  - measurement_dc_voltage_rail_001
  - measurement_voltage_drop_003
  - measurement_dc_current_series_004
  - measurement_esr_010
  - measurement_ripple_oscilloscope_012
related_architectures: []
source_references:
  - SRC-AN-TI-SBVA094
  - SRC-AN-ADI-SMPS-LAB
  - SRC-AN-ADI-AN1144
  - SRC-AN-MICROCHIP-AN27
  - SRC-GH-SMPS-GUIDE
  - SRC-GH-PSU-TESTS
last_reviewed: "2026-11-19"
---

# Spannungsregelung: Linear- und LDO-Regler im Vergleich zu getakteten Schaltreglern

## 1. Grundprinzip der Spannungsregelung

Eine Spannungsregelung hält eine Ausgangsspannung $U_{\text{out}}$ trotz Änderungen der Eingangsspannung $U_{\text{in}}$ und des Laststroms $I_{\text{out}}$ innerhalb definierter Toleranzen konstant. Dazu arbeiten nahezu alle Regler mit einer geschlossenen **Regelschleife (Feedback Loop)**:

1. **Interne Referenzspannung ($U_{\text{ref}}$):** Präzise, temperaturstabile Referenz im Regler-IC.
2. **Rückkopplung (Feedback, FB):** Ein Spannungsteiler (intern bei Festspannungsreglern oder extern bei einstellbaren Reglern) bildet einen definierten Bruchteil von $U_{\text{out}}$ ab.
3. **Fehlerverstärker (Error Amplifier):** Vergleicht $U_{\text{FB}}$ mit $U_{\text{ref}}$ und steuert das Stellglied nach, bis $U_{\text{FB}} \approx U_{\text{ref}}$.

### Wichtige Bewertungsgrößen (`SRC-GH-PSU-TESTS`, `SRC-AN-TI-SBVA094`)
- **Netzregelung (Line Regulation):** Änderung von $U_{\text{out}}$ bei Variation von $U_{\text{in}}$ (bei konstanter Last).
- **Lastregelung (Load Regulation):** Änderung von $U_{\text{out}}$ zwischen Leerlauf/Mindestlast und Nennlast.
- **Wirkungsgrad ($\eta$):** $\eta = \frac{P_{\text{out}}}{P_{\text{in}}} = \frac{U_{\text{out}} \cdot I_{\text{out}}}{U_{\text{in}} \cdot I_{\text{in}}}$.
- **PSRR (Power Supply Rejection Ratio):** Fähigkeit eines Reglers, eingangsseitige Restwelligkeit (Ripple) frequenzabhängig zu unterdrücken.

---

## 2. Linear- und LDO-Regler

### 2.1 Funktionsweise
Ein Linearregler wirkt wie ein automatisch nachgeführter variabler Serienwiderstand (Längstransistor: BJT oder MOSFET) zwischen Eingang und Ausgang. Er kann die Ausgangsspannung **ausschließlich absenken** ($U_{\text{in}} > U_{\text{out}}$).

- **Dropout-Spannung ($U_{\text{DO}}$):** Minimale erforderliche Spannungsdifferenz $U_{\text{in}} - U_{\text{out}}$, damit der Regler überhaupt noch regeln kann.
  - Standard-Linearregler benötigen oft deutlich größere Spannungsreserven als **LDO-Regler (Low-Dropout)**; der konkrete Wert ist stets ein **Datenblattwert** des verbauten ICs (und abhängig von Laststrom und Temperatur).
  - Sinkt $U_{\text{in}}$ unter $U_{\text{out,soll}} + U_{\text{DO}}$, fällt der Regler aus der Regelung: $U_{\text{out}}$ folgt $U_{\text{in}}$ mit Abstand $U_{\text{DO}}$, und die Störunterdrückung (PSRR) bricht stark ein (`SRC-AN-TI-SBVA094`).

### 2.2 Verlustleistung und thermisches Verhalten
Da Eingangsstrom und Ausgangsstrom bis auf den geringen Eigenstrom ($I_Q$) nahezu gleich sind, gilt näherungsweise:

$$P_V \approx (U_{\text{in}} - U_{\text{out}}) \cdot I_{\text{out}} + U_{\text{in}} \cdot I_Q$$

**Rechenbeispiel (Berechneter Wert – kein universeller Sollwert):**
Regelt ein Linearregler von $U_{\text{in}} = 12\ \text{V}$ auf $U_{\text{out}} = 5\ \text{V}$ bei einem Laststrom von $I_{\text{out}} = 0{,}5\ \text{A}$ (bei vernachlässigbarem $I_Q$), setzt er

$$P_V \approx (12\ \text{V} - 5\ \text{V}) \cdot 0{,}5\ \text{A} = 3{,}5\ \text{W}$$

als Wärme um – das entspricht einem Wirkungsgrad von nur etwa $41{,}7\ \%$. Ohne geeignete Kühlung erreicht ein kleines SMD-Gehäuse rasch seine thermische Abschaltschwelle.

### 2.3 Stabilität und typische Fehlerbilder bei Linear-/LDO-Reglern
- **Ausgangskondensator & ESR-Fenster:** Viele klassische LDOs benötigen am Ausgang einen Kondensator mit definierter Kapazität *und* einem ESR innerhalb eines Datenblatt-Fensters, um stabil zu bleiben. Ein ausgetrockneter Elko (zu hoher ESR) oder ein ungeeigneter Austausch durch extrem niederohmige MLCCs bei älteren LDO-Typen kann zu Regelschwingungen führen (`SRC-AN-TI-SBVA094`).
- **Typische reale Fehlerbilder:**
  - *Ausgang = 0 V:* Fehlende Eingangsspannung, Enable-Pin (EN) nicht aktiv, interner Kurzschluss oder nachgeschalteter Lastkurzschluss (Strombegrenzung / Foldback aktiv), thermische Abschaltung.
  - *Ausgang ≈ Eingang ($U_{\text{out}} \approx U_{\text{in}}$):* Längstransistor im Regler legiert/durchgeschlagen (schwere Überspannungsgefahr für nachgeschaltete ICs!) oder fehlende Masseverbindung am GND-Pin des Reglers (Regler „schwimmt“ hoch).
  - *Ausgang schwingt oder bricht unter Last ein:* Zu niedrige Eingangsspannung (Dropout unterschritten), gealterter Eingangs-/Ausgangskondensator, überhöhter Laststrom oder kalte Lötstelle am Feedback-Teiler.

---

## 3. Getaktete Schaltregler (Switch-Mode Power Supplies / DC-DC-Wandler)

### 3.1 Funktionsweise
Statt überschüssige Energie kontinuierlich zu verheizen, schaltet ein Schaltregler einen Leistungstransistor (meist MOSFET) periodisch mit hoher Frequenz vollständig **ein** (geringer Spannungsabfall) und vollständig **aus** (kein Strom). Ein magnetischer Energiespeicher (Induktivität oder Transformator) und Ausgangskondensatoren glätten die gepulste Energie zu einer geregelten Gleichspannung. Die Regelung erfolgt meist über **Pulsweitenmodulation (PWM)** – also die Anpassung des Tastverhältnisses $D = t_{\text{on}} / T$ – oder bei kleiner Last über Pulsfrequenzmodulation (PFM / Burst-Mode).

### 3.2 Grundtopologien
- **Buck (Abwärtswandler):** $U_{\text{out}} < U_{\text{in}}$. Ideales Tastverhältnis im kontinuierlichen Betrieb (CCM): $D \approx U_{\text{out}} / U_{\text{in}}$.
- **Boost (Aufwärtswandler):** $U_{\text{out}} > U_{\text{in}}$. Ideales Tastverhältnis im CCM: $D \approx 1 - U_{\text{in}} / U_{\text{out}}$. **Achtung bei der Diagnose:** Beim klassischen Boost-Wandler besteht über Induktivität und Diode ein direkter DC-Pfad von $U_{\text{in}}$ nach $U_{\text{out}}$; bei abgeschaltetem Regler liegt am Ausgang daher oft noch etwa $U_{\text{in}} - U_F$ an, nicht 0 V!
- **Buck-Boost / SEPIC / Invertierend:** Ausgangsspannung kann größer, kleiner oder invertiert gegenüber $U_{\text{in}}$ sein.
- **Isolierte Schaltnetzteile (z. B. Flyback, Forward, Halb-/Vollbrücke):** Nutzen einen Transformator zur galvanischen Trennung zwischen Primär- und Sekundärseite sowie typischerweise einen Optokoppler (mit Referenz-IC wie z. B. TL431, schaltungsabhängig) oder eine Hilfswicklung für die Rückkopplung (`SRC-GH-SMPS-GUIDE`, `SRC-AN-MICROCHIP-AN27`).

### 3.3 Direkter Vergleich für die Diagnostik

| Kriterium | Linear- / LDO-Regler | Getakteter Schaltregler (DC-DC / SMPS) |
|---|---|---|
| Spannungsrichtung | Nur Abwärts ($U_{\text{out}} < U_{\text{in}}$) | Abwärts, Aufwärts, Invertierend, galvanisch isoliert |
| Wirkungsgrad | Niedrig bei großer Differenz $U_{\text{in}} - U_{\text{out}}$ | Hoch (deutlich geringere Verlustleistung bei hohen Strömen) |
| Ausgangs-Ripple / EMV | Sehr gering (ideal für rauscharme Analog-/Sensorstufen) | Systembedingter Schalt-Ripple und Schaltflankenstörungen |
| Typische Fehlerursachen | Überhitzung, fehlende Masse am GND-Pin, Längstransistor-Schluss, falscher/gealterter Ausgangskondensator | Gealterte Ausgangs-/Hilfsversorgungs-Elkos (hoher ESR), defekter Schalt-MOSFET, Bootstrap-/Gate-Treiber-Fehler, fehlerhaftes Feedback (Optokoppler/Teiler), Hiccup-Schutzmodus bei Sekundärkurzschluss |
| Erste Diagnosewerkzeuge | DMM (V DC an IN, OUT, EN, GND, FB), Temperaturprüfung | DMM (IN, OUT, EN, FB, Rail-Widerstand stromlos) + Oszilloskop (Schaltknoten SW, Ausgangs-Ripple) + ESR-Prüfung |

---

## 4. Diagnostische Unterscheidung: Reglerdefekt vs. Umfeldproblem

Ein Regler mit fehlender oder falscher Ausgangsspannung darf **nicht** reflexartig ausgetauscht werden. Folgende Prüfkette trennt die Ursachen eindeutig (`SRC-AN-TI-SBVA094`, `SRC-AN-MICROCHIP-AN27`):

1. **Eingangsspannung prüfen (`measurement_dc_voltage_rail_001`):** Ist $U_{\text{in}}$ stabil und oberhalb der minimalen Eingangsspannung (bzw. $U_{\text{out}} + U_{\text{DO}}$ bei LDOs) – auch **unter Last**?
2. **Freigabe- und Steuerpins prüfen:** Verfügt der Regler über einen `EN`-/`SHDN`-Pin (laut Datenblatt)? Ist er aktiv?
3. **Masse- und Feedback-Bezug prüfen:** Hat der GND-Pin des Reglers sauber 0 V gegen die lokale Bezugsmasse (`measurement_voltage_drop_003`)? Ist der Feedback-Spannungsteiler intakt und plausibel?
4. **Lastseitig auf Überlast/Kurzschluss prüfen:** Gerät spannungsfrei schalten, entladen und Ausgangsschiene prüfen – oder Last (wenn architektonisch trennbar) isolieren. Periodisches Anlaufen und Abschalten (Ticken / schwankende Ausgangsspannung) ist ein klassisches Zeichen für einen **Hiccup-/Überstrom-Schutzmodus** oder eine einbrechende Controller-Hilfsversorgung ($V_{\text{CC}}$) – nicht automatisch für einen defekten Regler-IC.
5. **Dynamik und Filterung prüfen:** Bei scheinbar richtiger DC-Spannung aber instabilem Gerät Ausgangs-Ripple mit kurzer Massefeder am Oszilloskop messen (`measurement_ripple_oscilloscope_012`) und Elkos auf ESR prüfen (`measurement_esr_010`).

---

## 5. Einordnung der Werte und Quellenbezug

- Alle Gleichungen ($P_V$, $\eta$, Tastverhältnisse im idealen CCM) sind **physikalische Ableitungen (`physics_calculation`)**.
- Das Zahlenbeispiel zum Linearregler (12 V → 5 V bei 0,5 A → 3,5 W) ist ein **berechnetes Rechenbeispiel**, kein universeller Gerätewert.
- Konkrete Zielspannungen, Dropout-Werte, zulässige ESR-Fenster, Schaltfrequenzen, Pinbelegungen (`EN`, `FB`, `PG`, `SW`) und Schutzschwellen müssen **immer** aus dem Datenblatt des tatsächlich verbauten Reglers bzw. dem Geräteschaltplan entnommen werden.
- Quellenreferenzen: `SRC-AN-TI-SBVA094`, `SRC-AN-ADI-SMPS-LAB`, `SRC-AN-ADI-AN1144`, `SRC-AN-MICROCHIP-AN27`, `SRC-GH-SMPS-GUIDE`, `SRC-GH-PSU-TESTS`.
