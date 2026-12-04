---
id: comp_diodes_zener_schottky_rectifiers
title: "Dioden, Zener-, Schottky-, TVS-Dioden und Gleichrichter"
category: semiconductors
component_family: "Halbleiterdioden und Gleichrichter (PN-Silizium, Fast/Ultrafast Recovery, Schottky, Zener, TVS, Brückengleichrichter)"
status: verified
summary: "Systematische Bauteildiagnostik für Standard-, Schnell-, Schottky-, Zener- und TVS-Dioden sowie Brückengleichrichter mit Abgrenzung von statischem Diodentest, Sperrleckstrom unter Wärme und Gleichrichtungsprüfung im Betrieb."
evidence_basis:
  - manufacturer_datasheet
  - manufacturer_application_note
  - physics_calculation
  - multiple_independent_sources
safety_level: mains_or_high_energy
terminals:
  - "Anode (A, + in Durchlassrichtung)"
  - "Kathode (K, - in Durchlassrichtung, markiert durch Ring/Balken)"
  - "Wechselspannungseingänge AC1 / AC2 (~) bei Brückengleichrichtern"
  - "Gleichspannungsausgänge Plus (+) und Minus (-) bei Brückengleichrichtern"
typical_failure_modes:
  - "Niederohmiger Kurzschluss durch thermische Überlastung, Überspannung oder fehlende Strombegrenzung (häufigster Ausfall bei Leistungs-, Zener- und TVS-Dioden)"
  - "Vollständige Unterbrechung (Open Circuit) durch Bonddraht- oder Chip-Aufschmelzen nach extremem Stromstoß"
  - "Stark erhöhter Sperrleckstrom (insbesondere bei Schottky-Dioden unter hoher Betriebstemperatur -> Gefahr des thermischen Weglaufens)"
  - "Driften oder Verlust der Zener-Durchbruchspannung sowie instabile Begrenzung unter Nennstrom"
  - "Einseitiger Diodenausfall in einem Brückengleichrichter (Ausfall zu Halbwellenbetrieb mit verdoppelter Restwelligkeit oder sofortiger Kurzschluss mit Sicherungsauslösung)"
in_circuit_test_limits: "Parallele Spulen (z. B. Transformator-Sekundärwicklungen), Entlade-/Pull-Widerstände, Kondensatoren oder andere Halbleiter im Stromkreis lassen im eingebauten Zustand oft beide Messrichtungen leitfähig erscheinen. Eine eindeutige Diagnose erfordert daher mindestens das einseitige Auslöten; zudem prüft ein DMM-Diodentest weder die reale Sperrspannungsfestigkeit noch die Zener-Durchbruchspannung."
related_measurements:
  - measurement_hv_discharge_verify_014
  - measurement_diode_test_008
  - measurement_resistance_incircuit_005
  - measurement_ac_voltage_input_002
  - measurement_dc_voltage_rail_001
  - measurement_ripple_oscilloscope_012
source_references:
  - SRC-STD-IEC61010-FLUKE
  - SRC-AN-ADI-SMPS-LAB
  - SRC-AN-MICROCHIP-AN27
  - SRC-GH-SMPS-GUIDE
  - SRC-GH-EEVBLOG-WIKI
  - SRC-GH-BDFIX
last_reviewed: "2026-11-19"
---

# Dioden, Zener-, Schottky-, TVS-Dioden und Gleichrichter

## 1. Funktion und physikalisches Prinzip

Dioden sind Halbleiterbauelemente mit asymmetrischer Strom-Spannungs-Kennlinie. Je nach physikalischem Aufbau und Dotierung erfüllen sie unterschiedliche Aufgaben:

- **Standard-Siliziumdioden (PN-Übergang):** Leiten oberhalb der Flussspannung $V_F$ in Durchlassrichtung (Anode positiv gegenüber Kathode) und sperren in Rückwärtsrichtung bis zur maximalen Sperrspannung $V_{RRM}$. Für Netzfrequenzen (50/60 Hz) geeignet; bei hohen Schaltfrequenzen entstehen jedoch hohe Schaltverluste durch die Sperrverzögerungszeit ($t_{rr}$).
- **Fast-/Ultrafast-Recovery- und SiC-Dioden:** Minimierte Speicherladung und kurze $t_{rr}$ für hochfrequente Schaltnetzteile, PFC-Stufen und Snubber.
- **Schottky-Dioden (Metall-Halbleiter-Übergang):** Sehr geringe Flussspannung und praktisch keine Minoritätsträger-Speicherladung (extrem schnelles Schalten), jedoch typischerweise geringere Sperrspannungsfestigkeit und ein deutlich höherer, exponentiell mit der Temperatur steigender Sperrleckstrom $I_R$.
- **Zener-Dioden:** Gezielt für den stabilen Betrieb im **Sperrdurchbruch** (Zener-/Lawineneffekt) ausgelegt; stabilisieren Referenzspannungen oder begrenzen Überspannungen (z. B. Gate-Schutz, Hilfsversorgungen) in Verbindung mit einem Vorwiderstand.
- **TVS-Dioden (Transient Voltage Suppressor):** Speziell für kurzzeitige energiereiche Spannungsspitzen (ESD, induktive Schaltspitzen, Verpolung) ausgelegt; erhältlich als **unidirektionale** (Verhalten in Durchlassrichtung wie normale Diode) und **bidirektionale** (symmetrisch sperrend in beide Richtungen) Bauformen.
- **Brückengleichrichter:** Vier in einer Graetz-Brücke verschaltete Dioden zur Vollweg-Gleichrichtung von Wechselspannung in pulsierende Gleichspannung.

## 2. Einsatzbereiche in realen Geräten

- **Netzgleichrichtung:** Brückengleichrichter am Eingang von Schaltnetzteilen, Linearnetzteilen, Motorsteuerungen und Haushaltsgeräten.
- **Sekundärgleichrichtung und Freilauf:** Schottky- und Ultrafast-Dioden in Schaltnetzteilen, DC/DC-Wandlern (Buck/Boost) sowie als Freilaufdioden parallel zu Relaisspulen, Magnetventilen und Motoren.
- **Überspannungs- und Verpolungsschutz:** TVS-Dioden an DC-Eingängen, Datenleitungen (USB, CAN, RS-485) und Netzteileingängen; Verpolungsschutzdioden in Serie oder antiparallel hinter einer Sicherung.
- **Spannungsbegrenzung und Clamp-Schaltungen:** Zener-Dioden in einfachen Referenz- und Schutzschaltungen, RCD-Snubber-Dioden an Flyback-Übertragern.

## 3. Anschlüsse, Bauformen und Kennzeichnung

- **Einzeldioden:** Ring, Balken oder Kerbe am Gehäuse markiert die **Kathode (K)**. Bei SMD-Gehäusen (SOD-123, SMA, SMB, SMC, MELF) entspricht der aufgedruckte Balken der Kathode — bei bidirektionalen TVS-Dioden fehlt eine Kathodenmarkierung, da sie symmetrisch sind.
- **Doppeldioden (z. B. TO-220 / D2PAK in SMPS-Sekundärstufen):** Häufig als *Common-Cathode* (zwei Anoden außen, gemeinsame Kathode am mittleren Pin und der Kühlfahne) ausgeführt — es existieren jedoch auch *Common-Anode*- und *Series*-Varianten! Pinbelegung zwingend aus dem Datenblatt der exakten Typenbezeichnung entnehmen.
- **Brückengleichrichter:** Vier Anschlüsse mit Aufdruck `~` / `AC` (zweimal), `+` und `-`.

## 4. Elektrische Eigenschaften und Datenblattparameter

> [!IMPORTANT]
> Typische DMM-Diodentestwerte (z. B. etwa 0,5–0,7 V bei Silizium-PN-Dioden oder etwa 0,15–0,4 V bei Schottky-Dioden) sind lediglich **typische Erfahrungswerte** (`experience_value`) bei kleinem DMM-Prüfstrom (~0,5–2 mA). Sie ersetzen niemals die konkreten Datenblattwerte ($V_F$ bei Nennstrom, $V_{RRM}$, $I_F$, $t_{rr}$, $I_R$, $V_Z$) des verbauten Bauteils.

Wichtige Datenblattgrößen:

- **Durchlassspannung ($V_F$):** Hängt stark vom Strom, der Halbleitertechnologie (Si, Schottky, SiC, Hochvolt-Diodenketten mit mehreren internen Übergängen) und der Sperrschichttemperatur ab (negativer Temperaturkoeffizient bei Si-PN-Übergängen).
- **Maximale periodische Spitzensperrspannung ($V_{RRM}$) und Nennstrom ($I_{F(\text{AV})}$):** Maßgeblich für Spannungs- und Stromsicherheit.
- **Sperrverzögerungszeit ($t_{rr}$):** In Schaltnetzteilen darf eine Ultrafast- oder Schottky-Diode niemals durch eine langsame 50-Hz-Standarddiode (z. B. 1N400x-Klasse) ersetzt werden — diese überhitzt und zerstört die Schaltstufe in Sekunden.
- **Sperrleckstrom ($I_R$):** Bei Schottky-Dioden stark temperaturabhängig; ein steigender Leckstrom erzeugt zusätzliche Verlustleistung, die die Temperatur weiter erhöht (*Thermal Runaway*).
- **Zener-Spannung ($V_Z$) bei Prüfstrom ($I_{ZT}$) und Verlustleistung ($P_\text{tot}$):** Bestimmen den nutzbaren Regel- und Begrenzungsbereich.

## 5. Typische Fehlerbilder und Ausfallmechanismen

1. **Kurzschluss (Short Circuit):** Der häufigste Ausfall bei Überstrom, Überspannung oder thermischer Überlastung.
   - *Brückengleichrichter:* Ein einzelner kurzgeschlossener Zweig legt die Netzwechselspannung über die benachbarte Diode direkt kurz -> Netzsicherung löst sofort aus.
   - *Sekundär-Schottky-Doppeldiode im SMPS:* Kurzschluss einer der beiden Teil-Dioden blockiert den Schaltwandler -> Netzteil geht in Hiccup-/Überstromschutz oder zieht keinen Ausgang hoch.
   - *TVS-Schutzdiode:* Opfert sich bei Überspannung/Verpolung gezielt durch Kurzschluss, um nachgelagerte ICs zu schützen (und lässt die vorgeschaltete Sicherung auslösen).
2. **Unterbrechung (Open Circuit):** Tritt nach extremen Stromimpulsen oder thermischem Lösen der Lötstellen auf. Bei einer Freilaufdiode bleibt eine Unterbrechung im Normalbetrieb oft unbemerkt, bis die induktive Abschaltspannung den Treibertransistor zerstört.
3. **Erhöhter Sperrleckstrom (Leaking Diode):** Besonders bei Hochvolt- oder Schottky-Dioden. Im kalten Diodentest teils nur leicht auffällig (niedrige Spannung in Sperrrichtung statt `OL`), im warmen Betrieb jedoch starker Energieverlust oder Einbruch der Regelspannung.
4. **Teilausfall im Brückengleichrichter (eine Diode offen):** Der Gleichrichter arbeitet nur noch als Einweg-Gleichrichter. Die DC-Zwischenkreisspannung sinkt unter Last stärker ab, und die Restwelligkeit mit einfacher Netzfrequenz verdoppelt sich.

## 6. Geeignete Messverfahren

| Ziel der Prüfung | Messverfahren | Betriebszustand | Hinweis |
|---|---|---|---|
| Sicherheitsprüfung an Primär-/Zwischenkreis-Gleichrichtern | `measurement_hv_discharge_verify_014` | Allpolig getrennt & entladen | Zwingend vor jeder Dioden- oder Widerstandsmessung im Primärkreis |
| Basisprüfung von PN-, Schottky-, Zener-, TVS-Dioden und Brückengleichrichtern | `measurement_diode_test_008` | Spannungsfrei, entladen, für eindeutige Aussage isoliert | Immer in **beiden Polaritäten** messen; bei Brückengleichrichter alle 4 internen Dioden (AC1->+, AC2->+, ->AC1, ->AC2) sowie AC1-AC2 und +- prüfen |
| Schnelle Prüfung auf harten Kurzschluss in bestückter Schaltung | `measurement_resistance_incircuit_005` | Spannungsfrei & entladen | Hilft bei der Eingrenzung kurzgeschlossener Sekundär- oder Eingangspfade |
| Prüfung der Eingangs-Wechselspannung am Brückengleichrichter | `measurement_ac_voltage_input_002` | Eingeschaltet (Sicherheitsregeln beachten!) | Prüft, ob AC an den `~`-Anschlüssen ankommt |
| Prüfung von Ausgangs-, Referenz- oder Zener-Spannung im Betrieb | `measurement_dc_voltage_rail_001` | Eingeschaltet | Misst die reale Klemmenspannung an Zener-Dioden und hinter Gleichrichtern |
| Prüfung auf Halbwellenbetrieb / Gleichrichter- und Siebfehler | `measurement_ripple_oscilloscope_012` | Eingeschaltet unter Last | Frequenz der Restwelligkeit (einfache vs. doppelte Netzfrequenz) entlarvt offene Brückenzweige sofort |

### Prüfung einer Zener-Diode auf reale Durchbruchspannung

Der normale DMM-Diodentest (Prüfspannung meist nur ca. 2–3 V) testet bei einer Zener-Diode lediglich die Vorwärts-PN-Strecke — **nicht** die Zener-Spannung $V_Z$ (außer bei sehr niedrigen $V_Z$ unterhalb der DMM-Leerlaufspannung). Zur Verifikation von $V_Z$ wird die ausgebaute Zener-Diode über einen geeigneten strombegrenzenden Vorwiderstand an ein strombegrenztes Labornetzteil (oberhalb $V_Z$, Strom im Bereich des Datenblatt-Prüfstroms $I_{ZT}$) in Sperrrichtung angeschlossen und die Spannung über der Diode mit `measurement_dc_voltage_rail_001` gemessen.

## 7. Grenzen der Messverfahren

- **Parallele Transformatorwicklungen (In-Circuit):** Eine Sekundär-Gleichrichterdiode liegt direkt an der extrem niederohmigen Sekundärwicklung des Übertragers. Im eingebauten Zustand misst das DMM häufig über die Wicklung und eine zweite Diode hinweg — ein vermeintlicher Kurzschluss oder niedrige Spannung in Sperrrichtung ist dann oft nur der parallele Wicklungspfad.
- **Hochvolt-Dioden und gestapelte Übergänge (z. B. Mikrowellen-HV-Dioden):** Mehrere in Serie geschaltete interne Chips besitzen eine gesamte $V_F$ deutlich oberhalb der DMM-Diodentestspannung -> eine völlig intakte HV-Diode zeigt im normalen DMM in **beiden** Richtungen `OL`!
- **Temperatur- und Spannungsabhängigkeit:** Ein Sperrleckstrom bei 400 V oder 100 °C Sperrschichttemperatur tritt bei 2 V DMM-Prüfspannung bei 22 °C oft nicht in Erscheinung.
- **Bidirektionale TVS-Dioden:** Zeigen im normalen Diodentest in **beiden** Richtungen `OL`, solange ihre Durchbruchspannung über der DMM-Leerlaufspannung liegt — `OL` in beiden Richtungen ist hier der **Normalzustand**, kein Defekt!

## 8. Interpretation möglicher Messergebnisse

| Beobachtetes Messergebnis | Fachliche Interpretation | Wirkung auf Hypothesenstatus |
|---|---|---|
| Isolierte Diode: plausible $V_F$ in Durchlassrichtung, `OL` in Sperrrichtung | Grundfunktion des Übergangs bei kleinem Prüfstrom intakt | Grober Totalausfall `contradicted`; Leckstrom/Durchbruch bei Nennspannung ggf. noch `unresolved` |
| Isolierte Diode: nahe 0 V (oder sehr niedrig in beiden Richtungen) | Interner Kurzschluss | Diodendefekt `supported` (bestätigt); Ursache (Überspannung/Überstrom/Schaltfehler) suchen |
| Isolierte Standard-/Schottky-Diode: `OL` in beiden Richtungen | Übergang unterbrochen (Ausnahme: Hochvolt-Diodenkette oder bidirektionale TVS!) | Nach Datenblattabgleich (Typ prüfen!) Unterbrechung `supported` |
| Isolierte Diode: endliche Spannung / Widerstand in Sperrrichtung (nicht `OL`) | Erhöhter Sperrleckstrom (besonders bei warmen/geschädigten Schottky-Dioden kritisch) | Hypothese „Leckende Diode“ wird `supported` |
| Brückengleichrichter: einer der vier internen Zweige ~0 V | Kurzgeschlossene Brücke -> erklärt sofortige Auslösung der Primärsicherung | Gleichrichterdefekt `supported`; vor Ersatz auch Zwischenkreis und Schaltstufe prüfen |
| Zener-Diode im Betrieb (mit intaktem Vorwiderstand): Spannung weicht stark von $V_Z$ ab | Bei 0 V: Zener oder Last kurzgeschlossen; bei zu hoher Spannung: Zener offen oder Vorwiderstand/Regelkreis fehlerhaft | Zener-Hypothese gezielt durch isolierten Prüfaufbau bestätigen oder widerlegen |

## 9. Typische Fehldiagnosen und Fallstricke

- **Bidirektionale TVS-Diode wegen `OL / OL` fälschlich als „unterbrochen“ tauschen:** Vor dem Urteil immer Bauteiltyp und Aufdruck per Datenblatt klären.
- **In-Circuit-Kurzschluss an Sekundärdiode ohne Ausbau diagnostizieren:** Eine parallele Transformatorwicklung oder ein kurzgeschlossener Ausgangskondensator auf der gleichen Schiene kann identische DMM-Werte erzeugen.
- **Schnelle Schaltdiode durch langsame Netzgleichrichterdiode ersetzen:** Führt in Schaltnetzteilen wegen zu langer $t_{rr}$ zu extremer Verlustleistung und Zerstörung von Diode und Schalttransistor.
- **Ausgelöste TVS-Diode nur entfernen, ohne die Überspannungsursache zu beheben:** Das Gerät startet nach dem Entfernen einer kurzgeschlossenen TVS-Diode oft scheinbar wieder — ist aber nun ungeschützt gegenüber der eigentlichen Störquelle (z. B. defektes Netzteil mit Überspannung).
- **Brückengleichrichter ohne Prüfung nachgeschalteter Primärbauteile ersetzen:** Ein kurzgeschlossener Primär-MOSFET oder Zwischenkreis-Elko kann den neuen Brückengleichrichter sofort mitzerstören.

## 10. Sinnvolle Folgemessungen

1. **Bei auffälliger In-Circuit-Diodenmessung:** Mindestens einen Anschluss (bei Doppeldioden ggf. gesamtes Bauteil) auslöten und `measurement_diode_test_008` isoliert wiederholen.
2. **Bei kurzgeschlossener Primär- oder Sekundärdiode:** Zugehörige Sicherungen, Snubber-Bauteile, Zwischenkreis-/Ausgangskondensatoren und Schalttransistoren prüfen (`measurement_resistance_incircuit_005`, `measurement_mosfet_static_011`, `measurement_esr_010`).
3. **Bei kurzgeschlossener Eingangs-TVS-Diode:** Externe Stromversorgung / Netzteil separat auf Überspannung oder falsche Polarität prüfen (`measurement_dc_voltage_rail_001`).
4. **Nach Reparatur einer Gleichrichterstufe:** Gleichspannung und Restwelligkeit unter Last mit dem Oszilloskop verifizieren (`measurement_dc_voltage_rail_001`, `measurement_ripple_oscilloscope_012`).

## 11. Statische Basisprüfung vs. Beurteilung unter realen Betriebsbedingungen

| Prüfebene | Was wird erfasst? | Was bleibt unerkannt? |
|---|---|---|
| **Statische Basisprüfung (DMM-Diodentest bei Raumtemperatur & ~1 mA)** | Polarität, grobe Flussspannung bei Kleinstrom, harter Kurzschluss, vollständige Unterbrechung | Sperrspannungsdurchbruch nahe $V_{RRM}$, Zener-Spannung $V_Z$, Sperrleckstrom bei Betriebstemperatur (Schottky Thermal Runaway), dynamisches Schaltverhalten ($t_{rr}$), realer Spannungsabfall $V_F$ bei Nennstrom |
| **Beurteilung unter realen Betriebsbedingungen** | Reale Ausgangsgleichspannung und Ripple-Frequenz unter Last (`measurement_ripple_oscilloscope_012`), Zener-Spannung bei Prüfstrom $I_{ZT}$, Erwärmung der Diode im Dauerbetrieb, sauberes Schalt-/Sperrverhalten ohne übermäßiges Ringing | Erfordert geeignete Last, Temperaturbeobachtung und Sicherheitsmaßnahmen bei Primärkreisen |

## 12. Quellenbasis und Evidenzeinordnung

- **Primäre Quellen und Normen:** Elektrische Sicherheit und DMM-Messregeln (`SRC-STD-IEC61010-FLUKE`), Oszilloskop-Ripple- und Schaltknotenmessung (`SRC-AN-ADI-SMPS-LAB`) sowie methodische SMPS-Diagnose (`SRC-AN-MICROCHIP-AN27`).
- **Ergänzende Diagnosemethodik:** Diodenmode-Signaturen und Baugruppen-Einordnung (`SRC-GH-BDFIX`, `SRC-GH-SMPS-GUIDE`, `SRC-GH-EEVBLOG-WIKI`).
- **Datenblattpflicht:** Exakte Typenbezeichnung prüfen! Flussspannung bei Nennstrom, Sperrspannung, $t_{rr}$, Pinbelegung von Doppeldioden sowie unidirektionale vs. bidirektionale Ausführung stammen ausschließlich aus dem Herstellerdatenblatt.
