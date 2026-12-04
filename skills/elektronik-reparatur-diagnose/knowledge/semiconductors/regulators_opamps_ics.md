---
id: comp_regulators_opamps_ics
title: "Spannungsregler, Operationsverstärker, Komparatoren und allgemeine IC-Diagnostik"
category: semiconductors
component_family: "Integrierte Schaltungen (Linearregler/LDO, Schaltregler-ICs, Operationsverstärker, Komparatoren, Mikrocontroller, Logik- und Schnittstellen-ICs)"
status: verified
summary: "Systematische Bauteildiagnostik für Linear- und Schaltregler, Operationsverstärker, Komparatoren sowie allgemeine integrierte Schaltungen nach dem Grundsatz erst Versorgung, Masse, Enable, Reset, Takt und Peripherie zu prüfen."
evidence_basis:
  - manufacturer_datasheet
  - manufacturer_application_note
  - physics_calculation
  - multiple_independent_sources
safety_level: mixed_signal
terminals:
  - "Versorgungspins (V_IN / V_CC / V_DD / AVDD / DVDD) und Massepins (GND / AGND / DGND)"
  - "Reglerausgang (V_OUT), Feedback (FB / ADJ), Enable (EN) und Power-Good (PG) bei Spannungsreglern"
  - "Nicht-invertierender Eingang (+), invertierender Eingang (-) und Ausgang (OUT) bei Op-Amps und Komparatoren"
  - "Steuer-, Takt-, Reset- und Ein-/Ausgangspins (RESET, XTAL/CLK, I/O, Bus-Pins) bei digitalen/Mixed-Signal-ICs"
typical_failure_modes:
  - "Kurzschluss zwischen Versorgungspin und Masse (interner Halbleiterdurchbruch nach Überspannung, Verpolung oder ESD) mit starker Eigenerwärmung"
  - "Fehlende oder stark abweichende Ausgangsspannung an Spannungsreglern durch fehlendes Enable-Signal, Überlast am Ausgang, Unterspannung am Eingang (Dropout) oder fehlerhaften Feedback-Spannungsteiler"
  - "Instabilität / Schwingen eines Linear- oder Schaltreglers durch gealterte oder falsch dimensionierte Ausgangskondensatoren (ESR außerhalb des Stabilitätsfensters)"
  - "Ausgang eines Operationsverstärkers klebt an positiver oder negativer Versorgungsschiene (Rail-Sättigung) durch offene Gegenkopplung, fehlende Hilfsspannung oder überschrittenen Gleichtaktbereich"
  - "Fehlender High-Pegel am Komparator-Ausgang wegen unterbrochenem oder fehlendem externem Pull-up-Widerstand (Open-Collector/Open-Drain)"
  - "Defekte einzelne I/O- oder ESD-Schutzstruktur an einem IC-Pin, obwohl die Hauptversorgung noch normal wirkt"
in_circuit_test_limits: "Integrierte Schaltungen enthalten komplexe interne Schutzstrukturen, Transistorstufen und parallele Versorgungspfade; eine einfache Widerstandsmessung zwischen beliebigen IC-Pins ist daher selten eindeutig interpretierbar. Maßgeblich sind systematische Spannungs-, Strom-, Diodenmode-Signatur- und Signalmessungen im konkreten Schaltungskontext."
related_measurements:
  - measurement_dc_voltage_rail_001
  - measurement_dc_current_series_004
  - measurement_resistance_incircuit_005
  - measurement_diode_test_008
  - measurement_ripple_oscilloscope_012
  - measurement_voltage_drop_003
source_references:
  - SRC-AN-TI-SBVA094
  - SRC-AN-ADI-SMPS-LAB
  - SRC-AN-ADI-AN1144
  - SRC-AN-MICROCHIP-AN27
  - SRC-STD-IEC61010-FLUKE
  - SRC-GH-CIRCUITLENS
  - SRC-GH-BDFIX
last_reviewed: "2026-11-19"
---

# Spannungsregler, Operationsverstärker, Komparatoren und allgemeine IC-Diagnostik

## 1. Funktion und physikalisches Prinzip

### Spannungsregler (Linearregler / LDO vs. Schaltregler-ICs)
- **Linearregler und Low-Dropout-Regler (LDO):** Regeln eine höhere Eingangsspannung über ein internes Längs-Stellelement (BJT oder MOSFET) kontinuierlich auf eine konstante, rauscharme Ausgangsspannung herab. Die Differenzspannung wird vollständig in Wärme umgesetzt:

$$P_V \approx (U_\text{in} - U_\text{out}) \cdot I_\text{out}$$

  Zur sauberen Regelung muss $U_\text{in}$ mindestens um die bauteilabhängige **Dropout-Spannung ($V_{DO}$)** über $U_\text{out}$ liegen (`SRC-AN-TI-SBVA094`).
- **Schaltregler-ICs (Buck, Boost, Buck-Boost):** Schalten interne oder externe Leistungstransistoren periodisch (PWM/PFM) und übertragen Energie über Induktivitäten und Kondensatoren mit hohem Wirkungsgrad. Ein interner Fehlerverstärker vergleicht die über einen Feedback-Spannungsteiler rückgeführte Spannung mit einer internen Referenzspannung ($V_\text{ref}$).

### Operationsverstärker (Op-Amp) und Komparatoren
- **Operationsverstärker (Op-Amp):** Sehr hochverstärkende Differenzverstärker für den **linearen Betrieb mit Gegenkopplung** (Feedback vom Ausgang auf den invertierenden Eingang `-`). Solange der Op-Amp nicht in der Sättigung ist und korrekt gegengekoppelt arbeitet, regelt er seinen Ausgang so nach, dass die Spannungsdifferenz zwischen `+`- und `-`-Eingang nahezu 0 V beträgt (*virtuelle Gleichheit der Eingänge*).
- **Komparatoren:** Vergleichen zwei Spannungen **ohne lineare Gegenkopplung** (oft mit kleiner positiver Mitkopplung / Hysterese) und schalten ihren Ausgang eindeutig auf High oder Low. Viele Komparatoren besitzen einen **Open-Collector- bzw. Open-Drain-Ausgang**, der zwingend einen externen Pull-up-Widerstand benötigt, um einen High-Pegel auszugeben!

### Allgemeine integrierte Schaltungen (MCU, Logik, ADCs, Treiber)
Komplexe ICs arbeiten nur dann deterministisch, wenn **alle** externen Grundvoraussetzungen gleichzeitig erfüllt sind: korrekte Versorgungsspannungen (ggf. getrennt nach Analog/Digital), saubere Masseverbindung, gültiger Enable-/Standby-Pegel, freigegebener Reset, stabiler Takt (Quarz/Oszillator) und plausible Eingangssignale.

## 2. Einsatzbereiche in realen Geräten

- **Linearregler / LDO:** Rauscharme Versorgung von Mikrocontrollern, ADCs (z. B. Feinwaagen-Messverstärker), Sensoren, Operationsverstärkern und Hilfsschienen.
- **Schaltregler-ICs:** Haupt- und Nebenversorgungsschienen auf Steuerplatinen, Ladegeräten, Motorcontrollern und Haushaltsgeräten.
- **Operationsverstärker:** Mess- und Instrumentenverstärker (Wägezellen, Strom-Shunts, Temperatursensoren), aktive Filter, Pufferstufen (Spannungsfolger), Regelschleifen.
- **Komparatoren:** Überstrom-, Überspannungs- und Unterspannungsdetektoren, Fensterkomparatoren, Nulldurchgangs- und Schwellwertschalter.
- **Digitale/Mixed-Signal-ICs:** Mikrocontroller, Displaytreiber, ADCs (z. B. Delta-Sigma-Wandler), Kommunikations-Transceiver (UART, I2C, SPI, CAN, RS-485).

## 3. Anschlüsse, Bauformen und Kennzeichnung

- **Bauformen:** THT (TO-220, DIP) sowie SMD (SOT-23, SOT-223, SOIC, TSSOP, QFN/DFN mit zentralem thermischem Pad / Exposed Pad, BGA).
- **Achtung bei 3-Pin-Linearreglern (z. B. TO-220, SOT-223, SOT-89):** Die Pinbelegung (`IN-GND-OUT`, `GND-IN-OUT`, `ADJ-OUT-IN`) unterscheidet sich je nach Familie und Polarität (Positiv- vs. Negativregler) erheblich! Niemals nach Gehäuseform raten — stets die exakte Typenbezeichnung bzw. den SMD-Top-Marking-Code mit dem Herstellerdatenblatt abgleichen.
- **Exposed Pad (QFN/DFN):** Dient der Wärmeabfuhr und ist häufig gleichzeitig elektrischer Masse- oder Substratanschluss (Datenblatt beachten). Schlechte Lötung am Thermal Pad führt zu Überhitzung oder fehlender Masse.

## 4. Elektrische Eigenschaften und Datenblattparameter

> [!IMPORTANT]
> Niemals annehmen, jede Logikplatine arbeite mit 3,3 V oder 5 V, oder jeder Op-Amp sei Rail-to-Rail-fähig. Versorgungsspannungen, Feedback-Referenzspannungen ($V_\text{ref}$), Enable-Schwellen und Eingangsspannungsbereiche sind ausnahmslos dem Schaltplan oder dem Datenblatt des konkreten ICs zu entnehmen (`datasheet_value`, Abschnitt 5).

Zentrale Datenblattgrößen:

- **Spannungsregler:** Eingangsspannungsbereich, Ausgangsspannung bzw. interne Referenz $V_\text{ref}$, Dropout-Spannung $V_{DO}$, maximaler Ausgangsstrom, interne Strombegrenzung und thermische Abschaltgrenze ($T_{SD}$), Anforderungen an Ein-/Ausgangskondensatoren (Mindestkapazität und zulässiger ESR-Bereich! `SRC-AN-TI-SBVA094`), PSRR (Power Supply Rejection Ratio).
- **Operationsverstärker:** Zulässige Versorgungsspannung (Single-Supply vs. Dual-Supply), **Gleichtakt-Eingangsspannungsbereich (Common-Mode Input Range)** und Ausgangsspannungshub (nicht jeder Op-Amp erreicht GND oder $V_{CC}$!), Eingangs-Offsetspannung, Slew Rate, Gain-Bandwidth-Product.
- **Komparatoren:** Ausgangstyp (Open-Collector/Open-Drain vs. Push-Pull), zulässige Ausgangs-Pull-up-Spannung, Eingangs-Hysterese.
- **Allgemeine ICs:** Absolute Maximum Ratings, Power-Sequencing (Einschaltreihenfolge mehrerer Schienen), Reset-Polarität (Active-Low vs. Active-High), Ruhestromaufnahme ($I_Q$).

## 5. Typische Fehlerbilder und Ausfallmechanismen

1. **Thermische Schutzabschaltung oder Durchbruch an Linearreglern:** Zu hohe Last am Ausgang (z. B. nachgelagerter Kurzschluss), zu hohe Eingangsspannung oder unzureichende Kühlfläche führen zum periodischen Abschalten oder dauerhaften Kurzschluss des Längstransistors (im schlimmsten Fall gelangt die volle Eingangsspannung direkt auf die Niederspannungsschiene!).
2. **Schwingender Regler durch gealterte/falsche Kondensatoren:** Ein ausgetrockneter Ausgangselko (ESR zu hoch) — oder bei bestimmten älteren LDOs ein Keramikkondensator mit zu niedrigem ESR — versetzt den Regelkreis in hochfrequente Schwingungen. Im DMM wirkt die Gleichspannung oft noch halbwegs plausibel, während die nachgeschaltete Digital- oder Sensorelektronik abstürzt (`SRC-AN-TI-SBVA094`).
3. **Unterbrochener oder gedrifteter Feedback-Teiler:** Bei einstellbaren Reglern führt ein offener unterer Feedback-Widerstand zum Absinken auf $V_\text{ref}$, ein offener oberer Widerstand oder Korrosion im Feedback-Knoten zu gefährlicher Überspannung am Ausgang.
4. **Op-Amp-Ausgang in Sättigung (Rail-Hängen):** Oft nicht durch einen defekten Op-Amp verursacht, sondern durch unterbrochene Rückkopplung, fehlende negative Versorgungsschiene, defekten vorgeschalteten Sensor oder überschrittenen Gleichtaktbereich.
5. **IC-Pin-Kurzschluss durch ESD oder Überspannung:** Externe Schnittstellenpins (Taster, Sensoren, USB, RS-485) schlagen über die internen ESD-Schutzdioden gegen GND oder $V_{CC}$ durch. Das IC wird warm oder zieht die gesamte Versorgungsschiene herunter.
6. **„Totes“ digitales IC trotz intaktem Chip:** Sehr oft fehlt schlicht eine Voraussetzung — etwa eine hängende Reset-Leitung, ein fehlendes Enable-Signal, ein nicht schwingender Quarz (gealterte Lastkondensatoren/Lötstelle) oder eine zusammengebrochene Neben-Versorgungsschiene.

## 6. Geeignete Messverfahren

| Ziel der Prüfung | Messverfahren | Betriebszustand | Hinweis |
|---|---|---|---|
| Systematische Prüfung von $V_\text{in}$, $V_\text{out}$, $V_{CC}$, Enable, Reset, Feedback, Op-Amp-Eingängen | `measurement_dc_voltage_rail_001` | Eingeschaltet | Immer gegen den zugehörigen lokalen Massepin (`AGND`/`DGND`) messen! |
| Prüfung der realen Stromaufnahme (Leerlauf vs. Kurzschluss/Überlast) | `measurement_dc_current_series_004` | Eingeschaltet (strombegrenztes Labornetzteil bevorzugt) | Trennt sofort zwischen „IC zieht keinen Strom“ und „interner Kurzschluss“ |
| Prüfung auf niederohmige Versorgungsschienen und Kurzschlussverdacht | `measurement_resistance_incircuit_005` | Spannungsfrei & entladen | Niedriger Widerstand ist auf manchen Hochstrom-Rails normal — nicht vorschnell als Defekt werten (`SRC-GH-CIRCUITLENS`) |
| Vergleich der Pin-Schutzdiode-Signaturen gegen Masse (z. B. I/O-Pins, Rail-Triage) | `measurement_diode_test_008` | Spannungsfrei & entladen | Deckt durchgebrannte ESD-Schutzdioden oder offene Pins im Vergleich zu identischen Kanälen auf (`SRC-GH-BDFIX`) |
| Prüfung auf Reglerschwingungen, Ripple und Schaltknotenverhalten | `measurement_ripple_oscilloscope_012` | Eingeschaltet unter Last | Mit kurzer Massefeder direkt am Ausgangskondensator messen (`SRC-AN-ADI-SMPS-LAB`, `SRC-AN-TI-SBVA094`) |
| Prüfung von Masseversatz und Leiterbahn-Spannungsabfällen am IC | `measurement_voltage_drop_003` | Eingeschaltet unter Last | Direkt zwischen IC-GND-Pin und System-Massepunkt messen (erkennt schlechte Lötstellen / Ground Bounce) |

### Systematische 6-Punkte-Checkliste vor jedem IC-Tausch

1. **Power (Versorgung):** Liegen *alle* Versorgungspins ($V_{CC}$, $V_{DD}$, $AVDD$, $DVDD$, ggf. $-V_{EE}$) im Datenblatt-Sollbereich und ohne unzulässigen Ripple?
2. **Ground (Masse):** Haben *alle* Massepins (inkl. Exposed Pad) direkten, niederohmigen Bezug zur Referenzmasse (`measurement_voltage_drop_003` $\approx 0\text{ mV}$)?
3. **Enable / Shutdown:** Steht der Enable-Pin gemäß Datenblatt auf dem aktiven Pegel?
4. **Reset:** Ist der Reset-Pin nach dem Einschalten freigegeben (nicht dauerhaft auf Low/High festgehalten)?
5. **Clock (bei digitalen ICs):** Schwingt der Quarz oder liegt der externe Takt an (mit 10x-Oszilloskop-Tastkopf prüfen, um den Quarz nicht kapazitiv abzuwürgen!)?
6. **Inputs / Feedback / Load:** Sind die Eingangssignale und der Feedback-Teiler plausibel, und ist der Ausgang nicht durch eine nachgelagerte Stufe kurzgeschlossen?

## 7. Grenzen der Messverfahren

- **DMM-Spannungsmessung übersieht Oszillationen und kurze Resets:** Ein schwingender LDO oder ein Mikrocontroller im periodischen Watchdog-Reset zeigt am DMM oft einen scheinbar stabilen Mittelwert; erst das Oszilloskop (`measurement_ripple_oscilloscope_012`) deckt den dynamischen Fehler auf.
- **1x-Oszilloskop-Tastkopf an Quarzen und hochohmigen Knoten:** Die hohe Eingangskapazität eines 1x-Tastkopfs kann einen Quarzoszillator sofort stoppen und so fälschlich einen „defekten Takt“ vortäuschen — immer 10x-Tastkopf verwenden!
- **In-Circuit-Kurzschluss auf gemeinsam versorgter Rail:** Messen mehrere ICs und Kondensatoren an derselben Versorgungsschiene ~0 Ohm gegen Masse, beweist dies nicht, welches Bauteil der Verursacher ist.
- **Interne Zustände / Firmware bei Mikrocontrollern:** Ein elektrisch intakter Mikrocontroller mit korruptem Flash-Speicher, fehlendem Boot-Pin-Pegel oder Software-Fehler lässt sich allein mit passiven Messungen nicht immer sofort von einem Hardware-Defekt unterscheiden.

## 8. Interpretation möglicher Messergebnisse

| Beobachtetes Messergebnis | Fachliche Interpretation | Wirkung auf Hypothesenstatus |
|---|---|---|
| Linearregler: $U_\text{in}$ korrekt, Enable aktiv, $U_\text{out} = 0\text{ V}$ und Regler wird sehr heiß | Entweder Überlast/Kurzschluss **hinter** dem Regler (Strombegrenzung aktiv) ODER interner Reglerdefekt | Reglerdefekt noch `unresolved` — Ausgangsschiene spannungsfrei auf Kurzschluss prüfen / Last abtrennen |
| Linearregler: $U_\text{in}$ korrekt, Enable = 0 V (bei Active-High-Enable), $U_\text{out} = 0\text{ V}$ | Regler ist gezielt abgeschaltet; Ursache liegt in der Enable-Ansteuerung | Hypothese „Regler defekt“ `weakened`/`contradicted`; Steuerlogik/Pull-up prüfen |
| Schaltregler: $U_\text{out}$ zu hoch oder zu niedrig, Feedback-Pin weicht deutlich von Datenblatt-$V_\text{ref}$ ab | Wenn $U_\text{FB} \approx V_\text{ref}$ aber $U_\text{out}$ falsch -> Feedback-Teiler defekt! Wenn $U_\text{FB} \neq V_\text{ref}$ -> Regler in Grenze (Überlast/Dropout) oder Regler-IC defekt | Ermöglicht sofortige Trennung zwischen Teilerfehler und Regler-/Lastfehler (`supported`) |
| Gegengekoppelter Op-Amp: $|U_+ - U_-| \gg 0\text{ V}$ und Ausgang klebt an Versorgungsschiene | Gegenkopplung unterbrochen, Ausgang überlastet/kurzgeschlossen, Gleichtaktbereich verletzt oder Op-Amp defekt | Hypothese „Regelschleife gestört“ `supported`; erst Versorgung, Last und Rückkopplungswiderstände prüfen |
| Open-Drain-Komparator: Ausgang bleibt permanent auf Low, obwohl Eingänge High verlangen | Externer Pull-up-Widerstand fehlt/offen, nachgeschaltete Last zieht auf Low oder Ausgangstransistor des Komparators kurzgeschlossen | Durch Widerstandsmessung am Pull-up und Isolierung des Ausgangs gezielt klären |
| Einzelner IC-Pin zeigt im Diodentest (`measurement_diode_test_008`) ~0 V gegen GND (während identische Nachbarkanäle normale PN-Signatur zeigen) | Durchgebrannte interne ESD-Schutzdiode oder Kurzschluss an der externen Leitung | Durch Auftrennen/Isolieren der Leitung zwischen IC-Pin und externem Pfad trennen |

## 9. Typische Fehldiagnosen und Fallstricke

- **Sofortiger Tausch eines „heißen“ Spannungsreglers:** Ein extrem heißer LDO arbeitet oft völlig fehlerfrei in seiner Strombegrenzung — weil ein kurzgeschlossener MLCC oder ein defekter Mikrocontroller hinter dem Regler die Schiene auf Masse zieht!
- **Komparator ohne Pull-up als defekt verurteilen:** Open-Collector-/Open-Drain-Ausgänge können aktiv nur nach Masse ziehen; ohne intakten Pull-up-Widerstand messen sie dauerhaft nahe 0 V.
- **Op-Amp-Prüfung ohne Kenntnis des Single-/Dual-Supply-Konzepts:** Misst man gegen falschen Bezugspunkt (z. B. GND statt virtueller Masse $V_{CC}/2$), erscheinen völlig normale Signale fehlerhaft.
- **LDO nur im Leerlauf messen:** Ein gealterter Regler oder eine geschwächte Eingangsquelle liefert im Leerlauf oft noch die exakte Nennspannung, bricht jedoch unter realer Betriebslast sofort in den Dropout ein (`SRC-AN-TI-SBVA094`).
- **Ungeprüfter Mikrocontroller-Tausch bei dunklem Display:** Bevor ein Controller verdächtigt wird, müssen sämtliche Versorgungsschienen, Reset, Takt und Peripherie-Busse (z. B. blockierter I2C-Bus durch defekten Sensor!) geprüft werden.

## 10. Sinnvolle Folgemessungen

1. **Bei fehlender Regler-Ausgangsspannung:** Erst Eingangsspannung und Enable prüfen (`measurement_dc_voltage_rail_001`), dann Gerät spannungsfrei schalten und Ausgangsschiene auf Kurzschluss prüfen (`measurement_resistance_incircuit_005`). Falls möglich, über Serien-Lötbrücke, Ferritperle oder 0-Ohm-Widerstand Last und Regler trennen.
2. **Bei unklarer Instabilität trotz korrektem DMM-DC-Wert:** Ausgangs-Ripple und Schaltknoten per Oszilloskop prüfen (`measurement_ripple_oscilloscope_012`).
3. **Bei auffälligem Op-Amp:** Beide Versorgungspins, beide Eingänge ($U_+$ und $U_-$) und den Ausgang direkt an den IC-Pins messen und mit dem berechneten Sollverhalten der Schaltung (Verstärkung / Teilerverhältnis) vergleichen.
4. **Bei warmem/kurzgeschlossenem IC auf einer gemeinsamen Rail:** Strombegrenzte Versorgung unterhalb der Rail-Nennspannung anlegen (`measurement_dc_current_series_004`) und lokale Erwärmung (Wärmebildkamera / vorsichtige Temperaturprüfung) zur Eingrenzung nutzen, bevor ICs entlötet werden.

## 11. Statische Basisprüfung vs. Beurteilung unter realen Betriebsbedingungen

| Prüfebene | Was wird erfasst? | Was bleibt unerkannt? |
|---|---|---|
| **Statische Basisprüfung (DMM-Ohm, Diodentest-Signatur an Pins)** | Harte Kurzschlüsse an Versorgungs- oder I/O-Pins, durchgebrannte ESD-Schutzdioden, offene Masse- oder Versorgungsleiterbahnen | Funktion der internen Logik/Regelschleife, Dropout- und Lastregelung unter Nennstrom, Reglerschwingungen, Offset- und Temperaturdrift bei Op-Amps, Takt- und Reset-Verhalten, intermittierende thermische Aussetzer |
| **Beurteilung unter realen Betriebsbedingungen** | Line- und Load-Regulation unter realer Last (`SRC-AN-TI-SBVA094`), Restwelligkeit und Transientenverhalten (`measurement_ripple_oscilloscope_012`), saubere Feedback-Spannung, korrektes Groß- und Kleinsignalverhalten an Op-Amps/Komparatoren, Takt- und Kommunikationssignale | Erfordert Schaltplan/Datenblatt sowie saubere, rückwirkungsarme Messtechnik (10x-Tastkopf, kurze Massefeder) |

## 12. Quellenbasis und Evidenzeinordnung

- **Primäre Herstellerquellen:** Professionelle LDO-Messtechnik und Masseführung (`SRC-AN-TI-SBVA094`), Oszilloskop-Ripple- und Schaltknotenmessung (`SRC-AN-ADI-SMPS-LAB`, `SRC-AN-ADI-AN1144`), methodische Fehlerisolierung (`SRC-AN-MICROCHIP-AN27`) und Messsicherheit (`SRC-STD-IEC61010-FLUKE`).
- **Diagnostische Methodik:** Evidenzbasierte Rail-Triage und Diodenmode-Vergleich (`SRC-GH-CIRCUITLENS`, `SRC-GH-BDFIX`).
- **Datenblattpflicht:** Pinbelegung, Versorgungsspannungen, $V_\text{ref}$, Dropout, Kondensator-ESR-Anforderungen, Ausgangstyp (Open-Drain vs. Push-Pull) und Gleichtaktgrenzen sind zwingend aus dem Datenblatt des exakt verbauten ICs zu entnehmen.
