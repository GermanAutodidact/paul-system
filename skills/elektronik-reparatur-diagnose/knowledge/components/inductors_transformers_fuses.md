---
id: comp_inductors_transformers_fuses
title: "Induktivitäten, Transformatoren und Sicherungen"
category: components
component_family: "Magnetische Bauelemente (Drosseln, Übertrager, Transformatoren) und Überstrom-/Übertemperaturschutzelemente (Schmelz-, PTC- und Thermosicherungen)"
status: verified
summary: "Systematische Bauteildiagnostik für Induktivitäten, Netz- und Schaltnetzteil-Transformatoren sowie Schmelz-, PTC- und Thermosicherungen inklusive Windungsschluss-Grenzen und Ursachenanalyse vor Sicherungstausch."
evidence_basis:
  - manufacturer_datasheet
  - manufacturer_application_note
  - physics_calculation
  - multiple_independent_sources
safety_level: mains_or_high_energy
terminals:
  - "Wicklungsanschluss 1 / Eingang (Induktivität, Sicherung)"
  - "Wicklungsanschluss 2 / Ausgang (Induktivität, Sicherung)"
  - "Primärwicklung(en) (Transformator / Übertrager)"
  - "Sekundärwicklung(en) und ggf. Hilfswicklung (Transformator / Übertrager)"
typical_failure_modes:
  - "Ausgelöste Schmelzsicherung (Open Circuit) als Schutzreaktion auf nachgelagerten Kurzschluss, Überlast oder alterungsbedingte Ermüdung"
  - "Ausgelöste Thermosicherung (TCO) durch Überhitzung, blockierte Kühlung oder fehlerhafte Temperaturregelung"
  - "Erhöhter bleibender Restwiderstand einer selbstrückstellenden PTC-Sicherung (Polyfuse) nach wiederholter Auslösung oder thermischer Schädigung"
  - "Wicklungsunterbrechung, abgerissener Wicklungsdraht oder kalte Lötstelle an schweren Transformator- und Drossel-Pins"
  - "Windungsschluss (teilweiser Isolationsdurchschlag zwischen Windungen) mit starkem Induktivitätsabfall und Überhitzung trotz kaum verändertem DC-Widerstand"
  - "Mechanischer Bruch des Ferritkerns (SMD-Drosseln/Übertrager) mit Verlust der Induktivität und vorzeitiger magnetischer Sättigung"
in_circuit_test_limits: "Ein einfaches Multimeter misst an Spulen und Transformatoren lediglich den Gleichstrom-Wicklungswiderstand (DCR). Ein Windungsschluss weniger Windungen verändert den DCR kaum und bleibt per Ohm-Messung oft unerkannt; hier sind Induktivitäts-, Güte- (LCR) oder Ringing-/Betriebsmessungen nötig. Bei Sicherungen kann ein paralleler Schaltungspfad Durchgang vortäuschen, sofern die Sicherung nicht isoliert oder unter Spannung per Spannungsabfall geprüft wird."
related_measurements:
  - measurement_hv_discharge_verify_014
  - measurement_continuity_007
  - measurement_resistance_incircuit_005
  - measurement_resistance_isolated_006
  - measurement_ac_voltage_input_002
  - measurement_voltage_drop_003
source_references:
  - SRC-STD-IEC61010-FLUKE
  - SRC-AN-MICROCHIP-AN27
  - SRC-GH-SMPS-GUIDE
  - SRC-GH-EEVBLOG-WIKI
  - SRC-GH-CIRCUITLENS
last_reviewed: "2026-11-19"
---

# Induktivitäten, Transformatoren und Sicherungen

## 1. Funktion und physikalisches Prinzip

### Induktivitäten (Drosseln, Spulen, Ferritperlen)
Induktivitäten speichern Energie im Magnetfeld ($E = \frac{1}{2} L I^2$) und wirken schnellen Stromänderungen entgegen ($u = L \cdot \frac{\mathrm{d}i}{\mathrm{d}t}$). Für Wechselstrom steigt ihr Blindwiderstand proportional zur Frequenz:

$$X_L = 2 \pi f L$$

Für Gleichstrom stellen sie im Idealfall nur ihren kleinen ohmschen Wicklungswiderstand (DCR) dar.

### Transformatoren und Übertrager
Transformatoren übertragen elektrische Energie magnetisch zwischen galvanisch getrennten Wicklungen. Bei konventionellen 50/60-Hz-Netztransformatoren bestimmt das Windungsverhältnis näherungsweise das Spannungsverhältnis ($\frac{U_2}{U_1} \approx \frac{N_2}{N_1}$). In Schaltnetzteilen arbeiten hochfrequente Ferrit-Übertrager — bei Sperrwandlern (Flyback) fungiert der Übertrager zudem als magnetischer Energiespeicher mit definiertem Luftspalt.

### Sicherungen (Überstrom- und Übertemperaturschutz)
Sicherungen sind gezielte Schwachstellen zum Personen-, Brand- und Leitungsschutz:
- **Schmelzsicherungen:** Unterbrechen den Stromkreis dauerhaft durch Aufschmelzen eines kalibrierten Schmelzleiters bei Überstrom (Auslösecharakteristiken: superflink `FF`, flink `F`, mittelträge `M`, träge `T`, superträge `TT`).
- **Selbstrückstellende PTC-Sicherungen (Polyfuse / Polymer-PTC):** Steigen bei Überstrom durch Eigenerwärmung sprunghaft im Widerstand an, begrenzen den Strom und kühlen nach Abschaltung der Spannung wieder in einen niederohmigen Zustand zurück.
- **Thermosicherungen (TCO — Thermal Cutoff):** Lösen einmalig und irreversibel aus, sobald eine definierte Umgebungstemperatur überschritten wird (z. B. in Transformatorwicklungen, Heizgeräten, Motoren).

## 2. Einsatzbereiche in realen Geräten

- **Induktivitäten:** Speicherdrosseln in Buck-/Boost-Schaltreglern, PFC-Drosseln, Gleichtaktdrosseln (Common-Mode-Chokes) in EMI-Netzfiltern, Ferritperlen zur HF-Entstörung auf Versorgungs- und Signalleitungen.
- **Transformatoren:** Lineare Netzteile (50/60 Hz), galvanische Trennung und Energieübertragung in Schaltnetzteilen (Primär-, Sekundär- und Controller-Hilfswicklung), Treiber- und Messübertrager.
- **Sicherungen:** Netzeingangsschutz (Primärsicherung), Batterieschutz in Ladegeräten/Akkupacks, Schutz einzelner Sekundär- oder DC-Versorgungsschienen (SMD-Sicherungen, PTC-Polyfuses), Übertemperaturschutz direkt an Transformatorwicklungen, Heizelementen oder Staubsauger-/Haushaltsmotoren.

## 3. Anschlüsse, Bauformen und Kennzeichnung

- **Induktivitäten:** 2 Anschlüsse (Standarddrossel, Ferritperle) oder 4 Anschlüsse (Gleichtaktdrossel mit zwei gekoppelten Wicklungen). Bei gekoppelten Drosseln Wicklungssinn (Punktmarkierung) beachten.
- **Transformatoren:** Mehrpolige Pin-Reihen mit klarer räumlicher Trennung zwischen Primär- und Sekundärseite (Luft- und Kriechstrecken!). Pinbelegung und Wicklungszuordnung zwingend aus Schaltplan, Platinenlayout oder Datenblatt bestimmen.
- **Schmelzsicherungen:** Glas- oder Keramikröhrchen (z. B. 5×20 mm), bedrahtete Kleinstsicherungen, SMD-Sicherungen. Aufdruck enthält Nennstrom, Charakteristik (z. B. `T` für träge, `F` für flink), Nennspannung und **Ausschaltvermögen** (`L` = niedrig / Glas, `H` = hoch / sandgefüllte Keramik).
- **Thermosicherungen:** Zylindrische Metall- oder Keramikhülsen mit aufgedruckter Nenntemperatur ($T_f$), Nennstrom und Nennspannung. **Wichtig:** Thermosicherungen werden üblicherweise gecrimpt oder geschweißt, nicht direkt heiß gelötet, da Lötwärme sie bereits während der Montage auslösen oder vorschädigen kann.

## 4. Elektrische Eigenschaften und Datenblattparameter

> [!IMPORTANT]
> Nennwerte von Induktivitäten (Induktivität, Sättigungsstrom, DCR), Transformatoren (Wicklungsdaten, Isolationsspannung) und Sicherungen (Nennstrom, Zeit-Strom-Kennlinie, Ausschaltvermögen, Nenntemperatur) sind strikt bauteil- und anwendungsspezifisch. Sie müssen immer aus dem konkreten Datenblatt oder Schaltplan entnommen werden (`datasheet_value`).

Relevante Parameter:

- **Induktivitäten:** Nenninduktivität $L$, Gleichstromwiderstand (DCR), **Sättigungsstrom $I_\text{sat}$** (Strom, bei dem der Kern magnetisch sättigt und $L$ stark abfällt), thermischer Nennstrom $I_\text{rms}$ und Eigenresonanzfrequenz (SRF).
- **Transformatoren:** Übersetzungsverhältnis, Primär-/Streuinduktivität, Wicklungswiderstände, **Isolationsfestigkeit** zwischen Primär- und Sekundärseite sowie zulässige Isolationsklasse.
- **Schmelzsicherungen:** Nennstrom $I_N$, Schmelzintegral ($I^2 t$), Zeit-Strom-Charakteristik (flink vs. träge), Nennspannung (AC vs. DC — Gleichstrom-Lichtbögen löschen schlechter!) und **Ausschaltvermögen (Breaking Capacity)**. Eine sandgefüllte Hochleistungs-Keramiksicherung (`H`) darf niemals durch eine einfache Glassicherung (`L`) ersetzt werden (Explosions-/Lichtbogengefahr!).
- **PTC-Polyfuse:** Haltestrom ($I_\text{hold}$), Auslösestrom ($I_\text{trip}$), maximaler Anfangswiderstand und zulässiger Widerstand nach Auslösung ($R_{1\text{max}}$ laut Datenblatt).

## 5. Typische Fehlerbilder und Ausfallmechanismen

1. **Ausgelöste Schmelzsicherung (Unterbrechung):**
   - *Sichthinweis ohne Gewissheit:* Ein geschwärztes oder geplatztes Glasrohr deutet häufig auf einen massiven Kurzschlussstrom hin; ein sauber durchgebrannter dünner Draht eher auf Überlast oder Ermüdung. Beides ist jedoch nur ein **Indiz**, das zwingend durch Messung stromabwärts verifiziert werden muss.
2. **Ausgelöste Thermosicherung (TCO):** Häufig im Inneren von 50-Hz-Netztransformatoren (Primärwicklung misst plötzlich `OL`) oder an Heizelementen/Motoren. Ursache ist oft thermische Überlast, blockierte Lüftung oder ein Windungsschluss.
3. **Gealterte oder teilgeschädigte PTC-Sicherung:** Nach wiederholten Auslösungen kehrt der Widerstand nicht mehr vollständig auf den ursprünglichen niedrigen Wert zurück. Folge: Spannung bricht unter Last ein, obwohl die stromlose Durchgangsprüfung noch piept!
4. **Kalte Lötstellen und abgerissene Drähte an Trafos und Drosseln:** Durch das hohe Bauteilgewicht und thermische Wechselbeanspruchung entstehen häufig ringförmige Risse in den Lötstellen großer Transformator- und Drossel-Pins.
5. **Windungsschluss (Shorted Turns) in Spulen und Transformatoren:** Durch Überhitzung oder Überspannung beschädigte Lackisolation führt zu einer kurzgeschlossenen Sekundär- bzw. Einzelwindung. Die magnetische Energie verpufft im Kurzschlusskreis; Induktivität und Güte brechen ein, Schalttransistoren überlasten sofort oder Netztrafos überhitzen stark.
6. **Gebrochener Ferritkern:** Sturz oder mechanischer Druck bricht den Kern einer SMD-Drossel. Der DCR bleibt unauffällig, aber die Induktivität sinkt und die Drossel sättigt frühzeitig — der zugehörige Schaltregler schaltet ab oder zerstört den Schalttransistor.
7. **Isolationsfehler zwischen Primär- und Sekundärwicklung:** Sicherheitskritischer Defekt (gefährliche Netzspannung auf der Sekundärseite möglich).

## 6. Geeignete Messverfahren

| Ziel der Prüfung | Messverfahren | Betriebszustand | Hinweis |
|---|---|---|---|
| Sicherheitsprüfung vor Arbeiten an Primär-/Zwischenkreisen | `measurement_hv_discharge_verify_014` | Allpolig getrennt & entladen | Zwingend vor jeder Widerstandsmessung an SMPS-Übertragern und Netzsicherungen |
| Schnelle Prüfung von Sicherungen, Gleichtaktdrosseln und Wicklungsdurchgang | `measurement_continuity_007` | Spannungsfrei & entladen | Immer angezeigten Ohm-Wert ablesen, nicht nur auf den Piepton verlassen |
| Orientierende Wicklungs- und Sicherungsprüfung in Schaltung | `measurement_resistance_incircuit_005` | Spannungsfrei & entladen | Bei Sicherungen Parallelpfade beachten; stromabwärts vor Sicherungsersatz prüfen |
| Exakte DCR-Bestimmung an Wicklung, Drossel, PTC oder Sicherung | `measurement_resistance_isolated_006` | Spannungsfrei, isoliert | Leitungswiderstand per `REL` abziehen; gegen Datenblatt vergleichen |
| Spannungsprüfung an Netztrafo-Primär-/Sekundärwicklung und Sicherung | `measurement_ac_voltage_input_002` | Eingeschaltet (nur mit geeigneter Sicherheitsausrüstung!) | Zeigt, ob AC-Spannung vor und nach Sicherung/Trafo anliegt |
| Prüfung von Übergangswiderstand an Sicherungshaltern, PTCs und Kontakten unter Last | `measurement_voltage_drop_003` | Eingeschaltet unter Last | Deckt gealterte PTCs und korrodierte Sicherungshalter sicher auf |

### Spezifische Sicherheitsanforderungen

- Sicherungen im Netzkreis dürfen niemals überbrückt (z. B. mit Draht oder Alufolie) und niemals durch höhere Stromwerte, falsche Charakteristik oder niedrigeres Ausschaltvermögen ersetzt werden (`SRC-STD-IEC61010-FLUKE`).
- Thermosicherungen dürfen niemals dauerhaft überbrückt werden (akute Brandgefahr!).
- Messungen unter Netzspannung an Transformatoren und Netzsicherungen erfordern geeignete CAT-II/III-Messgeräte, isolierte Messleitungen und entsprechende Qualifikation.

## 7. Grenzen der Messverfahren

- **Windungsschluss bleibt im Ohm-Meter oft unsichtbar:** Fällt in einer Wicklung mit Hunderten Windungen nur eine kleine Windungsgruppe durch Kurzschluss aus, ändert sich der Gleichstromwiderstand kaum — dennoch ist der Transformator im Wechselspannungs- oder Schaltbetrieb völlig unbrauchbar. Zur Erkennung sind ein LCR-Meter (Induktivität $L$ und Gütefaktor $Q$ / Verlustfaktor $D$), ein Ringing-Tester oder eine strombegrenzte Wechselspannungsprüfung erforderlich.
- **Sättigungsverhalten nicht mit DMM/Standard-LCR prüfbar:** Ein vorgeschädigter oder gerissener Kern kann bei kleinem LCR-Prüfstrom eine scheinbar plausible Induktivität zeigen, unter realem Betriebs-Spitzenstrom jedoch abrupt sättigen.
- **Durchgangsprüfung bei PTC-Sicherungen und korrodierten Haltern:** Viele Durchgangsprüfer piepen bis 30–100 Ohm. Eine PTC-Sicherung mit 15 Ohm Restwiderstand „piept“ also, verhindert aber dennoch den normalen Gerätebetrieb unter Last.
- **Isolationsprüfung zwischen Trafo-Wicklungen:** Ein Standard-DMM prüft die Isolation zwischen Primär- und Sekundärwicklung nur mit wenigen Volt. Ein vollständiger Sicherheitsnachweis der Spannungsfestigkeit erfordert genormte Hochspannungs-/Isolationsprüfgeräte gemäß Gerätenorm.

## 8. Interpretation möglicher Messergebnisse

| Beobachtetes Messergebnis | Fachliche Interpretation | Wirkung auf Hypothesenstatus |
|---|---|---|
| Sicherung misst isoliert `OL` (oder voller Spannungsabfall über Sicherung im Betrieb) | Sicherung ausgelöst/unterbrochen | Sicherungsdefekt bestätigt (`supported`); **Ursache stromabwärts noch `unresolved`!** |
| Sicherung isoliert nahe 0 Ohm, aber voller Spannungsabfall zwischen Sicherungshalter-Kontakten | Korrodierter, loser oder verbrannter Sicherungshalter / kalte Lötstelle | Hypothese „Sicherungsdefekt“ `contradicted`; Hypothese „Kontakt-/Halterfehler“ `supported` |
| PTC-Sicherung zeigt isoliert erhöhten Widerstand über Datenblatt-$R_{1\text{max}}$ oder deutlichen Spannungsabfall unter Last | PTC geschädigt/gealtert oder befindet sich noch im ausgelösten (warmen) Zustand wegen Überstrom | Wenn im kalten, isolierten Zustand hochohmig: PTC-Defekt `supported`; sonst Überstromursache stromabwärts prüfen |
| Primärwicklung eines Netztrafos misst `OL` | Wicklungsunterbrechung oder ausgelöste integrierte Thermosicherung (TCO) | Unterbrechung `supported`; prüfen, ob zugängliche Thermosicherung verbaut ist und warum sie überhitzte |
| Alle Wicklungen zeigen plausiblen DCR, aber SMPS-Schaltstufe überstromt sofort oder Netztrafo zieht hohen Leerlaufstrom und wird heiß | Starker Verdacht auf Windungsschluss oder Kernsättigung (nach Ausschluss von Sekundärkurzschlüssen!) | Hypothese „Windungsschluss/Kernfehler“ `supported`; per LCR-Messung ($L$/$Q$) und isolierter Sekundärseite eingrenzen |
| Gleichtaktdrossel hat eine offene Wicklung (`OL`) | Leitungsunterbrechung durch mechanische Belastung, kalte Lötstelle oder Überstrom | Unterbrechung im EMI-Filter `supported` |

## 9. Typische Fehldiagnosen und Fallstricke

- **Neues Einsetzen einer Sicherung ohne vorherige Kurzschlussprüfung:** Zerstört die neue Sicherung sofort wieder und belastet Gleichrichter, Leiterbahnen und Kontakte mit unnötigen Kurzschlussströmen.
- **Vorschneller Verdacht auf einen defekten Schaltnetzteil-Transformator:** Hochfrequenz-Übertrager in SMPS fallen in der Praxis deutlich seltener aus als Halbleiter, Elektrolytkondensatoren oder Lötstellen — vor einem Trafotausch erst Lötstellen, Primärhalbleiter, Snubber und Sekundärdioden prüfen (`SRC-AN-MICROCHIP-AN27`, `SRC-GH-SMPS-GUIDE`).
- **Verwechslung von Gleichtaktdrossel-Wicklungen:** Messen zwischen den beiden getrennten Wicklungen statt entlang einer Wicklung führt fälschlich zur Diagnose „Drossel offen (`OL`)“.
- **Ersetzen einer trägen Sicherung durch eine flinke (oder umgekehrt):** Eine flinke Sicherung löst beim normalen Ladestrom des Zwischenkreiskondensators unnötig aus; eine träge statt flinker Sicherung verzögert den Schutz unzulässig.
- **Übersehen von Ferritperlen auf Versorgungsschienen:** Unterbrochene SMD-Ferritperlen (oft als `FB` oder `L` beschriftet) verhalten sich wie unsichtbare Sicherungen und legen ganze Teilschaltungen lahm.

## 10. Sinnvolle Folgemessungen

1. **Bei ausgelöster Sicherung:** Vor jedem Ersatz stromabwärts (nach Entladung) Brückengleichrichter, MOV/Varistor, Zwischenkreis, Schalttransistor und Versorgungsschienen prüfen (`measurement_resistance_incircuit_005`, `measurement_diode_test_008`, `measurement_mosfet_static_011`).
2. **Bei ausgelöster Thermosicherung:** Temperaturregelung (Thermostat, NTC, Triac/Relais) und Kühlung/Mechanik (Lüfter, blockierter Motor) untersuchen, damit der Übertemperaturzustand sicher behoben wird.
3. **Bei Verdacht auf Windungsschluss eines Transformators:** Sekundärlasten (z. B. Sekundärdioden) abtrennen, um zwischen echtem Trafoschaden und Sekundärkurzschluss zu unterscheiden; Induktivität und Gütefaktor mit LCR-Meter messen.
4. **Bei schwerem Transformator mit intermittierendem Ausfall:** Lötstellen der Wicklungsstifte optisch (Lupe) und mechanisch prüfen sowie Durchgang bis zur angrenzenden Leiterbahn testen (`measurement_continuity_007`).

## 11. Statische Basisprüfung vs. Beurteilung unter realen Betriebsbedingungen

| Prüfebene | Was wird erfasst? | Was bleibt unerkannt? |
|---|---|---|
| **Statische Basisprüfung (Durchgang, DCR mit DMM)** | Vollständige Unterbrechung von Sicherungen, Thermosicherungen und Wicklungen; direkter Schluss zwischen galvanisch getrennten Wicklungen bei Niederspannung | Windungsschluss weniger Windungen, magnetische Sättigung bei Nennstrom, erhöhte Kernverluste, Hochspannungs-Isolationsdurchschläge, leicht erhöhter Übergangswiderstand an Sicherungshaltern oder PTCs |
| **Beurteilung unter realen Betriebsbedingungen** | Reale Ausgangsspannung unter Last (`measurement_ac_voltage_input_002`), Spannungsabfall über Sicherungen/PTCs (`measurement_voltage_drop_003`), Stromaufnahme/Leerlaufstrom, Schaltstromform (Sättigungsknick am Oszilloskop) und Erwärmung unter Dauerlast | Erfordert geeignete Strombegrenzung (z. B. Stell-/Trenntransformator oder Vorschaltlampe nach Sicherheitsregeln im Prüffeld, Labornetzteil im Kleinspannungsbereich) |

## 12. Quellenbasis und Evidenzeinordnung

- **Primäre Grundlagen und Sicherheitsreferenzen:** Elektrische Messsicherheit und Schutzkonzepte (`SRC-STD-IEC61010-FLUKE`), methodische Stufen-Isolierung bei Schaltnetzteilen (`SRC-AN-MICROCHIP-AN27`) sowie physikalische Grundlagen (`physics_calculation`).
- **Sekundäre und methodische Quellen:** SMPS-Baugruppenübersicht (`SRC-GH-SMPS-GUIDE`), In-Circuit-Messgrenzen (`SRC-GH-EEVBLOG-WIKI`, `SRC-GH-CIRCUITLENS`).
- **Datenblattpflicht:** Nenninduktivität, $I_\text{sat}$, DCR, Wicklungsbelegung, Isolationsspannung, Sicherungscharakteristik, Ausschaltvermögen und Nenntemperatur sind zwingend dem Datenblatt des konkret verbauten Typs zu entnehmen.
