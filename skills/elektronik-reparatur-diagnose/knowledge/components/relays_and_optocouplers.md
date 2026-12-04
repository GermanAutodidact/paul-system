---
id: comp_relays_and_optocouplers
title: "Relais und Optokoppler"
category: components
component_family: "Galvanisch trennende Schalt- und Koppelelemente (Elektromechanische Relais, Halbleiterrelais/SSR, Optokoppler)"
status: verified
summary: "Systematische Bauteildiagnostik für elektromechanische Relais (Spule, Kontaktabbrand, Verkleben) und Optokoppler (LED, Fototransistor, CTR-Alterung und Feedback-Prüfung) inklusive Trennung zwischen Ansteuer- und Lastkreis."
evidence_basis:
  - manufacturer_datasheet
  - manufacturer_application_note
  - physics_calculation
  - multiple_independent_sources
safety_level: mains_or_high_energy
terminals:
  - "Spulenanschlüsse A1 / A2 (Relais-Steuerseite)"
  - "Schaltkontakte COM / NO (Schließer) / NC (Öffner) (Relais-Lastseite)"
  - "Anode (A) und Kathode (K) der internen IR-LED (Optokoppler-Eingangsseite)"
  - "Kollektor (C) und Emitter (E) bzw. Ausgangspins (Optokoppler-Ausgangsseite)"
typical_failure_modes:
  - "Kontaktabbrand, Oxid- oder Sulfidbelag auf Relaiskontakten mit stark erhöhtem Übergangswiderstand und Erhitzung unter Last"
  - "Verklebte oder verschweißte Relaiskontakte (dauerhaft geschlossen trotz abgeschalteter Spule)"
  - "Unterbrochene Relaisspule, mechanisch klemmender Anker oder fehlende Ansteuerspannung durch defekten Treibertransistor/Freilaufdiode"
  - "CTR-Alterung (Degradation des Stromübertragungsverhältnisses) bei Optokopplern durch thermisch beschleunigte Alterung der internen IR-LED"
  - "Kurzschluss oder Unterbrechung der Optokoppler-LED bzw. des Fototransistors sowie Verlust der galvanischen Isolationsfestigkeit"
in_circuit_test_limits: "Bei Relais verfälschen parallele Freilaufdioden und Treiberstufen die Spulen-Widerstandsmessung, während parallele Lasten oder Entstör-Snubber (RC-Glieder) den Kontaktzustand scheinbar verändern können. Bei Optokopplern ist eine reine statische Diodenmessung der LED nicht ausreichend, weil gealterte Optokoppler mit stark abgesunkenem CTR im Diodentest noch völlig normal wirken."
related_measurements:
  - measurement_hv_discharge_verify_014
  - measurement_voltage_drop_003
  - measurement_continuity_007
  - measurement_resistance_isolated_006
  - measurement_diode_test_008
  - measurement_dc_voltage_rail_001
  - measurement_dc_current_series_004
source_references:
  - SRC-STD-IEC61010-FLUKE
  - SRC-AN-MICROCHIP-AN27
  - SRC-GH-SMPS-GUIDE
  - SRC-GH-EEVBLOG-WIKI
  - SRC-GH-CIRCUITLENS
last_reviewed: "2026-11-19"
---

# Relais und Optokoppler

## 1. Funktion und physikalisches Prinzip

Relais und Optokoppler verbinden einen Steuerkreis mit einem davon **galvanisch getrennten** Last- oder Regelkreis, nutzen jedoch unterschiedliche physikalische Prinzipien:

- **Elektromechanische Relais:** Ein Strom durch die Erregerspule erzeugt ein Magnetfeld, das einen beweglichen Anker anzieht und mechanische Schaltkontakte öffnet (Öffner / NC) oder schließt (Schließer / NO). Durch den mechanischen Luftspalt wird eine hohe galvanische Trennung erreicht, gleichzeitig entstehen beim Abschalten induktiver oder kapazitiver Lasten Lichtbögen, die die Kontakte verschleißen.
- **Halbleiterrelais (SSR — Solid State Relay):** Schalten Lasten kontaktlos über Optokoppler/Optotriacs und Leistungshalbleiter (Triac, antiparallele Thyristoren oder MOSFETs). Sie verschleißen nicht mechanisch, weisen jedoch Durchlassspannungsabfälle, Leckströme und thermische Verlustleistung auf.
- **Optokoppler:** Übertragen Signale optisch über eine interne Infrarot-LED (Eingang) und einen lichtempfindlichen Empfänger (meist Fototransistor, seltener Fototriac, Fotodiode oder Logik-Ausgangsstufe) durch eine transparente Isolationsbarriere. Die zentrale Kenngröße eines Fototransistor-Optokopplers ist das **Current Transfer Ratio (CTR)**:

$$\text{CTR} = \frac{I_C}{I_F} \cdot 100\,\%$$

## 2. Einsatzbereiche in realen Geräten

- **Elektromechanische Relais:** Netzschaltung von Heizelementen, Motoren, Kompressoren und Pumpen in Haushaltsgeräten (Waschmaschinen, Kaffeemaschinen, Staubsauger, Backöfen), Soft-Start-Überbrückung von NTC-Einschaltstrombegrenzern in größeren Netzteilen, Sicherheitsabschaltung und Ausgangsfreigabe in Labornetzteilen und Audioverstärkern.
- **Optokoppler:**
  - *Analoge Rückkopplung in Schaltnetzteilen:* Übertragen das Fehlersignal eines sekundärseitigen Shunt-Reglers (z. B. TL431-Klasse) über die Isolationsbarriere zurück zum primärseitigen PWM-Controller (`SRC-GH-SMPS-GUIDE`, `SRC-AN-MICROCHIP-AN27`).
  - *Digitale galvanische Trennung:* Steuer- und Meldesignale in Motorsteuerungen, Ladegeräten, Industriesteuerungen (SPS-Ein-/Ausgänge) und Messgeräten.
  - *Nulldurchgangserkennung (Zero-Crossing) und Triac-Ansteuerung:* Optotriacs in Haushaltsgeräten.

## 3. Anschlüsse, Bauformen und Kennzeichnung

- **Relais:** Typisch 4, 5, 6 oder 8 Pins (Spule `A1`/`A2`, gemeinsamer Kontakt `COM`, Schließer `NO`, Öffner `NC`; bei 2-poligen Relais doppelt ausgeführt). Bei polarisierten/bistabilen Relais Polung der Spule im Datenblatt beachten. Auf dem Gehäuse stehen üblicherweise Spulennennspannung (DC oder AC!) sowie Kontaktbelastbarkeit (Strom, Spannung, Lastart AC/DC).
- **Optokoppler:** Häufig 4-Pin-DIP/SMD (z. B. generische Fototransistor-Familien) oder 6-/8-Pin-Gehäuse (z. B. mit Basisanschluss, Optotriac oder High-Speed-Logikausgang). Pin 1 (Anode der LED) ist durch Punkt oder Kerbe markiert. Die genaue Pinbelegung und der Typ (Fototransistor vs. Fototriac vs. AC-Eingang mit zwei antiparallelen LEDs) müssen zwingend am konkreten Datenblatt geprüft werden.

## 4. Elektrische Eigenschaften und Datenblattparameter

> [!IMPORTANT]
> Spulenwiderstand, Anzugs-/Abfallspannung, Kontaktmaterial sowie CTR-Klassen (Rang/Binning) und LED-Flussspannung sind streng modellabhängig. Immer das Datenblatt des konkret verbauten Typs heranziehen (`datasheet_value`).

Relevante Parameter:

- **Relais:**
  - *Spulenseite:* Nennspannung, Spulenwiderstand bei 20 °C, garantierte Anzugsspannung (*Must-Operate*) und Abfallspannung (*Must-Release*).
  - *Kontaktseite:* Maximaler Schaltstrom und Schaltspannung (DC-Schaltvermögen ist wegen fehlendem Nulldurchgang deutlich kleiner als AC!), minimaler Schaltstrom (zu kleine Ströme an Leistungskontakten durchbrechen Oxidschichten nicht!), Kontaktwiderstand im Neuzustand.
  - *Beschaltung:* Bei DC-Relaisspulen ist fast immer eine **Freilaufdiode** antiparallel zur Spule verbaut, um die Abschalt-Induktionsspannung zu begrenzen und den Treibertransistor zu schützen.
- **Optokoppler:**
  - *Eingang:* LED-Vorwärtsstrom $I_F$, typische IR-LED-Vorwärtsspannung $V_F$ (bei IR-LEDs laut Datenblatt meist niedriger als bei sichtbaren LEDs), maximale Sperrspannung $V_R$.
  - *Übertragung:* **CTR** bei definiertem $I_F$ und $V_{CE}$ (inkl. Temperatur- und Alterungs-Derating!), Sättigungsspannung $V_{CE(\text{sat})}$, Schaltzeiten ($t_r$, $t_f$).
  - *Isolation:* Zulässige Isolationsspannung und Kriech-/Luftstrecke (sicherheitskritisches Bauteil — nur durch gleichwertig zertifizierte Typen ersetzen!).

## 5. Typische Fehlerbilder und Ausfallmechanismen

### Elektromechanische Relais
1. **Kontaktabbrand und verkokte Kontaktflächen:** Durch Schaltlichtbögen (besonders bei Heizelementen, Motoren und hohen Einschaltströmen) steigt der Übergangswiderstand stark an. Das Relais klickt zwar hörbar, aber die Last erhält zu wenig Spannung oder fällt aus; die Relais-Lötstellen erhitzen sich stark und lösen sich aus.
2. **Verklebte / verschweißte Kontakte:** Hohe Einschaltstromspitzen (z. B. kapazitive Netzteillasten) verschweißen die Kontakte dauerhaft — die Last bleibt trotz abgeschalteter Steuerung dauerhaft eingeschaltet.
3. **Spulen- oder Ansteuerfehler:** Unterbrochene Spule (`OL`), gealterter Vor- bzw. Siebkondensator im kapazitiven Hilfsnetzteil (Spulenspannung zu niedrig -> Relais flattert oder zieht nicht sauber an) oder zerstörter Treibertransistor nach Ausfall der Freilaufdiode.

### Optokoppler
1. **CTR-Alterung (Degradation):** Die Lichtausbeute der internen Infrarot-LED nimmt über Betriebsdauer, hohen Vorwärtsstrom und hohe Umgebungstemperatur (z. B. nahe Leistungsbauteilen im Schaltnetzteil) kontinuierlich ab. Der CTR sinkt schleichend. Im SMPS-Regelkreis kann der Fototransistor den Feedback-Pin irgendwann nicht mehr ausreichend gegen Masse ziehen — Folgen sind **hochdriftende Ausgangsspannung, OVP-Abschaltung, Hiccup-Modus oder Instabilität unter Last**.
2. **Unterbrochene oder kurzgeschlossene LED:** Kein Feedback-Signal mehr möglich; bei Primär/Sekundär-Feedback führt dies oft zu sofortiger Überspannungs-Schutzabschaltung oder Hochlaufen der Ausgangsspannung.
3. **Leckstrom oder Kurzschluss am Fototransistor:** Der Ausgang bleibt dauerhaft leitend (oder leckt stark bei Wärme), sodass ein Schaltnetzteil gar nicht mehr anläuft oder stark abregelt.

## 6. Geeignete Messverfahren

| Ziel der Prüfung | Messverfahren | Betriebszustand | Hinweis |
|---|---|---|---|
| Sicherheitsprüfung (bei netzverbundenen Relais/Optokopplern) | `measurement_hv_discharge_verify_014` | Allpolig getrennt & entladen | Vor Arbeiten im Primärkreis zwingend Spannungsfreiheit bestätigen |
| Prüfung der Relais-Ansteuerspannung bzw. Optokoppler-Spannungen | `measurement_dc_voltage_rail_001` | Eingeschaltet | Trennt sofort zwischen Ansteuerfehler und Bauteildefekt; Potenzialdomäne (Primär vs. Sekundär!) beachten |
| Prüfung des realen Relais-Kontaktwiderstands unter Last | `measurement_voltage_drop_003` | Eingeschaltet unter realer Last | Entscheidendes Verfahren für abgebrannte Relaiskontakte! |
| Prüfung der Relaisspule und isolierter Kontakte | `measurement_resistance_isolated_006` | Spannungsfrei, isoliert | Spulenwiderstand gegen Datenblatt prüfen; im angezogenen Zustand (über externes Labornetzteil an Spule) Kontaktwiderstand prüfen |
| Schnelle Prüfung auf verklebte Kontakte / Spulendurchgang | `measurement_continuity_007` | Spannungsfrei | Prüft, ob NO-Kontakt im Ruhezustand wirklich offen (`OL`) ist |
| Basisprüfung der Optokoppler-LED und des Ausgangs | `measurement_diode_test_008` | Spannungsfrei, isoliert | Prüft LED auf Durchgang/Kurzschluss und Ausgang auf groben Schluss (aber misst keinen CTR!) |
| Funktions-/CTR-Prüfung am ausgebauten Optokoppler | `measurement_dc_current_series_004` | Ausgebauter Prüfaufbau (strombegrenzt, Kleinspannung) | Definierten LED-Strom $I_F$ über Vorwiderstand einspeisen und Kollektorstrom $I_C$ bzw. Durchschalten bei gegebener $V_{CE}$ messen |

### Spezifische Sicherheitsanforderungen

- Relaiskontakte und Optokoppler überbrücken sehr häufig die **Isolationsbarriere zwischen Netzspannung und Schutzkleinspannung**. Vor jeder Messung eindeutig klären, welche Pins auf Netz-/Primärpotenzial und welche auf Sekundärpotenzial liegen (`SRC-STD-IEC61010-FLUKE`).
- Beim Ersatz eines Optokopplers in einem Schaltnetzteil unbedingt die Sicherheitszulassung (Kriechstrecke/Bauform) und die CTR-Klasse beachten.

## 7. Grenzen der Messverfahren

- **„Relais klickt“ beweist keinen intakten Kontakt:** Ein hörbares Klicken bestätigt lediglich die mechanische Ankerbewegung, sagt aber nichts darüber aus, ob der Kontakt unter Last niederohmig schließt.
- **Stromlose Kontakt-Durchgangsprüfung täuscht oft:** Ein stark abgebrannter oder oxidierter Relaiskontakt kann bei wenigen Milliampere Prüfstrom des DMM noch wenige Ohm zeigen, unter mehrampere-starker Heizungs- oder Motorlast jedoch viele Volt abfallen lassen oder sofort überhitzen.
- **Diodentest erkennt keine CTR-Alterung beim Optokoppler:** Eine gealterte IR-LED zeigt im Diodentest oft eine völlig normale Vorwärtsspannung (typischer Erfahrungswert bei IR-LEDs häufig etwa 1,0–1,3 V, typabhängig laut Datenblatt), erzeugt aber kaum noch Licht — der Fototransistor schaltet dann nicht mehr ausreichend durch.
- **In-Circuit-Messung an Relaisspule:** Die antiparallele Freilaufdiode verfälscht je nach Polarität der DMM-Messspitzen den gemessenen Spulenwiderstand.

## 8. Interpretation möglicher Messergebnisse

| Beobachtetes Messergebnis | Fachliche Interpretation | Wirkung auf Hypothesenstatus |
|---|---|---|
| Nennspannung liegt an Relaisspule an, aber über dem geschlossenen NO-Kontakt fällt unter Last deutliche Spannung ab (oder volle Versorgungsspannung) | Kontakt abgebrannt/hochohmig oder Anker schließt nicht vollständig | Hypothese „Relaiskontakt defekt“ wird `supported` |
| Keine oder deutlich zu niedrige Spannung an Relaisspule trotz aktivem Schaltbefehl | Fehler liegt **vor** dem Relais (Treibertransistor, Mikrocontroller-Ausgang, Hilfsversorgung / gealterter Kondensator) | Hypothese „Relais defekt“ `weakened`; Ansteuer- und Versorgungspfad untersuchen |
| NO-Kontakt misst im spannungslosen, ausgebauten Zustand nahe 0 Ohm | Kontakte verklebt/verschweißt | Relaisdefekt `supported` (bestätigt); Last auf Überstrom/fehlende Funkenlöschung prüfen |
| Optokoppler-LED zeigt im isolierten Diodentest `OL` in beide Richtungen oder ~0 V | Interne LED unterbrochen oder kurzgeschlossen | Optokopplerdefekt `supported` (bestätigt) |
| Optokoppler-LED im Diodentest unauffällig, aber im ausgebauten Prüfaufbau sinkt $I_C / I_F$ deutlich unter die Datenblatt-CTR-Untergrenze | CTR-Degradation / LED-Alterung | Hypothese „Optokoppler gealtert“ wird `supported` (bestätigt) |
| Optokoppler-Ausgang (C-E) leitet im ausgebauten Zustand auch ohne LED-Strom ($I_F = 0$) | Fototransistor kurzgeschlossen oder starker Dunkel-Leckstrom | Optokopplerdefekt `supported` (bestätigt) |

## 9. Typische Fehldiagnosen und Fallstricke

- **Relais wegen fehlendem Klicken sofort tauschen:** Sehr oft ist nicht das Relais, sondern der vorgeschaltete Sieb- oder X2-Kondensator der Hilfsversorgung oder der Treibertransistor defekt — die Spulenspannung bricht beim Einschalten einfach zusammen.
- **Nur die Relaisspule und den Kontakt stromlos prüfen:** Übersieht den häufigsten Relaisfehler in Haushaltsgeräten (abgebrannte Kontakte mit hohem Übergangswiderstand unter Last).
- **Optokoppler nach bestandenem Diodentest für „gut“ erklären:** Übersieht CTR-Alterung, die eine klassische Ursache für instabile oder periodisch abschaltende Schaltnetzteile ist.
- **Falsches CTR-Binning beim Optokoppler-Ersatz:** Ein Ersatz-Optokoppler mit stark abweichendem CTR kann die Schleifenverstärkung (Loop Gain) eines Schaltnetzteils verändern und Schwingungen verursachen.
- **Vergessen der Freilaufdiode:** Ist die Freilaufdiode an einer Relaisspule kurzgeschlossen, erscheint die Spule niederohmig und schließt den Treiber kurz; ist sie unterbrochen, zerstört die Abschaltspannung wiederholt den Treibertransistor.

## 10. Sinnvolle Folgemessungen

1. **Bei Relais-Fehlfunktion:** Zuerst im Betrieb Spannung direkt an den Spulenanschlüssen messen (`measurement_dc_voltage_rail_001`), danach bei angezogenem Relais den Spannungsabfall über den Lastkontakten unter realer Last erfassen (`measurement_voltage_drop_003`).
2. **Bei defektem Relais-Treibertransistor:** Unbedingt die Freilaufdiode über der Relaisspule prüfen (`measurement_diode_test_008`) und den Spulenwiderstand messen (`measurement_resistance_isolated_006`).
3. **Bei Verdacht auf Optokoppler-Feedbackfehler im Schaltnetzteil:** Sekundärseitigen Referenzregler (z. B. TL431-Schaltung), Feedback-Spannungsteiler und Vorwiderstand der Optokoppler-LED mitprüfen; Optokoppler ausgebaut unter definiertem $I_F$ auf reales Durchschalten / CTR testen.
4. **Bei verbrannten Relais-Lötstellen:** Leiterbahn um die Kontakt-Pads auf Verkokung (leitfähige Kohlepfade!) prüfen; verkoktes Platinenmaterial muss sauber entfernt werden.

## 11. Statische Basisprüfung vs. Beurteilung unter realen Betriebsbedingungen

| Prüfebene | Was wird erfasst? | Was bleibt unerkannt? |
|---|---|---|
| **Statische Basisprüfung (DMM-Ohm, Durchgang, Diodentest)** | Spulenunterbrechung/-kurzschluss, dauerhaft verschweißte Kontakte, offene oder kurzgeschlossene Optokoppler-LED bzw. kurzgeschlossener Fototransistor | Kontaktabbrand unter Nennstrom, Relaisflattern bei Unterspannung, CTR-Alterung bei Optokopplern, Schaltgeschwindigkeit (Bandbreite/Verzögerung) und temperaturabhängiger Dunkel-Leckstrom |
| **Beurteilung unter realen Betriebsbedingungen** | Spannungsabfall am Relaiskontakt unter Nennlast (`measurement_voltage_drop_003`), sauberes Anziehen/Abfallen bei realer Betriebsspannung, reales CTR-Verhalten bei definiertem $I_F$ und Betriebstemperatur, Regelkreisstabilität (Oszilloskop) | Erfordert Kenntnis der Potenzialdomänen und geeignete Sicherheitsmaßnahmen bei netzverbundenen Lastkreisen |

## 12. Quellenbasis und Evidenzeinordnung

- **Primäre Quellen und Normen:** Sicherheitsanforderungen an galvanisch trennende Mess- und Primärkreise (`SRC-STD-IEC61010-FLUKE`), methodische SMPS-Feedback-Diagnose (`SRC-AN-MICROCHIP-AN27`) sowie elektrotechnische Grundlagen (`physics_calculation`).
- **Ergänzende Diagnosemethodik:** SMPS-Architektur und Feedback-Rolle von Optokopplern (`SRC-GH-SMPS-GUIDE`), In-Circuit-Messgrenzen (`SRC-GH-EEVBLOG-WIKI`, `SRC-GH-CIRCUITLENS`).
- **Datenblattpflicht:** Spulennennspannung, Spulenwiderstand, Kontakt-Ratings, Optokoppler-Pinout, CTR-Klasse und Isolationszertifizierung sind stets dem Datenblatt des konkret verbauten Typs zu entnehmen.
