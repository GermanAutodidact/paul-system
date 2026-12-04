---
id: comp_smps_and_power_stages
title: "Schaltnetzteile (SMPS) und elektronische Leistungsstufen"
category: power_electronics
component_family: "Leistungselektronik-Baugruppen (Netz-Schaltnetzteile / Flyback, Forward, Halb-/Vollbrücke, DC/DC-Leistungsstufen, Snubber, Feedback-Kreise)"
status: verified
summary: "Systematische Baugruppen- und Bauteildiagnostik für Schaltnetzteile und Leistungsstufen von der Primär- und Sekundär-Topologie über Gleichrichter, Zwischenkreis, Schaltstufe, Snubber und Feedback/Optokoppler bis zu thermischen Fehlern und HV-Sicherheit."
evidence_basis:
  - manufacturer_datasheet
  - manufacturer_application_note
  - physics_calculation
  - multiple_independent_sources
safety_level: mains_or_high_energy
terminals:
  - "Netzeingang L / N (und ggf. Schutzleiter PE) — Primärseite (netzverbunden, lebensgefährlich!)"
  - "Gleichgerichteter Hochvolt-Zwischenkreis (HV+ / Primär-GND)"
  - "Schaltknoten (Switch Node), Hilfsversorgung (PWM-VCC / Aux) und Strommessknoten (CS / Shunt)"
  - "Galvanisch getrennte Sekundär-Ausgangsschienen (V_OUT+ / Sekundär-GND)"
  - "Rückkopplungsknoten (Feedback / Optokoppler-Kollektor primär, Referenz/TL431 sekundär)"
typical_failure_modes:
  - "Primärseitiger Kurzschluss (Brückengleichrichter, MOV, Zwischenkreis-Elko oder Schalt-MOSFET) mit sofortiger Auslösung der Netzsicherung"
  - "Ausfall der PWM-Controller-Anlauf- oder Hilfsversorgung (hochohmiger Startwiderstand oder ausgetrockneter kleiner VCC-Elko) -> Netzteil startet nicht oder taktet periodisch (Hiccup)"
  - "Sekundärseitiger Kurzschluss (Schottky-Gleichrichterdiode, MLCC oder nachgeschaltete Last) -> periodischer Überstromschutz (Tick-/Hiccup-Modus) trotz intakter Primärstufe"
  - "Gealterte Ausgangs-Elektrolytkondensatoren (hoher ESR) -> stark erhöhte Restwelligkeit, Spannungseinbruch unter Last, Instabilität oder Neustarts des versorgten Geräts"
  - "Defekter Feedback-Kreis (gealterter Optokoppler mit niedrigem CTR, defekte TL431-Referenz oder gedrifteter Spannungsteiler) -> falsche Ausgangsspannung, OVP-Abschaltung oder Regelschwingungen"
  - "Ausfall der Snubber-/Clamp-Schaltung (RCD-Diode, Kondensator oder Widerstand) -> Überspannungsspitzen am Schaltknoten und Folgeschaden am Primär-MOSFET"
  - "Thermische Fehler (schlechte Kühlung, ausgetrocknete Wärmeleitpaste, hohe ESR-Eigenerwärmung, gerissene Lötstellen an schweren Transformator- und Leistungs-Pins)"
in_circuit_test_limits: "Ein Schaltnetzteil ist ein geschlossener Regelkreis über eine galvanische Isolationsbarriere hinweg. Ein Defekt in einer einzigen Stufe (z. B. Sekundärkurzschluss, defekter Aux-Elko oder fehlendes Feedback) lässt das gesamte Netzteil tot erscheinen oder im Schutzmodus takten. Zudem sind Live-Messungen im netzverbundenen Primärkreis mit Standard-Oszilloskopen (PE-bezogene Tastkopfmasse!) extrem gefährlich und ohne geeignete Trennung/Differenzialtastkopf verboten."
related_measurements:
  - measurement_hv_discharge_verify_014
  - measurement_ac_voltage_input_002
  - measurement_dc_voltage_rail_001
  - measurement_voltage_drop_003
  - measurement_dc_current_series_004
  - measurement_resistance_incircuit_005
  - measurement_resistance_isolated_006
  - measurement_continuity_007
  - measurement_diode_test_008
  - measurement_capacitance_009
  - measurement_esr_010
  - measurement_mosfet_static_011
  - measurement_ripple_oscilloscope_012
source_references:
  - SRC-AN-ADI-SMPS-LAB
  - SRC-AN-ADI-AN1144
  - SRC-AN-MICROCHIP-AN27
  - SRC-AN-INFINEON-MOSFET
  - SRC-STD-IEC61010-FLUKE
  - SRC-GH-SMPS-GUIDE
  - SRC-GH-PSU-TESTS
  - SRC-GH-CIRCUITLENS
last_reviewed: "2026-11-19"
---

# Schaltnetzteile (SMPS) und elektronische Leistungsstufen

## 1. Funktion und physikalisches Prinzip

Ein Schaltnetzteil (Switch-Mode Power Supply, SMPS) wandelt eine Eingangswechsel- oder -gleichspannung über hochfrequentes Schalten (typischerweise im Bereich einiger zehn bis mehrerer hundert Kilohertz) mit hohem Wirkungsgrad und kompakter Baugröße in eine oder mehrere geregelte Ausgangsspannungen um.

### Grundarchitektur: Primärseite vs. Sekundärseite

Zentral für das Verständnis und die **Sicherheit** netzbetriebener Schaltnetzteile ist die strikte **galvanische Isolationsbarriere** (`SRC-GH-SMPS-GUIDE`, `SRC-STD-IEC61010-FLUKE`):

1. **Primärseite (netzverbunden, „heiße Seite“, Bezugspunkt Primär-GND):**
   - **Eingangs- und Schutzstufe:** Netzsicherung, Einschaltstrombegrenzer (NTC), Überspannungsschutz (MOV/Varistor) und EMI-Filter (X-/Y-Kondensatoren, Gleichtaktdrossel).
   - **Gleichrichtung und Zwischenkreis:** Brückengleichrichter und Hochvolt-Zwischenkreiskondensator (Bulk-Elko; bei 230 V AC liegt die gleichgerichtete Gleichspannung rechnerisch bei $U_\text{DC} \approx \sqrt{2} \cdot 230\text{ V} \approx 325\text{ V}$ — mit PFC-Stufe häufig noch höher, z. B. im Bereich ~380–400 V laut jeweiligem Design!).
   - **Anlauf- und Hilfsversorgung ($V_{CC}$):** Hochohmiger Anlaufwiderstand (oder interne Hochvolt-Stromquelle im IC) lädt beim Einschalten den kleinen Controller-Stützkondensator auf; sobald der Wandler anschwingt, übernimmt eine eigene **Hilfswicklung (Aux)** über Diode und Elko die Dauerversorgung des PWM-Controllers.
   - **Schaltstufe und Stromerfassung:** Leistungs-MOSFET (oder integrierter Power-Switch-IC) mit Gate-Widerstand ($R_G$) und niederohmigem Source-Strommesswiderstand (Shunt) für die Zyklus-für-Zyklus-Strombegrenzung.
   - **Snubber / Clamp-Netzwerk (z. B. RCD-Clamp oder TVS):** Absorbiert die Energie der Transformator-Streuinduktivität beim Abschalten des Transistors und begrenzt die maximale Drain-Source-Spannungsspitze.
2. **Isolationsbarriere (nur 3 gezielte Überbrückungen):**
   - Hochfrequenz-Übertrager (Leistungsübertragung),
   - Feedback-Optokoppler (Regelsignal von sekundär nach primär),
   - ggf. typgeprüfte Y-Entstörkondensatoren.
3. **Sekundärseite (galvanisch getrennt, „kalte Seite“, Bezugspunkt Sekundär-GND):**
   - **Sekundärgleichrichtung:** Schottky-, Ultrafast-Dioden oder Synchrongleichrichter-MOSFETs.
   - **Ausgangsfilter:** Low-ESR-Elektrolytkondensatoren, Polymer-/MLCC-Kondensatoren und Ausgangsdrossel (LC-Filter).
   - **Regelung / Feedback:** Präzisions-Spannungsteiler vergleicht $U_\text{out}$ mit einer sekundärseitigen Spannungsreferenz (häufig Shunt-Regler der TL431-Klasse) und steuert darüber den LED-Strom des Optokopplers.

*Häufige Topologien:* **Sperrwandler (Flyback)** für kleine bis mittlere Leistungen (einfach, mehrere Ausgänge), **Flusswandler (Forward)** sowie **Halb-/Vollbrücken- und LLC-Resonanzwandler** für höhere Leistungen; dahinter oft sekundäre DC/DC-**Buck-/Boost-Leistungsstufen**.

## 2. Einsatzbereiche in realen Geräten

- Steckernetzteile, Laptop- und Industrienetzteile, Labornetzteile.
- Interne Haupt- und Standby-Netzteile in Haushaltsgeräten, Fernsehern, Monitoren, Druckern, Audio- und Messgeräten.
- Leistungsstufen in Batterieladegeräten, Frequenzumrichtern, Wechselrichtern und Motorsteuerungen.

## 3. Anschlüsse, Bauformen und Kennzeichnung

- Auf der Platine ist die Grenze zwischen Primär- und Sekundärseite meist durch eine deutliche weiße Linie, gefräste **Luft-/Kriechstreckenschlitze** unter Transformator und Optokoppler sowie die Beschriftungen `HOT / PRIMARY` vs. `COLD / SECONDARY` gekennzeichnet.
- **Kritische Regel für jede Messung:** Primär-GND (Minuspol des Hochvolt-Zwischenkreis-Elkos) und Sekundär-GND (Masse der Ausgangsbuchse) sind **nicht** identisch und dürfen niemals über Messleitungen oder Oszilloskop-Massen verbunden werden!

## 4. Elektrische Eigenschaften und Datenblattparameter

> [!IMPORTANT]
> Ausgangsspannungen, zulässige Restwelligkeit (Ripple in $\text{mV}_\text{pp}$ bei definierter Messbandbreite), minimale/maximale Lastströme, Wirkungsgrad sowie Line-/Load-Regulation sind strikt geräte- und herstellerspezifisch (`SRC-GH-PSU-TESTS`, Abschnitt 5). Niemals Akzeptanzgrenzen erfinden; stets Typenschild, Hersteller-Spezifikation oder PWM-Controller-Datenblatt heranziehen.

Zentrale Kennwerte für die Diagnose und Abschlussprüfung (`SRC-GH-PSU-TESTS`, `SRC-AN-ADI-SMPS-LAB`):
- **Eingangsspannungsbereich und Anlaufschwelle (UVLO):** Der PWM-Controller startet erst, wenn seine $V_{CC}$ die Datenblatt-Einschaltschwelle ($V_{CC(\text{on})}$) überschreitet, und schaltet unterhalb von $V_{CC(\text{off})}$ wieder ab.
- **Line Regulation & Load Regulation:** Stabilität der Ausgangsspannung über den zulässigen Netzspannungs- und Laststrombereich.
- **Ausgangs-Ripple und Schalttransienten:** Direkt am Ausgangskondensator gemessen (`SRC-AN-ADI-AN1144`), üblicherweise bei 20 MHz Bandbreitenbegrenzung laut Datenblatt.
- **Schutzfunktionen:** Überstromschutz (OCP / Hiccup), Überspannungsschutz (OVP), Übertemperaturschutz (OTP) und Kurzschlussschutz (SCP).

## 5. Typische Fehlerbilder und Ausfallmechanismen

| Symptom | Typische Ursachenkette in der SMPS-Architektur |
|---|---|
| **Netzsicherung löst sofort (oder wiederholt) aus** | Primärseitiger Kurzschluss: Brückengleichrichter, MOV (nach Netzüberspannung), Primär-Schalttransistor (MOSFET), Zwischenkreis-Elko oder kurzgeschlossener X-Kondensator |
| **Netzteil komplett tot, Sicherung intakt, HV am Zwischenkreis vorhanden** | Unterbrochener/hochohmiger Anlaufwiderstand, kurzgeschlossener PWM-Controller (`VCC`-Pin gegen Primär-GND), offener Source-Shunt oder offener Gate-Widerstand |
| **Periodisches Ticken / Pumpen / Hiccup-Modus (Ausgang zuckt rhythmisch)** | (1) Sekundärseitiger Kurzschluss oder Überlast (z. B. defekte Sekundär-Schottky-Diode oder Lastplatine), (2) ausgetrockneter kleiner **Aux-/VCC-Stütz-Elko** auf der Primärseite (Controller startet, bricht beim Lastübergang unter UVLO ab und startet endlos neu!), (3) defekter Feedback-Kreis (OVP-Abschaltung) |
| **Ausgangsspannung zu niedrig, instabil oder bricht unter Last ein** | Ausgetrocknete Ausgangs-Elkos (hoher ESR), geschwächter Zwischenkreis-Elko (hoher Primär-Ripple), gealterter Optokoppler (CTR-Abfall), gedrifteter Feedback-Teiler oder hochohmig gedrifteter Strommess-Shunt |
| **Hohe Restwelligkeit / Störungen im versorgten Gerät (Reset-Schleifen, Brummen, Displayflackern)** | Hoher ESR oder Kapazitätsverlust der Sekundär-Siebelkos, fehlende/gerissene MLCCs, defekte Regelkreis-Kompensation (`SRC-AN-ADI-AN1144`) |
| **Ausfall nach Minuten Betrieb / thermischer Fehler** | Überhitzung durch gealterte Wärmeleitpaste, blockierten Lüfter, hohe ESR-Eigenerwärmung, kalte Lötstellen an schweren Trafo-/Gleichrichter-Pins oder thermischer Leckstrom an Sekundär-Schottky-Dioden |

## 6. Geeignete Messverfahren

### Sicherheits- und Diagnose-Reihenfolge (zwingend von spannungsfrei zu eingeschaltet!)

1. **Stufe A — Sicherheitsverifikation (allpolig vom Netz getrennt):**
   - `measurement_hv_discharge_verify_014`: Zwischenkreis-Elko(s) kontrolliert entladen und 0 V DC verifizieren (nach kurzer Wartezeit erneut prüfen!).
2. **Stufe B — Spannungsfreie Grund- und Bauteilprüfung (Primär & Sekundär):**
   - Sichtprüfung: aufgeblähte/ausgelaufene Elkos, verbrannte Widerstände/Snubber, Risse an schweren Trafo-Lötstellen, verkohlte Leiterbahnen, ausgelöste Sicherung.
   - `measurement_continuity_007` / `measurement_resistance_isolated_006`: Netzsicherung, NTC, Gleichtaktdrossel, Anlaufwiderstand, Gate-Widerstand ($R_G$) und Source-Shunt prüfen.
   - `measurement_diode_test_008`: Brückengleichrichter (alle 4 Zweige), Snubber-Diode, Sekundär-Gleichrichterdioden prüfen.
   - `measurement_mosfet_static_011`: Primär-Schalt-MOSFET auf Gate-Oxid- und Drain-Source-Schluss prüfen.
   - `measurement_resistance_incircuit_005`: Sekundär-Ausgangsschienen gegen Sekundär-GND auf harten Kurzschluss prüfen (Parallelpfade und Kondensatoraufladung beachten!).
   - `measurement_esr_010` und `measurement_capacitance_009`: Besonders **Ausgangs-Elkos** sowie den **primären Controller-Aux-Elko** und Zwischenkreis-Elko prüfen!
3. **Stufe C — Eingeschaltete Messungen (nur nach bestandener Kurzschlussprüfung und mit geeigneter Sicherheitsausrüstung!):**
   - Sekundärseitig (geringstes Risiko): `measurement_dc_voltage_rail_001` (Ausgangsspannung ohne und mit definierter Last), `measurement_ripple_oscilloscope_012` (Ausgangs-Ripple direkt am Ausgangselko mit kurzer Massefeder!).
   - Falls Sekundärseite tot oder im Hiccup und Qualifikation/Ausrüstung für Primärkreis vorhanden: `measurement_ac_voltage_input_002` (AC vor Gleichrichter), DC-Zwischenkreisspannung direkt am Bulk-Elko (mit CAT-II/III-DMM), PWM-Controller-$V_{CC}$ gegen Primär-GND (schwankende $V_{CC}$ zwischen UVLO-Schwellen bestätigt Hiccup-Zyklus!).
   - Last- und Kontaktprüfung sekundär: `measurement_voltage_drop_003` und `measurement_dc_current_series_004`.

### Zwingende Sicherheitsanforderungen (Abschnitt 11)

> [!CAUTION]
> **Lebensgefahr im Primärkreis von Schaltnetzteilen!**
> - Im Primärkreis liegen Netzspannung und gleichgerichtete Hochspannung (typisch > 300 V DC) mit hoher gespeicherter Energie im Zwischenkreiskondensator an.
> - **Oszilloskop-PE-Kurzschlussgefahr:** Die Masseklemme eines regulären netzbetriebenen Oszilloskops ist mit dem Schutzleiter (PE) verbunden! Das Anschließen an Primär-GND oder einen Primärknoten erzeugt einen **harten Netzkurzschluss mit Lichtbogen, Messgerätezerstörung und akuter Lebensgefahr**. Für Oszilloskop-Messungen im Primärkreis ausschließlich geeignete **Hochvolt-Differenzialtastköpfe** verwenden (`SRC-AN-ADI-SMPS-LAB`, `SRC-STD-IEC61010-FLUKE`).
> - **Grenzen von Trenntransformatoren:** Ein Trenntransformator hebt die Erdbezogenheit der Schaltung auf, macht jedoch die Spannung zwischen zwei Punkten im Primärkreis (z. B. HV+ und Primär-GND) **nicht** ungefährlich — Berührung beider Pole bleibt tödlich! Zudem schaltet ein vorgeschalteter FI-/RCD-Schutzschalter hinter einem Trenntransformator nicht ab.
> - Live-Messungen oberhalb der Schutzkleinspannung dürfen nur von qualifiziertem Fachpersonal mit CAT-II/III-Messgeräten und geprüften Schutzmaßnahmen durchgeführt werden.

## 7. Grenzen der Messverfahren

- **Geschlossener Regelkreis maskiert Ursachen:** Im Betrieb hängen Primärstufe, Übertrager, Sekundärgleichrichtung, Last und Feedback-Schleife voneinander ab. Eine einzelne Spannungsmessung am Ausgang (z. B. „0 V“) reicht nicht aus, um zwischen Primärfehler, Sekundärkurzschluss und Feedback-Defekt zu unterscheiden — gezielte **Stufen-Isolierung** ist erforderlich (`SRC-AN-MICROCHIP-AN27`).
- **DMM im DC-Modus übersieht Hiccup und hohen Ripple:** Ein stark verrauschter oder kurzzeitig einbrechender Ausgang kann am langsamen DMM noch einen täuschend brauchbaren Mittelwert anzeigen; erst das Oszilloskop (`measurement_ripple_oscilloscope_012`) macht Hiccup-Bursts und ESR-Ripple eindeutig sichtbar.
- **Leerlauf- vs. Lastverhalten:** Viele Schaltnetzteile benötigen eine geringe Grundlast oder verhalten sich im Leerlauf völlig unauffällig, brechen aber bei halber Nennlast sofort zusammen (z. B. bei gealtertem Zwischenkreis-Elko, hochohmigem Shunt oder gealtertem Optokoppler).
- **Hochfrequenz-Ringing durch Messaufbau:** Eine lange Oszilloskop-Masseklemme fängt das magnetische Streufeld des Schaltwandlers ein und verfälscht sowohl Ripple- als auch Schaltknotenmessungen drastisch (`SRC-AN-ADI-SMPS-LAB`, `SRC-AN-ADI-AN1144`).

## 8. Interpretation möglicher Messergebnisse

| Beobachtetes Messergebnis | Fachliche Interpretation | Wirkung auf Hypothesenstatus |
|---|---|---|
| Netzsicherung offen **und** Primär-MOSFET bzw. Brückengleichrichter misst ~0 Ohm | Bestätigter Primärkurzschluss; vor Ersatz zwingend $R_G$, Shunt, PWM-Controller und Snubber prüfen | Primärkurzschluss `supported` (bestätigt); Ursache (Snubber/Treiber/Kühlung) noch `unresolved` |
| Zwischenkreis-DC stabil vorhanden, aber PWM-Controller-$V_{CC}$ liegt bei 0 V | Anlaufwiderstand unterbrochen/hochohmig oder Kurzschluss auf der Controller-$V_{CC}$-Schiene | Hypothese „Anlaufpfad/Controller-Versorgung defekt“ `supported` |
| PWM-Controller-$V_{CC}$ pendelt rhythmisch zwischen Einschalt- und Abschaltschwelle (UVLO-Sägezahn), Sekundärseite zuckt nur kurz | Netzteil versucht wiederholt anzulaufen, schaltet aber sofort ab -> entweder Sekundärkurzschluss/Überlast, ausgetrockneter Aux-Elko oder OVP durch offenes Feedback | Eingrenzung durch (1) Last abtrennen, (2) Sekundärdioden/Elkos prüfen, (3) Aux-Elko ESR prüfen |
| Ausgangsspannung im Leerlauf korrekt, bricht aber unter Last ein **und** schaltfrequenter Ripple stark erhöht | Geschwächte Ausgangs-Elkos (ESR hoch) oder geschwächter Primär-Zwischenkreis-Elko (100/120-Hz-Ripple prüfen!) | Ripple-Frequenz trennt Primär-Elko (doppelte Netzfrequenz) vs. Sekundär-Elko (Schaltfrequenz)! (`supported`) |
| Ausgangsspannung deutlich zu hoch (oder sofortige OVP-Abschaltung ohne Sekundärkurzschluss) | Unterbrochener Feedback-Kreis (Optokoppler-CTR zu gering, defekte TL431-Referenz, offener Feedback-Widerstand) | Hypothese „Feedback-Fehler“ wird `supported` |
| Netzteil läuft nach Abklemmen der nachgeschalteten Verbraucherplatine sauber mit stabiler Spannung | SMPS selbst ist wahrscheinlich intakt; Überlast/Kurzschluss liegt auf der angeschlossenen Verbraucherplatine | Hypothese „SMPS defekt“ `weakened`/`contradicted`; Fokus auf Verbraucherplatine |

## 9. Typische Fehldiagnosen und Fallstricke

- **Nur die defekte Netzsicherung und den Primär-MOSFET tauschen:** Bleiben ein verbrannter Source-Shunt, ein offener Gate-Widerstand, ein zerstörter PWM-Controller oder ein defekter RCD-Snubber unentdeckt, zerstört der erste Einschaltversuch die neuen Teile sofort wieder (`SRC-AN-INFINEON-MOSFET`, `SRC-AN-MICROCHIP-AN27`).
- **Kleinen Primär-Anlauf-/Aux-Elko übersehen:** Dieser oft unscheinbare kleine Elko (äußerlich selten gewölbt!) nahe dem PWM-Controller trocknet durch die Umgebungswärme häufig als Erstes aus und verursacht endlose Start-/Hiccup-Schleifen.
- **Lastplatine nicht vom Netzteil trennen:** Ein Kurzschluss auf der Haupt- oder Motorplatine zwingt ein völlig intaktes Schaltnetzteil in den Schutzmodus — wer zuerst im Netzteil lötet, sucht am falschen Ende.
- **Primär- und Sekundär-Ripple verwechseln:** Eine 100-Hz-/120-Hz-Restwelligkeit am Ausgang deutet häufig auf einen ausgetrockneten **Primär-Zwischenkreis-Elko** hin, während eine hochfrequente Restwelligkeit (Schaltfrequenz) auf die **Sekundär-Ausgangs-Elkos** hinweist (`SRC-AN-ADI-AN1144`).
- **Sicherheitsrelevante Bauteile durch Standardware ersetzen:** X-/Y-Kondensatoren, Netzsicherungen, Sicherungswiderstände und Optokoppler sind Teil des elektrischen Schutzkonzepts und dürfen niemals durch nicht typgeprüfte Ersatzteile ersetzt werden.

## 10. Sinnvolle Folgemessungen

1. **Erste Triage bei totem Gerät mit integriertem SMPS:** Ausgang des Netzteils (wenn steckbar/trennbar) von der Verbraucherplatine trennen und Ausgangsspannung unter definierter Ersatzlast prüfen (`measurement_dc_voltage_rail_001`) -> sofortige Trennung „Netzteil vs. Restgerät“.
2. **Bei bestätigtem SMPS-Primärfehler (spannungsfrei & entladen):** Sicherung -> Brückengleichrichter -> Zwischenkreis-Elko -> Schalt-MOSFET (`measurement_mosfet_static_011`) -> $R_G$ & Source-Shunt (`measurement_resistance_isolated_006`) -> Snubber-Diode/Widerstand -> PWM-Controller-Pins (`measurement_diode_test_008`).
3. **Bei Hiccup-/Tick-Modus:** Sekundärdioden und Ausgangs-Rails spannungsfrei prüfen -> Aux-Elko und Sekundär-Elkos ausgebaut auf ESR/Kapazität prüfen (`measurement_esr_010`, `measurement_capacitance_009`) -> Feedback-Pfad (TL431, Spannungsteiler, Optokoppler) prüfen.
4. **Abschließende Verifikation nach Reparatur (`SRC-GH-PSU-TESTS`):**
   - Leerlauf- und Nennlast-Ausgangsspannung (`measurement_dc_voltage_rail_001`),
   - Ausgangs-Ripple direkt am Ausgangselko (`measurement_ripple_oscilloscope_012`),
   - Thermische Stabilität über mehrminütigen Lastlauf (Kühlkörper, Übertrager, Elkos, Gleichrichter),
   - Schutzleiter-/Isolations- und Sicherheitsprüfung gemäß geltenden Prüfstandards vor Gerätefreigabe.

## 11. Statische Basisprüfung vs. Beurteilung unter realen Betriebsbedingungen

| Prüfebene | Was wird erfasst? | Was bleibt unerkannt? |
|---|---|---|
| **Statische Basisprüfung (spannungsfrei: Durchgang, Ohm, Diodentest, ESR, Kapazität)** | Offene Sicherungen/Widerstände, harte Halbleiter-Kurzschlüsse (Gleichrichter, MOSFET, Sekundärdioden), ausgetrocknete Elkos (ESR/C), gerissene Lötstellen | PWM-Controller-Anlauf und Regelkreisstabilität, Optokoppler-CTR-Degradation, Snubber-Überschwinger, Windungsschluss/Kernsättigung, Line-/Load-Regulation, Ripple unter Nennlast, thermische Drift nach Aufwärmzeit |
| **Beurteilung unter realen Betriebsbedingungen** | Anlaufverhalten unter Minimal- und Nennlast, Ausgangsspannung und Load-Regulation (`SRC-GH-PSU-TESTS`), Ripple-Amplitude und -Frequenz (`measurement_ripple_oscilloscope_012`), sauberes Hiccup-/Schutzverhalten und Dauerlauf-Erwärmung | Erfordert stufenweise, abgesicherte Inbetriebnahme, geeignete Last und strikte Einhaltung der HV-/PE-Sicherheitsregeln |

## 12. Quellenbasis und Evidenzeinordnung

- **Primäre Herstellerquellen und Normen:** Oszilloskop-Ripple- und Schaltknotenmessung (`SRC-AN-ADI-SMPS-LAB`, `SRC-AN-ADI-AN1144`), systematische SMPS-Fehlersuche und Stufen-Isolierung (`SRC-AN-MICROCHIP-AN27`), Leistungs-MOSFET-Ausfallanalyse und Gate-Drive (`SRC-AN-INFINEON-MOSFET`) sowie Sicherheitsnorm IEC 61010 (`SRC-STD-IEC61010-FLUKE`).
- **Ergänzende Architektur- und Prüfmethodik:** SMPS-Baugruppengliederung (`SRC-GH-SMPS-GUIDE`), strukturierte Netzteil-Prüfverfahren (`SRC-GH-PSU-TESTS`) und evidenzbasierte Diagnose (`SRC-GH-CIRCUITLENS`).
- **Datenblatt- und Spezifikationspflicht:** Alle Nennspannungen, Lastströme, UVLO-Schwellen, Ripple-Grenzwerte und Sicherheitskomponenten müssen stets dem konkreten Geräte-Schaltplan, Typenschild und den Datenblättern der verbauten ICs und Leistungshalbleiter entnommen werden.
