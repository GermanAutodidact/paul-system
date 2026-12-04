---
id: fund_grounds_dividers_signals
title: "Massekonzepte, Bezugspotenziale, Spannungsteiler, Pull-up/Pull-down, Signale und Betriebszustände"
category: electrical_fundamentals
status: verified
summary: "Bezugspotenziale und Massearchitekturen, unbelastete und belastete Spannungsteiler, Pull-up-/Pull-down-Widerstände, analoge und digitale Signale sowie die Bedeutung definierter Betriebszustände in der Elektronikdiagnostik."
evidence_basis:
  - physics_calculation
  - manufacturer_application_note
  - multiple_independent_sources
safety_level: mixed_signal
related_components:
  - comp_resistors_and_potentiometers
  - comp_regulators_opamps_ics
  - comp_load_cells_and_wheatstone_bridges
related_measurements:
  - measurement_dc_voltage_rail_001
  - measurement_voltage_drop_003
  - measurement_resistance_incircuit_005
  - measurement_load_cell_bridge_013
related_architectures: []
source_references:
  - SRC-AN-TI-SBVA094
  - SRC-AN-TI-SLYP163
  - SRC-STD-HBM-WHEATSTONE
  - SRC-GH-BDFIX
  - SRC-GH-CIRCUITLENS
  - SRC-GH-PSU-TESTS
last_reviewed: "2026-11-19"
---

# Massekonzepte, Bezugspotenziale, Spannungsteiler, Pull-up/Pull-down, Signale und Betriebszustände

## 1. Massekonzepte und Bezugspotenziale

„Masse“ (GND) ist kein absolutes physikalisches Nullpotenzial, sondern ein **vereinbarter gemeinsamer Bezugsknoten** innerhalb einer Potenzialdomäne. Fehlerhafte Annahmen über den richtigen Bezugspunkt gehören zu den häufigsten Ursachen für falsche Messwerte und zerstörte Geräte.

### 1.1 Typische Masse- und Potenzialdomänen in realen Geräten
- **Primärmasse („Hot Ground“) vs. Sekundärmasse („Cold Ground“):** In galvanisch getrennten Schaltnetzteilen sind beide Seiten durch Transformator und Optokoppler elektrisch getrennt. Primär-GND liegt über den Gleichrichter direkt auf Netzpotenzial! Eine Messung an einem Sekundärpunkt gegen Primär-GND ist fachlich sinnlos und potenziell lebensgefährlich.
- **Schutzleiter (PE / Earth) vs. Schaltungsmasse (GND):** PE dient dem Personenschutz und ist über das Netz mit dem Erdpotenzial verbunden. Schaltungsmasse kann (muss aber nicht!) mit PE verbunden sein – bei Geräten der Schutzklasse II (doppelt isoliert) ist Sekundär-GND potenzialfrei (ggf. kapazitiv über Y-Entstörkondensator gekoppelt).
- **Leistungsmasse (PGND) vs. Signal-/Analogmasse (AGND/SGND):** Hohe, pulsierende Ströme in Leistungsstufen (Motortreiber, Schaltregler) erzeugen über reale Leiterbahnwiderstände Spannungsabfälle (Ground Offset / Ground Bounce). Werden empfindliche Sensoren (z. B. Wägezellen im Millivoltbereich) oder Feedback-Teiler an einen stark stromdurchflossenen PGND-Abschnitt angeschlossen, verfälscht dieser Spannungsabfall das Mess- oder Regelsignal (`SRC-AN-TI-SBVA094`, `SRC-AN-TI-SLYP163`). Deshalb werden PGND und AGND oft getrennt geroutet und nur an einem definierten **Sternpunkt** (oder über eine definierte Brücke) verbunden.
- **Virtuelle Masse:** In Schaltungen mit einfacher Versorgungsspannung (Single-Supply) werden analoge Signale häufig um ein künstliches Mittelpotenzial (z. B. $U_{\text{CC}}/2$) zentriert. Messwerte gegen GND liegen dort planmäßig nicht bei 0 V, sondern nahe diesem Offset-Potenzial.

### 1.2 Diagnostische Konsequenzen
- **Bezugspunkt immer dokumentieren:** Zu jeder Spannungsmessung gehört explizit *wo* die schwarze Messleitung (COM) lag (z. B. Sekundär-GND am Ausgangselko, nicht pauschal „Gehäuse“).
- **Ground-Offset prüfen:** Besteht Verdacht auf eine schlechte Masseverbindung (z. B. korrodierter Massestecker, gebrochener Massepin, Drift bei Lastwechsel), misst man direkt die Spannungsdifferenz zwischen zwei eigentlich verbundenen Massepunkten unter Last ([`measurement_voltage_drop_003`](../../diagnostics/measurement_procedures/procedures.yaml)). Jeder nennenswerte Spannungsabfall im mV- bis V-Bereich weist auf einen fehlerhaften Rückleiter hin (`SRC-GH-PSU-TESTS`).
- **Kelvin-Bezug (4-Leiter-Prinzip):** Bei präzisen Strom-Shunts oder hochauflösenden Sensorbrücken führen separate Messleitungen (Sense) direkt an den Messpunkt, damit der Laststrom nicht über die Messleitung fließt (`SRC-AN-TI-SBVA094`).

---

## 2. Spannungsteiler (unbelastet und belastet)

### 2.1 Unbelasteter Spannungsteiler
Zwei in Serie geschaltete Widerstände $R_1$ (oben, zur Quelle $U_{\text{in}}$) und $R_2$ (unten, gegen Bezugspunkt) teilen die Spannung im Verhältnis der Widerstände:

$$U_{\text{out}} = U_{\text{in}} \cdot \frac{R_2}{R_1 + R_2}$$

**Typische Einsatzbereiche:** Feedback-Netzwerke an Spannungsreglern, Messbereichsanpassung vor ADC-Eingängen, Arbeitspunkteinstellung von Verstärkern, Spannungsüberwachung (UVLO / Power-Good).

### 2.2 Belasteter Spannungsteiler und Quellenwiderstand
Aus Sicht einer nachgeschalteten Last (oder eines angeschlossenen Messgeräts mit Innenwiderstand $R_{\text{Mess}}$) hat der Teiler einen wirksamen Innenwiderstand (Thévenin-Widerstand):

$$R_{\text{th}} = R_1 \parallel R_2 = \frac{R_1 \cdot R_2}{R_1 + R_2}$$

Die Last $R_{\text{Last}}$ liegt parallel zu $R_2$, sodass der effektive untere Widerstand $R_{2,\text{eff}} = R_2 \parallel R_{\text{Last}}$ kleiner wird – die Ausgangsspannung sinkt.

**Rechenbeispiel (Berechneter Wert – kein universeller Sollwert):**
Ein sehr hochohmiger Spannungsteiler aus $R_1 = 10\ \text{M}\Omega$ und $R_2 = 10\ \text{M}\Omega$ an $U_{\text{in}} = 10\ \text{V}$ liefert unbelastet rechnerisch $U_{\text{out}} = 5{,}0\ \text{V}$. Misst man ihn mit einem Standard-DMM ($R_{\text{Mess}} = 10\ \text{M}\Omega$), entsteht $R_{2,\text{eff}} = 10\ \text{M}\Omega \parallel 10\ \text{M}\Omega = 5\ \text{M}\Omega$. Das DMM zeigt dann statt 5,0 V nur noch:

$$U_{\text{Mess}} = 10\ \text{V} \cdot \frac{5\ \text{M}\Omega}{10\ \text{M}\Omega + 5\ \text{M}\Omega} \approx 3{,}33\ \text{V}$$

**Diagnostischer Nutzen:**
- **Messfehler erkennen:** An hochohmigen Knoten (z. B. Feedback-Knoten, Batterie-Sense, Fotodioden, Piezo-Eingängen) kann das Multimeter selbst die Spannung herunterziehen oder einen Regler aus dem Takt bringen!
- **Fehlerbilder im Feedback-Teiler:**
  - Ist $R_2$ (unterer Widerstand gegen GND) unterbrochen oder hochohmig gedriftet, steigt $U_{\text{FB}}$ scheinbar an → der Regler regelt $U_{\text{out}}$ zu **niedrig** ab.
  - Ist $R_1$ (oberer Widerstand) unterbrochen oder hochohmig, fällt $U_{\text{FB}}$ ab → der Regler versucht nachzuregeln und treibt $U_{\text{out}}$ gefährlich **zu hoch** (Überspannung!).

---

## 3. Pull-up- und Pull-down-Widerstände

### 3.1 Funktion
Hochohmige digitale Eingänge (insbesondere CMOS-Eingänge von Mikrocontrollern oder MOSFET-Gates) haben ohne definierte Anbindung ein unbestimmtes Potenzial (**Floating**). Bereits kleine Leckströme oder elektrische Felder lassen den Eingang zufällig schalten.
- **Pull-up-Widerstand:** Verbindet die Leitung über einen Widerstand mit der positiven Logikversorgung, sodass der Ruhezustand definiert „High“ ist (z. B. bei aktiv-low Reset-Leitungen, Tastern gegen Masse oder Open-Drain-/Open-Collector-Bussen wie I²C).
- **Pull-down-Widerstand:** Verbindet die Leitung mit Masse, sodass der Ruhezustand definiert „Low“ ist (z. B. an Enable-Pins oder an MOSFET-Gates, damit ein Leistungstransistor beim Systemstart sicher gesperrt bleibt, solange der Treiber noch hochohmig ist).

### 3.2 Diagnostische Bedeutung
- **Fehlender / unterbrochener Pull-up:** Ein I²C-Bus oder eine Open-Drain-`POWER_GOOD`-Leitung bleibt dauerhaft auf 0 V, obwohl kein Kurzschluss vorliegt.
- **Dauerhaft heruntergezogene Leitung trotz intaktem Pull-up:** Ein Busteilnehmer, eine Schutzdiode oder ein defekter IC-Pin zieht die Leitung aktiv oder per Kurzschluss nach Masse. Über den Spannungsabfall am Pull-up-Widerstand lässt sich direkt erkennen, ob Strom durch ihn fließt ($U_{\text{Pull-up}} \approx U_{\text{Supply}}$ bei Kurzschluss nach GND).
- **Offener Gate-Pulldown an einem Leistungs-MOSFET:** Kann zum ungewollten Einschalten des MOSFETs beim Einschalten der Versorgungsspannung führen.

---

## 4. Analoge und digitale Signale

### 4.1 Analoge Signale
- **Merkmal:** Kontinuierlicher Spannungs- oder Stromverlauf, der direkt eine physikalische Größe repräsentiert (z. B. Brückenspannung einer Wägezelle, Temperatursensorspannung, Strom-Shunt-Signal).
- **Single-Ended vs. Differenziell:**
  - *Single-Ended:* Spannung zwischen einer Signalleitung und lokaler Masse (empfindlicher gegen Ground-Offset und Störungen).
  - *Differenziell:* Information liegt in der Spannungsdifferenz zweier Leitungen ($U_{\text{diff}} = U_{S+} - U_{S-}$), z. B. bei Wheatstone-Brücken in Feinwaagen (`SRC-AN-TI-SLYP163`, `SRC-STD-HBM-WHEATSTONE`). Störungen, die beide Leitungen gleichermaßen treffen (Gleichtakt / Common Mode), werden durch einen Instrumentenverstärker weitgehend unterdrückt.
- **Ratiometrische Messung:** Wird ein Sensor (z. B. DMS-Brücke oder Potentiometer) aus derselben Referenzspannung gespeist wie der ADC, kürzen sich geringe Driften der Versorgungsspannung rechnerisch heraus (`SRC-AN-TI-SLYP163`). Fehlt diese gemeinsame Referenz oder bricht die Erregerspannung ein, kippt die gesamte Messkette ([`measurement_load_cell_bridge_013`](../../diagnostics/measurement_procedures/procedures.yaml)).

### 4.2 Digitale Signale
- **Merkmal:** Diskrete Logikzustände („Low“ / „High“), definiert durch logikfamilien- und versorgungsspannungsabhängige Schaltschwellen ($V_{\text{IL}}$, $V_{\text{IH}}$, $V_{\text{OL}}$, $V_{\text{OH}}$ – stets **Datenblattwerte** des konkreten ICs!).
- **Verbotener Übergangsbereich:** Ein Signal, das dauerhaft „in der Mitte“ zwischen Low und High liegt, deutet auf einen Buskonflikt (zwei Ausgänge treiben gegeneinander), einen fehlenden Pull-up/Pull-down, eine überlastete Treiberstufe oder ein schnelles Wechselsignal (Takt/PWM/Datenbus) hin, das ein DMM im DC-Modus nur als zeitlichen Mittelwert anzeigt!
- **DMM-Grenze bei Digitalsignalen:** Ein Multimeter im DC-Modus kann statische Steuerpegel (`ENABLE`, `RESET`, `POWER_GOOD`) gut prüfen, aber schnelle serielle Daten (SPI, I²C, UART), PWM oder Quarztakte nicht zuverlässig auflösen – hierfür sind Logikanalysator oder Oszilloskop erforderlich.

---

## 5. Signalverarbeitung und Betriebszustände

Ein Messwert ohne bekannten **Betriebszustand** ist diagnostisch oft wertlos (`SRC-GH-BDFIX`, `SRC-GH-CIRCUITLENS`). Viele Schienen und Signale existieren erst in bestimmten Zuständen der Einschaltsequenz:

1. **Ausgeschaltet & entladen (De-energized):** Zulässiger Zustand für Widerstands-, Durchgangs-, Dioden-, Kapazitäts- und ESR-Messungen.
2. **Standby / Bereitschaft:** Oft sind nur Hilfs- und Always-On-Schienen (z. B. für Einschaltlogik oder Standby-Controller) aktiv; Haupt- oder Leistungsschienen stehen planmäßig auf 0 V.
3. **Einschaltsequenz (Power-Up / Sequencing):** Versorgungsschienen laufen gestaffelt hoch; erst wenn `POWER_GOOD` erfüllt ist, wird `RESET` freigegeben und der Taktoszillator/Controller startet.
4. **Normal- / Leerlaufbetrieb:** Alle regulären Versorgungsschienen aktiv, minimale Last. Manche Fehler (z. B. hoher Übergangswiderstand, ausgetrocknete Elkos, thermische Drift) treten hier noch nicht auf.
5. **Voll- bzw. Funktionslast (z. B. Motor läuft, Heizung aktiv, Prüfgewicht auf Waage):** Zeigt Spannungseinbrüche, Überhitzung, Regelinstabilität oder Strombegrenzung.
6. **Schutz- / Fehlerzustand (Fault / Latched / Hiccup):** Eine Schutzschaltung (OCP, OVP, OTP, UVLO) hat gezielt abgeschaltet. Die Ursache kann eine echte Überlast *oder* eine fehlkalibrierte/defekte Schutzüberwachung sein.

**Grundregel für die Werkstatt-KI:** Vor jeder Interpretation eines gemessenen „0 V“- oder „abweichenden“ Signals muss geprüft werden, ob dieses Signal im aktuellen Betriebszustand überhaupt aktiv sein *muss*.

---

## 6. Einordnung der Werte und Quellenbezug

- Die Formeln für Spannungsteiler und Thévenin-Innenwiderstand sind **physikalische Gesetzmäßigkeiten (`physics_calculation`)**.
- Das Rechenbeispiel (10 MΩ / 10 MΩ Teiler an 10 V belastet durch 10 MΩ DMM → 3,33 V) ist ein **berechnetes Rechenbeispiel**.
- Konkrete Logikschwellen, Versorgungsspannungen, Pull-up-Werte, Einschaltsequenzen und Betriebszustands-Tabellen sind strikt **geräte- und bauteilabhängig** (Datenblatt / Schaltplan).
- Quellenreferenzen: `SRC-AN-TI-SBVA094`, `SRC-AN-TI-SLYP163`, `SRC-STD-HBM-WHEATSTONE`, `SRC-GH-BDFIX`, `SRC-GH-CIRCUITLENS`, `SRC-GH-PSU-TESTS`.
