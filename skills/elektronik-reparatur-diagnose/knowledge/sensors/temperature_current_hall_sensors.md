---
id: comp_temperature_current_hall_sensors
title: "Temperatur-, Strom- und Hall-Sensoren"
category: sensors
component_family: "Physikalische Messaufnehmer (NTC, PTC, PT100/PT1000, Thermoelemente, Strom-Shunts, Stromwandler, Hall-Strom- und Magnetfeldsensoren)"
status: verified
summary: "Systematische Bauteildiagnostik für Temperatursensoren (NTC/PTC/RTD/Thermoelement), Stromsensoren/Shunts und digitale wie lineare Hall-Sensoren mit klarer Trennung von Sensor, Versorgung und Auswerteelektronik."
evidence_basis:
  - manufacturer_datasheet
  - manufacturer_application_note
  - physics_calculation
  - multiple_independent_sources
safety_level: mixed_signal
terminals:
  - "Zwei Sensoranschlüsse (NTC, PTC, 2-Leiter-RTD, Thermoelement +/-, 2-Leiter-Shunt)"
  - "3-/4-Leiter-Anschlüsse bei Präzisions-RTDs (PT100/PT1000) und 4-Leiter-Kelvin-Shunts (Force+/Force-, Sense+/Sense-)"
  - "Versorgung (V_CC / V_DD), Masse (GND) und Ausgang (OUT / V_OUT) bei aktiven Hall- und Stromsensoren"
typical_failure_modes:
  - "Unterbrechung oder Kabelbruch bei Temperatursensoren (stecker-/kabelnah, thermische Versprödung) -> Steuerung meldet Extremtemperatur oder Fehlercode"
  - "Widerstandsdrift durch Feuchtigkeit, Alterung oder thermische Überlastung bei NTC-/PTC-Sensoren (plausible, aber falsch verschobene Temperaturanzeige)"
  - "Thermospannungs- und Kaltstellenfehler bei Thermoelementen durch oxidierte Kontakte, falsche Verlängerungsleitungen oder defekte Kaltstellenkompensation"
  - "Hochohmige Drift, Riss oder durchgebrannter Strommess-Shunt (oft als Folgeschaden eines Kurzschlusses) sowie verfälschte Strommessung durch defekte Kelvin-Masseführung"
  - "Fehlender Schaltpegel an Open-Drain-Hall-Sensoren durch unterbrochenen Pull-up-Widerstand, fehlende Sensorversorgung oder defekten Magneten/zu großen Luftspalt"
  - "Verschobener Ruhepunkt (Zero-Current-Offset) oder Ausfall der internen Elektronik bei linearen Hall- und Hall-Stromsensoren"
in_circuit_test_limits: "Bei passiven Sensoren (NTC, PTC, RTD) verfälschen der Pull-up-/Brückenwiderstand und Schutzdioden der Auswerteschaltung die In-Circuit-Widerstandsmessung. Bei Thermoelementen misst ein normales DMM im mV-Bereich nur die Differenztemperatur zwischen Messspitze und DMM-Anschlussklemmen (ohne Kaltstellenkompensation). Aktive Hall- und Stromsensoren lassen sich stromlos nicht funktional prüfen, sondern erfordern eine Versorgung und gezielte magnetische bzw. Strom-Stimulation."
related_measurements:
  - measurement_dc_voltage_rail_001
  - measurement_voltage_drop_003
  - measurement_dc_current_series_004
  - measurement_resistance_incircuit_005
  - measurement_resistance_isolated_006
  - measurement_continuity_007
source_references:
  - SRC-AN-TI-SBVA094
  - SRC-AN-TI-SLYP163
  - SRC-STD-IEC61010-FLUKE
  - SRC-GH-DEADBOARD
  - SRC-GH-CIRCUITLENS
last_reviewed: "2026-11-19"
---

# Temperatur-, Strom- und Hall-Sensoren

## 1. Funktion und physikalisches Prinzip

Sensoren übersetzen nichtelektrische Größen (Temperatur, Magnetfeld) oder schwer direkt messbare Betriebsgrößen (hohe Ströme) in auswertbare Widerstände, Spannungen oder digitale Schaltsignale.

### Temperatursensoren
- **NTC-Thermistor (Negative Temperature Coefficient):** Halbleiter-Widerstand, dessen Widerstand mit steigender Temperatur **nichtlinear stark abnimmt**. Charakterisiert durch Nennwiderstand bei 25 °C ($R_{25}$) und Materialkonstante ($B$-Wert) bzw. Steinhart-Hart-Koeffizienten. *Abgrenzung:* Leistungs-NTCs im Netzeingang dienen der Einschaltstrombegrenzung, nicht der präzisen Temperaturmessung!
- **PTC-Thermistor (Positive Temperature Coefficient):** Widerstand steigt mit der Temperatur — entweder näherungsweise linear (Silizium-Mess-PTCs) oder ab einer Nenntemperatur sprunghaft steil (Keramik-Schalt-PTCs für Übertemperaturschutz von Motorwicklungen).
- **RTD / Platin-Widerstandssensoren (z. B. PT100, PT1000):** Sehr stabile, nahezu lineare metallische Widerstände mit positivem Temperaturkoeffizienten (z. B. genormter Nennwert bei 0 °C gemäß IEC 60751: 100 Ω bei PT100 bzw. 1000 Ω bei PT1000). Wegen des kleinen Widerstands und geringer Widerstandsänderung pro Kelvin werden PT100-Sensoren für präzise Messungen häufig in **3- oder 4-Leiter-Technik** angeschlossen, um Leitungswiderstände zu kompensieren.
- **Thermoelemente (z. B. Typ K, J, T):** Zwei an der Messstelle verschweißte unterschiedliche Metalle erzeugen nach dem **Seebeck-Effekt** eine sehr kleine Spannung (im Bereich weniger zehn Mikrovolt pro Kelvin), die proportional zur **Temperaturdifferenz** zwischen Messspitze (Heißstelle) und Anschlussklemme (Kaltstelle) ist. Die Elektronik benötigt daher stets eine **Kaltstellenkompensation (CJC)**.

### Stromsensoren und Shunts
- **Strommess-Shunts:** Sehr niederohmige, temperaturstabile Präzisionswiderstände im Strompfad. Der Strom wird über den Spannungsabfall $U = I \cdot R_\text{shunt}$ erfasst und meist über einen Strommessverstärker (Low-Side- oder High-Side-Current-Sense) verstärkt. Eine saubere **4-Leiter-Kelvin-Führung** direkt von den Shunt-Pads verhindert Messfehler durch Leiterbahn- und Lötstellenwiderstände (`SRC-AN-TI-SBVA094`).
- **Stromwandler (CT — Current Transformer):** Transformatoren für **Wechselstrom (AC)** mit galvanischer Trennung. **Sicherheitsregel:** Die Sekundärwicklung eines Stromwandlers darf unter Primärstrom **niemals offen** betrieben werden (Lebens- und Zerstörungsgefahr durch sehr hohe induzierte Spannungen — immer über Bürdenwiderstand abgeschlossen!).
- **Hall-basierte Stromsensoren:** Erfassen das zum Strom proportionale Magnetfeld galvanisch getrennt (für DC und AC geeignet) und geben eine proportionale analoge Spannung aus.

### Hall-Sensoren (Magnetfeldsensoren)
- **Hall-Effekt:** Ein stromdurchflossener Halbleiter erzeugt senkrecht zu Strom und Magnetfeld eine Hall-Spannung. Integrierte Hall-ICs enthalten Verstärker, Temperaturkompensation und Ausgangsstufe:
  - *Digitale Hall-Schalter (unipolar, bipolar, latching / verriegelnd):* Schalten bei definierten Flussdichte-Schwellen ($B_\text{OP}$, $B_\text{RP}$) ihren Ausgang um — sehr häufig als **Open-Drain / Open-Collector** (erfordert externen Pull-up-Widerstand!).
  - *Lineare / ratiometrische Hall-Sensoren:* Geben eine analoge Ausgangsspannung proportional zur magnetischen Flussdichte aus (ohne Magnetfeld typischerweise eine Ruhespannung nahe $\frac{V_{CC}}{2}$ laut Datenblatt).

## 2. Einsatzbereiche in realen Geräten

- **Temperatursensoren:** Akkupacks und Ladegeräte (NTC zur Ladefreigabe — bei fehlendem NTC startet das Laden oft bewusst nicht!), Kühlkörper- und Leistungsstufenüberwachung in Netzteilen/Invertern, Haushaltsgeräte (Kaffeemaschinen, Waschmaschinen, Backöfen, Trockner mit NTC/PT100/Thermoelement), Lötstationen und Industrieprozesse.
- **Stromsensoren / Shunts:** Zyklus-für-Zyklus-Strombegrenzung in Schaltnetzteilen, Phasenstrommessung in Motorsteuerungen/BLDC-Antrieben, Batterielade- und BMS-Überwachung, Energiemessgeräte.
- **Hall-Sensoren:** Rotorlage- und Drehzahlerfassung in BLDC-Motoren (3 Hall-Sensoren in 120°- oder 60°-Anordnung), Gasgriff-/Pedal-Sollwertgeber, Deckel-/Tür-Endschalter, Durchflussmesser (Flügelrad mit Magnet), galvanisch getrennte Stromsensoren.

## 3. Anschlüsse, Bauformen und Kennzeichnung

- **NTC / PTC / 2-Leiter-RTD:** 2 Anschlüsse, unpolarisiert. Bauformen reichen von winzigen SMD-Chips (0402/0603, optisch leicht mit Kondensatoren verwechselbar!) über Tropfen-Perlen bis zu gekapselten Metallhülsen mit Anschlusskabel.
- **3-/4-Leiter-RTD:** Farbcodierte Leiterpaare (z. B. 2× rot + 1× weiß bei 3-Leiter-PT100 — Belegung stets durch Messung und Datenblatt prüfen).
- **Thermoelemente:** **Polarisiert** (`+` und `-` bzw. spezifische Legierungen); dürfen nur mit passenden Ausgleichsleitungen und Steckverbindern verlängert werden.
- **Hall-Sensoren:** Meist 3 Pins (`V_CC`, `GND`, `OUT` in SOT-23, TO-92 / SIP-3) — **Pinbelegung variiert je nach Hersteller und Bauform**, zwingend im Datenblatt nachschlagen!
- **Integrierte Hall-Stromsensoren:** Getrennte, kräftige Strompfad-Pins (`IP+`, `IP-`) und galvanisch getrennte Logikpins (`V_CC`, `GND`, `V_IOUT`, ggf. Filterpin).

## 4. Elektrische Eigenschaften und Datenblattparameter

> [!IMPORTANT]
> Widerstandskennlinien von NTCs ($R_{25}$ und $B$-Wert), Schaltschwellen von PTCs, Typen von Thermoelementen (K, J, T, ...), Shunt-Widerstandswerte sowie Hall-Empfindlichkeiten (mV/mT bzw. mV/A) und Ausgangstypen (Open-Drain vs. Push-Pull) sind streng bauteilabhängig. Keine pauschalen Sollwerte annehmen — stets Datenblatt oder Schaltplan zugrunde legen (`datasheet_value`).

Wichtige Datenblattgrößen:
- **NTC/PTC/RTD:** Nennwiderstand bei Bezugstemperatur (z. B. 25 °C bei NTC, 0 °C bei PT100/PT1000), Toleranz, Kennlinientabelle, maximal zulässiger Messstrom (Vermeidung von **Eigenerwärmung**!).
- **Thermoelement:** Typ (z. B. K: NiCr-Ni), Thermospannungstabelle, zulässiger Temperaturbereich.
- **Shunt / Stromsensor:** Nennwiderstand, Toleranz, TCR, Dauer- und Impulsverlustleistung bzw. Empfindlichkeit (mV/A), Ruhespannung (Zero-Current-Output, oft $\approx \frac{V_{CC}}{2}$ bei bidirektionalen Typen) und Bandbreite.
- **Hall-Sensor:** Versorgungsspannungsbereich, Schaltpunkte ($B_\text{OP}$ / $B_\text{RP}$), Polarität (Nord- vs. Südpol bei unipolaren Typen; Polwechsel erforderlich bei Latching-Typen!), Ausgangstyp (Open-Drain vs. Push-Pull).

## 5. Typische Fehlerbilder und Ausfallmechanismen

1. **Kabelbruch / Kontaktkorrosion am Sensorstecker:** Häufigster Fehler bei ausgelagerten Temperatur- und Motor-Hall-Sensoren (Vibration, Hitze, Feuchtigkeit).
2. **NTC-Wertedrift oder Unterbrechung:** Ein unterbrochener NTC wird von der Steuerung je nach Spannungsteiler-Anordnung als extreme Kälte (z. B. -40 °C) oder offener Sensor erkannt -> Ladegerät verweigert Laden oder Haushaltsgerät bricht ab. Ein leicht gedrifteter NTC erzeugt falsche Solltemperaturen ohne offensichtlichen Fehlercode.
3. **Unterbrochener oder hochohmig gedrifteter Strom-Shunt:** Im Schaltnetzteil oder Motorcontroller oft ein **Folgeschaden** eines kurzgeschlossenen Leistungs-MOSFETs. Bei hochohmiger Drift löst die Überstrombegrenzung viel zu früh aus (Gerät schaltet unter geringer Last ab).
4. **Fehlerhafte Masseführung an Low-Side-Shunts:** Kalte Lötstelle oder geteilter Leistungs-Massepfad addiert parasitäre Spannungsabfälle zum Shunt-Signal (`SRC-AN-TI-SBVA094`) -> verfälschte Strommessung oder Fehlauslösung der Strombegrenzung.
5. **Hall-Sensor schaltet nicht um:** Ursachen sind oft gar nicht der Sensor selbst, sondern fehlende $V_{CC}$, fehlende Masse, unterbrochener Pull-up-Widerstand (Open-Drain!), mechanisch verschobener/entmagnetisierter Gebermagnet oder zu großer Luftspalt.
6. **Defektes Thermoelement / fehlende Kaltstellenkompensation:** Thermoelement misst `OL` (gebrochene Schweißperle) oder liefert um die Raumtemperatur versetzte Werte, wenn der CJC-Sensor an der Klemme defekt ist.

## 6. Geeignete Messverfahren

| Ziel der Prüfung | Messverfahren | Betriebszustand | Hinweis |
|---|---|---|---|
| Prüfung von Sensor-Versorgung (`V_CC`), Spannungsteiler-Ausgang, Hall-Ausgang und Stromsensor-Ruhespannung | `measurement_dc_voltage_rail_001` | Eingeschaltet | Trennt sofort zwischen fehlender Versorgung und Sensorfehler |
| Isolierte Prüfung von NTC, PTC, PT100/PT1000 und Shunts | `measurement_resistance_isolated_006` | Spannungsfrei, abgeklemmt/isoliert | Bei NTC/RTD gleichzeitig Umgebungstemperatur dokumentieren und auf plausible Änderung bei leichter Erwärmung (Handwärme) prüfen |
| Orientierende Prüfung in Schaltung (z. B. Shunt oder Sensor-Leitung gegen GND) | `measurement_resistance_incircuit_005` | Spannungsfrei | Parallelpfade (Pull-up-Widerstand, Verstärkereingang) berücksichtigen |
| Prüfung des realen Shunt-Spannungsabfalls unter Betriebsstrom | `measurement_voltage_drop_003` | Eingeschaltet unter definiertem Strom | Über $I = U_\text{shunt} / R_\text{shunt}$ gegen reale Strommessung vergleichen |
| Direkte Verifikation des Betriebsstroms (zum Abgleich eines Stromsensors) | `measurement_dc_current_series_004` | Eingeschaltet (strombegrenzt) | Prüft, ob das Ausgangssignal eines Hall-Stromsensors zum realen Strom passt |
| Durchgangsprüfung an Thermoelement, Sensorkabeln und Steckverbindern | `measurement_continuity_007` | Spannungsfrei | Ein intaktes Thermoelement ist niederohmig durchgängig (wenige Ohm je nach Länge/Drahtstärke); `OL` = Bruch |

### Praxisprüfung einzelner Sensorklassen

- **NTC / PTC / RTD:** Isolierten Widerstand bei bekannter Raumtemperatur messen und gegen die Datenblatt-Tabelle abgleichen. Anschließend Sensor leicht und kontrolliert erwärmen (z. B. Handwärme): Bei NTC muss der Widerstand deutlich und stetig **fallen**, bei PTC/RTD **steigen**.
- **Digitaler Hall-Schalter:** Versorgung $V_{CC}$ direkt am Sensor prüfen (`measurement_dc_voltage_rail_001`), dann Spannung an `OUT` gegen `GND` messen, während ein kleiner Magnet (Nord- und Südpol testen — Latching-Typen erfordern abwechselnde Polarität!) langsam an die aktive Gehäusefläche angenähert wird. Der Ausgang muss sauber zwischen Low und High (Pull-up-Spannung) umschalten.
- **Linearer Hall- / Hall-Stromsensor:** Im stromlosen bzw. feldfreien Zustand Ruhespannung an `V_OUT` gegen `GND` prüfen (mit Datenblatt vergleichen), anschließend unter definiertem Prüfstrom (`measurement_dc_current_series_004`) bzw. Magnetfeld die lineare Spannungsänderung in beide Polaritäten verifizieren.

## 7. Grenzen der Messverfahren

- **2-Leiter-Ohm-Messung an PT100 und niederohmigen Shunts:** Messleitungs- und Übergangswiderstände (oft 0,2–0,5 Ω) entsprechen bei einem PT100 bereits einem Temperaturfehler von ca. 0,5–1,3 K und machen eine 2-Leiter-Messung an einem 10-mOhm-Shunt komplett unbrauchbar! Hier sind `REL`-Nullabgleich, 4-Leiter-Kelvin-Messung oder Spannungsabfallmessung unter bekanntem Strom notwendig.
- **NTC-Einpunktmessung bei Raumtemperatur:** Ein gealterter NTC kann bei 25 °C noch halbwegs plausibel wirken, bei 90 °C Betriebstemperatur aber stark vom Datenblatt abweichen oder unter Wärmedehnung erst dann unterbrechen.
- **Thermoelement-Spannung am Standard-DMM:** Ein normales DMM ohne Thermoelement-Modus zeigt bei Raumtemperatur etwa 0,0 mV (weil Messspitze und Klemmen gleich warm sind); erst bei Erwärmung der Messspitze entsteht eine kleine Spannung im niedrigen Millivoltbereich. Korrekte Temperaturbestimmung erfordert ein geeignetes Thermoelement-Messgerät mit Kaltstellenkompensation.
- **Dynamisches Verhalten von Hall-Sensoren im BLDC-Motor:** Ein langsames DMM erkennt beim drehenden Motor nur einen Mittelwert; fehlerhafte Flanken, Aussetzer bei Drehzahl oder Phasenversatz zwischen den drei Hall-Kanälen erfordern ein Oszilloskop.

## 8. Interpretation möglicher Messergebnisse

| Beobachtetes Messergebnis | Fachliche Interpretation | Wirkung auf Hypothesenstatus |
|---|---|---|
| Isolierter NTC/RTD misst `OL` oder nahe 0 Ohm | Sensor oder Zuleitung unterbrochen bzw. kurzgeschlossen | Sensordefekt `supported` (bestätigt); Kabel/Stecker direkt am Sensor gegenprüfen |
| Isolierter NTC stimmt bei Raumtemperatur mit Datenblatt überein und ändert sich bei Wärme stetig, aber Steuerung liest falsche Temperatur | Fehler liegt im Pull-up-/Spannungsteiler, an Steckkontakten, Feuchtigkeit auf der Platine oder am ADC-Eingang | Hypothese „NTC defekt“ `weakened`; Spannung direkt am MCU/ADC-Pin prüfen (`measurement_dc_voltage_rail_001`) |
| Hall-Schalter: $V_{CC}$ korrekt, aber `OUT` bleibt bei beiden Magnetpolen dauerhaft auf ~0 V oder dauerhaft auf High | Bei dauerhaft 0 V: fehlender Pull-up, Ausgang kurzgeschlossen oder Sensor defekt. Bei dauerhaft High: fehlende Sensormasse, falscher Magnet/Abstand oder Sensor defekt | Pull-up-Widerstand und Masseverbindung prüfen; erst danach Sensor als defekt bestätigen (`supported`) |
| Hall-Stromsensor: Ruhespannung bei $I = 0\text{ A}$ weicht stark vom Datenblattwert ab oder ändert sich bei bekanntem Strom nicht | Defekte Sensor-Elektronik, fehlende Versorgung oder starkes externes Fremdmagnetfeld | Nach Ausschluss von Versorgungs- und Magnetstörung Sensordefekt `supported` |
| Shunt misst isoliert deutlich höher als Datenblattwert (oder `OL`) | Shunt thermisch überlastet/durchgebrannt -> hohe Wahrscheinlichkeit für vorgeschalteten/parallelen Halbleiterkurzschluss | Shunt-Defekt `supported`; zwingend Leistungsstufe auf Kurzschluss prüfen |
| Thermoelement misst `OL` | Schweißstelle oder Leitung unterbrochen | Sensordefekt `supported` (bestätigt) |

## 9. Typische Fehldiagnosen und Fallstricke

- **Einschaltstrom-NTC im Netzeingang mit Mess-NTC verwechseln:** Ein Leistungs-NTC am Netzeingang hat im kalten Zustand typischerweise nur wenige Ohm (z. B. einstelliger bis niedriger zweistelliger Ohmbereich) — ein völlig normaler Wert, kein Kurzschluss!
- **Open-Drain-Hall-Sensor im ausgebauten Zustand ohne Pull-up testen:** Ohne externen Pull-up-Widerstand zwischen `OUT` und `V_CC` lässt sich am Ausgang kein High-Pegel messen -> ein intakter Sensor erscheint fälschlicherweise defekt.
- **Latching-Hall-Sensor nur mit einem Magnetpol testen:** Ein verriegelnder (bipolarer/latching) Hall-Sensor (Standard in vielen BLDC-Motoren) schaltet erst wieder zurück, wenn der **entgegengesetzte Magnetpol** angenähert wird!
- **Thermoelement-Leitung mit normalem Kupferdraht flicken oder verlängern:** Erzeugt zusätzliche unerwünschte Übergangs-Thermospannungen und verfälscht die Temperaturmessung.
- **Shunt-Widerstand mit normalem Standard-Widerstand ersetzen:** Falsche Induktivität, zu hoher TCR oder unzureichende Pulsfestigkeit verfälschen die Stromregelung und brennen erneut durch.

## 10. Sinnvolle Folgemessungen

1. **Bei auffälligem Temperaturwert in der Steuerung:** Zuerst Spannung am Sensor-Spannungsteiler im Betrieb messen (`measurement_dc_voltage_rail_001`), dann Sensor abstecken und isoliert bei bekannter Temperatur prüfen (`measurement_resistance_isolated_006`).
2. **Bei defektem BLDC-Hall-Sensor:** Alle drei Hall-Kanäle im Vergleich messen (`V_CC`, `GND`, alle drei `OUT`-Signale bei langsamem Drehen des Rotors von Hand); bei fehlendem High-Pegel Pull-up-Widerstände am Controller-Eingang prüfen.
3. **Bei durchgebranntem Strom-Shunt:** Unmittelbar den zugehörigen Leistungstransistor (MOSFET/IGBT), Gate-Treiber und Strommess-Filterwiderstand zum Controller prüfen (`measurement_mosfet_static_011`, `measurement_resistance_isolated_006`).
4. **Bei Drift oder Messfehler an Shunts:** Massepotenzial direkt zwischen Shunt-Sense-Pad und Verstärker-Masse unter Last messen (`measurement_voltage_drop_003`), um Kelvin-Fehler aufzudecken (`SRC-AN-TI-SBVA094`).

## 11. Statische Basisprüfung vs. Beurteilung unter realen Betriebsbedingungen

| Prüfebene | Was wird erfasst? | Was bleibt unerkannt? |
|---|---|---|
| **Statische Basisprüfung (DMM-Ohm bei Raumtemperatur, Durchgang)** | Kabelbruch, vollständige Unterbrechung, harter Kurzschluss, grobe Widerstandsabweichung bei passiven Sensoren | Hochtemperatur-Drift und Aussetzer unter Wärme bei NTC/RTD/Thermoelementen, dynamisches Umschaltverhalten von Hall-Sensoren bei Betriebsdrehzahl, Linearität und Bandbreite von Hall-Stromsensoren, parasitäre Masseabfälle unter realem Laststrom |
| **Beurteilung unter realen Betriebsbedingungen** | Kennlinienverhalten über relevanten Temperaturbereich, saubere Schaltflanken von Hall-Sensoren im eingebauten Zustand (mit realem Gebermagnet und Luftspalt), realer Spannungsabfall bzw. Ausgangshub unter definiertem Prüfstrom (`measurement_voltage_drop_003`, `measurement_dc_current_series_004`) | Erfordert dokumentierte Temperatur-, Strom- bzw. Magnetbedingungen und ggf. Oszilloskop |

## 12. Quellenbasis und Evidenzeinordnung

- **Primäre Herstellerquellen:** Kelvin-Sensing und Massekonzepte bei Strommessung (`SRC-AN-TI-SBVA094`), Differenz- und Brückenmesstechnik (`SRC-AN-TI-SLYP163`) und sichere DMM-Anwendung (`SRC-STD-IEC61010-FLUKE`).
- **Diagnostische Methodik:** Systematische Trennung von Sensor, Versorgung und Auswerteelektronik (`SRC-GH-CIRCUITLENS`, `SRC-GH-DEADBOARD`).
- **Datenblattpflicht:** Kennlinien ($R_{25}$, $B$-Wert, IEC-60751-Tabelle, Thermoelementtyp), Shunt-Werte, Hall-Pinouts, Magnetpol-Anforderungen und Ausgangsstrukturen sind ausnahmslos dem Datenblatt des konkret verbauten Sensors zu entnehmen.
