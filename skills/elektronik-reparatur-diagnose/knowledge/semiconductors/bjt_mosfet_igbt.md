---
id: comp_bjt_mosfet_igbt
title: "Bipolartransistoren (BJT), MOSFETs und IGBTs"
category: semiconductors
component_family: "Diskrete Schalt- und Leistungshalbleiter (BJT NPN/PNP, Leistungs-MOSFET N-/P-Kanal, IGBT) inklusive Gate-Treiber-Umfeld"
status: verified
summary: "Systematische Bauteildiagnostik für BJTs, MOSFETs und IGBTs mit Fokus auf statischer Prüfung, Gate-Treiber- und Gate-Widerstandsprüfung, parallelen MOSFET-Bänken sowie konsequenter Trennung von Fehlerursache und Folgeschaden."
evidence_basis:
  - manufacturer_datasheet
  - manufacturer_application_note
  - physics_calculation
  - multiple_independent_sources
safety_level: mains_or_high_energy
terminals:
  - "Basis (B), Kollektor (C), Emitter (E) bei Bipolartransistoren (BJT)"
  - "Gate (G), Drain (D), Source (S) bei MOSFETs"
  - "Gate (G), Kollektor (C), Emitter (E) bei IGBTs"
typical_failure_modes:
  - "Drain-Source- bzw. Kollektor-Emitter-Kurzschluss durch Überschreitung der Safe Operating Area (SOA), thermisches Weglaufen, Überstrom oder Lawinendurchbruch"
  - "Gate-Oxid-Durchbruch (Kurzschluss zwischen Gate und Source/Emitter oder Drain/Kollektor) durch ESD, Gate-Überspannung oder als Folgeschaden eines Leistungskurzschlusses"
  - "Folgeschäden im Ansteuerpfad: verbrannter Gate-Vorwiderstand (R_G), zerstörter Gate-Treiber-IC oder beschädigter PWM-Controller nach Gate-Drain-Durchbruch"
  - "Thermischer Ausfall durch gealterte Wärmeleitpaste, fehlenden Anpressdruck, fehlerhafte Kühlung oder zu langsames Schalten (hohe Schaltverluste im Linearbetrieb)"
  - "Kettenausfall in parallelen MOSFET-/IGBT-Bänken durch unsymmetrische Stromaufteilung, abweichende Schwellspannungen oder vorgeschädigte Nachbar-Transistoren"
in_circuit_test_limits: "Parallele Transistoren (MOSFET-Bänke), Gate-Pulldown-Widerstände, Treiber-ICs, Snubber-Netzwerke und Motor-/Trafo-Wicklungen verfälschen In-Circuit-Messungen massiv. Zudem kann eine gespeicherte Ladung auf der Gate-Kapazität eines MOSFETs im Diodentest einen scheinbaren Drain-Source-Kurzschluss vortäuschen, wenn das Gate vorher nicht definiert gegen Source entladen wurde."
related_measurements:
  - measurement_hv_discharge_verify_014
  - measurement_mosfet_static_011
  - measurement_diode_test_008
  - measurement_resistance_isolated_006
  - measurement_resistance_incircuit_005
  - measurement_dc_voltage_rail_001
  - measurement_ripple_oscilloscope_012
source_references:
  - SRC-AN-INFINEON-MOSFET
  - SRC-AN-ADI-SMPS-LAB
  - SRC-STD-IEC61010-FLUKE
  - SRC-GH-EEVBLOG-WIKI
  - SRC-GH-EMERSONEIMS
  - SRC-GH-CIRCUITLENS
last_reviewed: "2026-11-19"
---

# Bipolartransistoren (BJT), MOSFETs und IGBTs

## 1. Funktion und physikalisches Prinzip

Transistoren steuern oder verstärken elektrische Ströme und bilden das Herzstück von Schaltnetzteilen, Motorsteuerungen, Wechselrichtern, Audioendstufen und Logik-Treibern:

- **Bipolartransistoren (BJT — NPN und PNP):** **Stromgesteuerte** Halbleiter. Ein kleiner Basis-Emitter-Strom $I_B$ steuert einen größeren Kollektor-Emitter-Strom $I_C \approx h_{FE} \cdot I_B$. Elektrisch verhalten sich die Übergänge Basis-Emitter (B-E) und Basis-Kollektor (B-C) bei der statischen Grundprüfung näherungsweise wie zwei gegeneinander geschaltete PN-Dioden mit gemeinsamer Basis (ohne dass ein Transistor dadurch aus zwei Einzeldioden ersetzbar wäre).
- **MOSFETs (N-Kanal und P-Kanal, meist Anreicherungstyp / Enhancement Mode):** **Spannungsgesteuerte** Feldeffekttransistoren mit durch eine dünne Oxidschicht isoliertem Gate. Erst oberhalb der Schwellspannung $V_{GS(\text{th})}$ bildet sich ein leitfähiger Kanal mit dem Einschaltwiderstand $R_{DS(\text{on})}$. Strukturbedingt besitzen Standard-Leistungs-MOSFETs eine intrinsische antiparallele **Body-Diode** (bei N-Kanal von Source nach Drain, bei P-Kanal von Drain nach Source). Im dynamischen Schaltbetrieb muss die Gate-Ladung ($Q_g$, inklusive Eingangskapazität $C_{iss}$ und Miller-Kapazität $C_{rss}$) rasch umgeladen werden (`SRC-AN-INFINEON-MOSFET`).
- **IGBTs (Insulated Gate Bipolar Transistor):** Kombinieren die spannungsgesteuerte, hochohmige Gate-Ansteuerung eines MOSFETs mit einem bipolaren Ausgangspfad (Kollektor-Emitter) für hohe Sperrspannungen und große Ströme. Im Gegensatz zu Leistungs-MOSFETs besitzen IGBTs **keine** intrinsische Body-Diode — eine antiparallele Freilaufdiode ist entweder extern beschaltet oder als separater Chip im selben Gehäuse (Co-Pack) integriert (Datenblatt zwingend prüfen!).

## 2. Einsatzbereiche in realen Geräten

- **BJT:** Kleinsignalverstärker, Relais- und LED-Treiber, lineare Regler- und Stromquellenstufen, Audio-Endstufen, einfache Treiber-Totem-Pole-Stufen.
- **MOSFET:** Primärschalter in Schaltnetzteilen, synchrone Buck-/Boost-Wandler, BLDC- und DC-Motorsteuerungen (H-Brücken, 3-Phasen-Inverter), Batteriemanagementsysteme (BMS), elektronische Lastschalter (Load Switches).
- **IGBT:** Leistungsstarke Wechselrichter, Frequenzumrichter, Induktionskochfelder, Schweißgeräte, Hochvolt-Motorantriebe (typischerweise dort, wo hohe Sperrspannungen und hohe Ströme bei moderaten Schaltfrequenzen gefordert sind).

## 3. Anschlüsse, Bauformen und Kennzeichnung

- **Achtung Pinbelegung:** Selbst bei identischem Gehäuse (z. B. TO-92, SOT-23, TO-220, TO-247, D2PAK, PowerFLAT/DFN) ist die Pinfolge **nicht universell**! Während viele Standard-MOSFETs im TO-220-Gehäuse `G-D-S` (von links nach rechts mit Blick auf die Beschriftung) aufweisen, weichen bestimmte BJTs (`E-B-C`, `B-C-E`, `C-B-E`), HF-Typen oder Spezialgehäuse davon ab. **Pinbelegung immer anhand der exakten Typenbezeichnung im Herstellerdatenblatt verifizieren.**
- **Kühlfahne (Tab / Exposed Pad):** Ist bei den meisten Leistungs-MOSFETs intern mit **Drain**, bei BJTs/IGBTs mit **Kollektor** verbunden. Bei nicht-isolierten Gehäusen auf gemeinsame Kühlkörper sind intakte Isolierscheiben (Silikon/Glimmer/Keramik) und Isoliernippel sicherheits- und funktionskritisch.

## 4. Elektrische Eigenschaften und Datenblattparameter

> [!IMPORTANT]
> Niemals pauschale Grenzwerte für $V_{GS(\text{th})}$, $R_{DS(\text{on})}$, maximale Gate-Spannung oder $h_{FE}$ annehmen. Ein allgemeiner MOSFET-Messhinweis ersetzt niemals das Datenblatt des tatsächlich verbauten Typs (`SRC-AN-INFINEON-MOSFET`, Abschnitt 12).

Entscheidende Datenblattparameter:

- **Sperrspannungen:** $V_{CEO}$ (BJT), $V_{DSS}$ (MOSFET), $V_{CES}$ (IGBT) sowie maximale Gate-Source-/Gate-Emitter-Spannung $V_{GS(\text{max})}$ / $V_{GE(\text{max})}$ (Überschreitung zerstört das Gate-Oxid irreversibel!).
- **Leitverluste:** $R_{DS(\text{on})}$ bei konkreter Gate-Spannung (Standard-Level vs. Logic-Level MOSFET beachten!) und Temperatur (steigt bei Si-MOSFETs mit der Temperatur stark an) bzw. $V_{CE(\text{sat})}$ bei BJT/IGBT.
- **Schaltparameter:** Gesamte Gate-Ladung $Q_g$, Schwellspannung $V_{GS(\text{th})}$, Schaltzeiten ($t_r$, $t_f$) und bei IGBTs der Abschalt-Schweifstrom (Tail Current).
- **Safe Operating Area (SOA) und thermischer Widerstand ($R_{thJC}$, $R_{thJA}$):** Begrenzen den zulässigen Betrieb im Linearbereich (z. B. beim Einschaltvorgang, Kurzschluss oder im linearen Reglerbetrieb), in dem gleichzeitig hohe Spannung und hoher Strom anliegen (`SRC-AN-INFINEON-MOSFET`).

## 5. Typische Fehlerbilder und Ausfallmechanismen

### Physikalische Ursachen vs. sichtbares Symptom (`SRC-AN-INFINEON-MOSFET`)

Ein zerstörter Leistungshalbleiter ist in der Werkstattpraxis häufig **ein Folgeschaden (Symptom)** und nicht die eigentliche Primärursache. Häufige Ausfallmechanismen laut Hersteller-Applikationsschriften (`SRC-AN-INFINEON-MOSFET`):

1. **Thermische Überlastung / SOA-Verletzung:** Schlechte Kühlung (ausgetrocknete Wärmeleitpaste, lockerer Befestigungsclip, blockierter Lüfter), Überlast am Ausgang oder Betrieb im unzulässigen Linearbereich (z. B. durch zu niedrige Gate-Spannung) führen zu lokaler Überhitzung (Hot-Spot / Thermal Runaway) und zum Legieren/Kurzschluss der Drain-Source- bzw. Kollektor-Emitter-Strecke.
2. **Fehlerhafte Gate-Ansteuerung:** Zu langsame Schaltflanken (erhöhte Schaltverluste), zu niedrige Gate-Treiber-Versorgungsspannung (MOSFET schaltet nicht voll durch -> hoher $R_{DS(\text{on})}$) oder fehlender/hochohmiger Gate-Pulldown-Widerstand (Gate floatet beim Einschalten).
3. **Parasitäres Wiedereinschalten ($dv/dt$- / Miller-Effekt) und Querstrom (Shoot-Through):** In Halb- und Vollbrücken kann eine steile Spannungsflanke am Schaltknoten über die Miller-Kapazität $C_{gd}$ das Gate des eigentlich gesperrten Partners kurzzeitig über $V_{GS(\text{th})}$ anheben -> gleichzeitiges Leiten von High-Side und Low-Side führt zum harten Zwischenkreis-Kurzschluss.
4. **Überspannung / Lawinendurchbruch (Avalanche) durch defekten Snubber:** Induktive Abschaltspitzen (Streufeld des Transformators oder Motors) überschreiten $V_{DSS}$, wenn die RCD-Clamp- oder Snubber-Schaltung unterbrochen oder gealtert ist.
5. **Gate-Oxid-Durchbruch mit Rückwirkung auf den Treiber:** Schlägt bei einem Drain-Source-Ausfall die hohe Zwischenkreisspannung auf das Gate durch, brennt häufig der **Gate-Vorwiderstand ($R_G$)** durch und der **Gate-Treiber-IC** bzw. PWM-Controller wird mitzerstört.
6. **Parallele MOSFET-Bänke:** In leistungsstarken Invertern, Motorcontrollern oder Netzteilen arbeiten mehrere MOSFETs parallel. Fällt ein einzelner Transistor niederohmig aus, legt er die gesamte Bank lahm; ein zuvor hochohmig ausgefallener oder thermisch vorgeschädigter Transistor überlastet die übrigen parallelen Transistoren. Zudem können unterschiedliche Typen/Chargen zu ungleicher dynamischer Stromaufteilung führen.

## 6. Geeignete Messverfahren

| Ziel der Prüfung | Messverfahren | Betriebszustand | Hinweis |
|---|---|---|---|
| **Zwingende Sicherheitsprüfung vor jeder Messung** | `measurement_hv_discharge_verify_014` | Allpolig getrennt & entladen | Zwischenkreis- und Snubber-Kondensatoren sicher entladen und 0 V verifizieren |
| Systematische statische MOSFET-/IGBT-Prüfung | `measurement_mosfet_static_011` | Spannungsfrei, ausgebaut (für eindeutige Aussage) | Gate vor D-S-Prüfung kurz gegen Source entladen! G-S, G-D, D-S in beiden Polaritäten prüfen |
| Statische BJT-Prüfung (B-E, B-C, C-E) | `measurement_diode_test_008` | Spannungsfrei, ausgebaut | B-E und B-C wie Dioden in beiden Polaritäten prüfen; C-E muss in beiden Richtungen `OL` sein |
| Prüfung von Gate-Vorwiderstand ($R_G$), Gate-Pulldown und Source-Shunt | `measurement_resistance_isolated_006` | Spannungsfrei, ggf. isoliert | Zwingend nach jedem MOSFET-/IGBT-Defekt prüfen! |
| Vorprüfung auf Kurzschluss in bestückter Schaltung | `measurement_resistance_incircuit_005` | Spannungsfrei & entladen | Nur orientierend; Parallelschaltungen und Wicklungen beachten |
| Prüfung der Gate-Treiber-Versorgungsspannung (ohne defekten MOSFET!) | `measurement_dc_voltage_rail_001` | Eingeschaltet (strombegrenzt / ohne Leistungsspannung) | Verifiziert, ob der Treiber-IC korrekt versorgt wird |
| Dynamische Prüfung von Gate-Signal, Schaltknoten und Totzeit | `measurement_ripple_oscilloscope_012` | Eingeschaltet (mit Sicherheits-/Tastkopfkonzept!) | Zeigt saubere Flanken, Gate-Pegel, Ringing und Shoot-Through-Risiko; an nicht-isolierten Primärkreisen ausschließlich Differenzialtastkopf nutzen (`SRC-AN-ADI-SMPS-LAB`) |

### Ablauf der statischen Basisprüfung (ausgebaut, ESD-geschützt)

- **BJT (NPN-Beispiel; bei PNP Polarität umkehren):**
  1. Rot an Basis, Schwarz an Emitter -> typische Si-PN-Flussspannung; umgekehrt -> `OL`.
  2. Rot an Basis, Schwarz an Kollektor -> typische Si-PN-Flussspannung (oft minimal niedriger als B-E); umgekehrt -> `OL`.
  3. Kollektor gegen Emitter -> `OL` in beiden Polaritäten.
- **N-Kanal-MOSFET (bei P-Kanal Polarität umkehren):**
  1. Gate gegen Source und Gate gegen Drain im Widerstandsbereich -> muss hochohmig (`OL`) sein.
  2. Gate kurz mit Source verbinden (entladen).
  3. Diodentest: Rot an Source, Schwarz an Drain -> Body-Diode leitet (typischer Si-Erfahrungswert ca. 0,4–0,7 V); umgekehrt (Rot an Drain, Schwarz an Source) -> `OL`.
  4. *Optionaler Schalt-Funktionstest am isolierten MOSFET:* Nur sinnvoll, wenn die DMM-Diodentest-Leerlaufspannung über $V_{GS(\text{th})}$ des konkreten MOSFETs liegt (oft bei Logic-Level-Typen, bei vielen Standard-HV-MOSFETs reicht die DMM-Spannung dafür nicht aus!). Gate kurz positiv gegen Source aufladen (Rot an G, Schwarz an S) -> danach sollte D-S niederohmig/leitfähig bleiben, bis Gate wieder gegen Source entladen wird.
- **IGBT:** Wie MOSFET (G-E und G-C hochohmig `OL`), aber C-E zeigt **nur dann** eine Freilaufdiode, wenn laut Datenblatt eine Co-Pack-Diode im Gehäuse integriert ist — sonst `OL` in beiden Richtungen!

## 7. Grenzen der Messverfahren

- **DMM-Prüfspannung unterhalb $V_{GS(\text{th})}$:** Ein Standard-DMM (Leerlaufspannung im Diodentest oft 2–3 V) kann viele Hochvolt-MOSFETs oder IGBTs mit $V_{GS(\text{th})} > 3\text{ V}$ gar nicht aufsteuern. Das Nicht-Schalten beim manuellen DMM-Gate-Ladetest beweist daher **keinen** Defekt!
- **Parallele MOSFET-Bänke:** Ist in einer Bank aus vier parallelen MOSFETs ein einziger zwischen Drain und Source kurzgeschlossen, messen im eingebauten Zustand **alle vier** kurzgeschlossen. Ohne gezieltes Auslöten (oder sehr empfindliche Milliohm-/Wärmebild-Lokalisierung) lässt sich der defekte Einzeltransistor nicht sicher identifizieren — und nach dem Ausbau müssen alle übrigen Transistoren der Bank einzeln geprüft werden.
- **Statischer Test erkennt kein dynamisches Versagen:** Ein leicht geschädigter MOSFET oder BJT kann im kalten Diodentest völlig unauffällig sein, aber bei hoher Sperrspannung durchbrechen, einen stark erhöhten $R_{DS(\text{on})}$ aufweisen oder eine geschwächte Stromverstärkung $h_{FE}$ besitzen.
- **Darlington-Transistoren und interne Schutzstrukturen:** Transistoren mit internem Basis-Emitter-Widerstand, integrierter Freilaufdiode oder Darlington-Aufbau zeigen vom Standard-BJT abweichende Messwerte -> Datenblatt-Innenschaltbild prüfen!

## 8. Interpretation möglicher Messergebnisse

| Beobachtetes Messergebnis | Fachliche Interpretation | Wirkung auf Hypothesenstatus |
|---|---|---|
| Isolierter MOSFET/IGBT: Niederohmige Verbindung zwischen Gate und Source/Drain | Gate-Oxid zerstört -> Bauteil defekt; hohe Wahrscheinlichkeit für Folgeschaden an $R_G$ und Gate-Treiber | Transistordefekt `supported` (bestätigt); Hypothese „Gate-Treiber/R_G beschädigt“ sofort mitprüfen! |
| Isolierter MOSFET (Gate zuvor entladen): ~0 V zwischen Drain und Source in beiden Richtungen | Drain-Source-Strecke kurzgeschlossen | Transistordefekt `supported` (bestätigt); **Primärursache (Treiber, Kühlung, Snubber, Last) bleibt `unresolved`!** |
| Isolierter BJT: C-E leitfähig (~0 V oder kleiner Wert) in beiden Richtungen | Kollektor-Emitter-Durchbruch/Kurzschluss | BJT-Defekt `supported` (bestätigt) |
| Isolierter MOSFET: G-S/G-D `OL`, Body-Diode nur in einer Richtung leitfähig | Statische Basisprüfung bestanden | Grober Kurzschluss `contradicted`; volle Funktion unter Nennspannung/Last noch nicht bewiesen |
| Gate-Vorwiderstand $R_G$ nach MOSFET-Ausfall hochohmig oder `OL` | Rückschlag vom zerstörten MOSFET in den Gate-Pfad | Defekt von $R_G$ `supported`; Gate-Treiber-Ausgang zwingend prüfen |
| Alle MOSFETs einer parallelen Bank messen eingebaut ~0 Ohm D-S | Mindestens ein Transistor der Bank (oder ein Bauteil auf dem gemeinsamen Bus) ist kurzgeschlossen | Einzelzuordnung `unresolved` — Bank schrittweise isolieren und alle Transistoren einzeln prüfen |

## 9. Typische Fehldiagnosen und Fallstricke

- **„Neuen MOSFET einlöten und einschalten“ (häufigster kostspieliger Werkstattfehler):** Wird ein kurzgeschlossener MOSFET ersetzt, ohne vorher Gate-Widerstand, Gate-Treiber-IC, Treiber-Versorgung, Snubber/Clamp, Source-Shunt, Kühlung und nachgeschaltete Last zu prüfen, brennt der neue Transistor oft im Moment des Einschaltens erneut durch (`SRC-AN-INFINEON-MOSFET`, `SRC-GH-EMERSONEIMS`).
- **Scheinbarer Drain-Source-Kurzschluss durch statisch geladenes Gate:** Beim Hantieren ohne ESD-Schutz oder durch vorheriges Berühren des Gates mit der Messspitze bleibt der MOSFET eingeschaltet -> vor der D-S-Prüfung Gate immer kurz mit Source verbinden!
- **Nur einen defekten MOSFET in einer parallelen Bank tauschen:** Die verbleibenden Transistoren haben häufig thermischen Stress abbekommen oder weichen bei gemischten Herstellern/Chargen in $V_{GS(\text{th})}$ und $R_{DS(\text{on})}$ ab, was zu erneuter Stromunsymmetrie führt. Immer alle parallel geschalteten Exemplare einzeln testen und Ersatz gemäß Hersteller-/Datenblattspezifikation konsistent ausführen.
- **Pauschalisieren von Ausfallmustern:** Weder fällt jeder MOSFET zwangsläufig kurzgeschlossen aus, noch ist bei jedem MOSFET-Defekt automatisch der Gate-Treiber zerstört — beides wird nicht geraten, sondern gemessen!
- **Missachten von Isolierscheiben beim Wiedereinbau:** Ein nicht isoliert montierter TO-220-MOSFET legt Drain direkt auf einen geerdeten oder anderweitig verbundenen Kühlkörper -> sofortiger Kurzschluss beim Einschalten.

## 10. Sinnvolle Folgemessungen

1. **Unmittelbar nach bestätigtem MOSFET-/IGBT-Kurzschluss (noch spannungsfrei):**
   - Gate-Vorwiderstand ($R_G$), Gate-Pulldown-Widerstand und Source-/Emitter-Shunt isoliert messen (`measurement_resistance_isolated_006`).
   - Ausgangspin des Gate-Treiber-ICs bzw. PWM-Controllers gegen Treiber-GND und Treiber-$V_{CC}$ per Diodentest prüfen (`measurement_diode_test_008`).
   - Vorgeschaltete Sicherung, Brückengleichrichter und Snubber-/Clamp-Bauteile prüfen.
   - Bei parallelen MOSFET-Bänken **jeden einzelnen** Transistor und seinen individuellen Gate-Widerstand prüfen.
2. **Vor dem Einbau neuer Leistungshalbleiter (sofern Schaltung es sicher zulässt):**
   - Ohne bestückten Leistungstransistor (und ohne anliegende gefährliche Zwischenkreisspannung, bzw. mit separater sicherer Hilfsversorgung) prüfen, ob der Gate-Treiber ein sauberes, rechteckiges Gate-Ansteuersignal mit korrektem Pegel und sauberer Totzeit liefert (`measurement_ripple_oscilloscope_012`).
3. **Mechanisch-thermische Prüfung vor Wiederinbetriebnahme:**
   - Planheit des Kühlkörpers, Anpressdruck, Wärmeleitpaste/Wärmeleitpad und Isolationsdurchgang zwischen Gehäusefahne und Kühlkörper prüfen (`measurement_continuity_007`).

## 11. Statische Basisprüfung vs. Beurteilung unter realen Betriebsbedingungen

| Prüfebene | Was wird erfasst? | Was bleibt unerkannt? |
|---|---|---|
| **Statische Basisprüfung (`measurement_mosfet_static_011`, `measurement_diode_test_008`)** | Gate-Oxid-Durchbruch, Drain-Source-/Kollektor-Emitter-Kurzschluss, unterbrochene Übergänge, Polarität der Body-Diode | Realer $R_{DS(\text{on})}$ bei Nennstrom und Betriebstemperatur, Sperrspannungsfestigkeit bei Nenn-Zwischenkreisspannung, dynamische Schaltflanken, Miller-Effekt / parasitäres Einschalten, $h_{FE}$-Verlust, thermisches Verhalten am Kühlkörper |
| **Beurteilung unter realen Betriebsbedingungen** | Gate-Spannungspegel und Schaltflanken (Oszilloskop), Schaltknoten-Überschwinger (Snubber-Wirkung), Totzeit in Halb-/Vollbrücken, Stromaufnahme und Temperaturverlauf unter steigender, zunächst strombegrenzter Last | Erfordert stufenweise, strombegrenzte Inbetriebnahme und bei netzverbundenen Stufen geeignete galvanisch getrennte Messtechnik (Differenzialtastkopf) |

## 12. Quellenbasis und Evidenzeinordnung

- **Primäre Herstellerquellen:** Leistungs-MOSFET-Ausfallursachen, SOA, Gate-Drive und parasitäre Effekte (`SRC-AN-INFINEON-MOSFET`), korrekte Schaltknoten-Messtechnik (`SRC-AN-ADI-SMPS-LAB`) und Messsicherheit (`SRC-STD-IEC61010-FLUKE`).
- **Methodische Quellen:** Trennung von Beobachtung und Befund (`SRC-GH-CIRCUITLENS`), In-Circuit-Fallstricke (`SRC-GH-EEVBLOG-WIKI`) sowie thematischer Prüfimpuls für Ursache-vs.-Folgeschaden-Analyse ohne Textübernahme (`SRC-GH-EMERSONEIMS`).
- **Datenblattpflicht:** Pinout, Kanal-Typ, $V_{DSS}$/$V_{CES}$, $V_{GS(\text{max})}$, $V_{GS(\text{th})}$, $R_{DS(\text{on})}$, integrierte Freilaufdioden und SOA sind zwingend dem Datenblatt des exakt verbauten Halbleiters zu entnehmen.
