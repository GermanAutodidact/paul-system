---
id: meas_resistance_continuity_diode
title: "Widerstandsmessung, Durchgangsprüfung, Diodentest und Einfluss paralleler Schaltungspfade"
category: measurement_technology
status: verified
summary: "Messprinzip von Widerstandsmessung, Durchgangsprüfung und Diodentest, Einfluss des DMM-Prüfstroms, Verfälschung durch Fremdspannungen und Parallelpfade sowie klare Abgrenzung zwischen In-Circuit-Vorprüfung und elektrischer Isolation."
evidence_basis:
  - physics_calculation
  - multiple_independent_sources
  - manufacturer_application_note
safety_level: general_safety
related_components:
  - comp_resistors_and_potentiometers
  - comp_diodes_zener_schottky_rectifiers
  - comp_bjt_mosfet_igbt
  - comp_inductors_transformers_fuses
related_measurements:
  - measurement_resistance_incircuit_005
  - measurement_resistance_isolated_006
  - measurement_continuity_007
  - measurement_diode_test_008
  - measurement_mosfet_static_011
  - measurement_hv_discharge_verify_014
related_architectures: []
source_references:
  - SRC-STD-IEC61010-FLUKE
  - SRC-GH-CIRCUITLENS
  - SRC-GH-EEVBLOG-WIKI
  - SRC-GH-BDFIX
  - SRC-AN-INFINEON-MOSFET
last_reviewed: "2026-11-19"
---

# Widerstandsmessung, Durchgangsprüfung, Diodentest und Einfluss paralleler Schaltungspfade

## 1. Zwingende Grundvoraussetzung: Spannungsfreiheit und Entladung

Widerstands-, Durchgangs- und Diodenmessungen sind **aktive Messverfahren**: Das Multimeter speist selbst eine Prüfspannung bzw. einen Prüfstrom in die Schaltung ein. Sie dürfen **grundsätzlich nur an vollständig spannungsfreien und entladenen Schaltungen** durchgeführt werden (`SRC-STD-IEC61010-FLUKE`).

- Alle Energiequellen trennen (Netzstecker, Akku, USB, Stützbatterie/Supercap berücksichtigen).
- Zwischenkreis- und größere Siebkondensatoren sicher entladen und Spannungsfreiheit vorher im `V DC`-Modus verifizieren ([`measurement_hv_discharge_verify_014`](../../diagnostics/measurement_procedures/procedures.yaml)).
- **Auswirkung von Fremdspannung:** Bereits kleine Restspannungen auf der Platine verfälschen den Messwert massiv (teilweise bis zu negativen oder unsinnigen Ohm-Anzeigen); höhere Fremdspannungen können das Messgerät beschädigen oder zerstören.

---

## 2. Widerstandsmessung (Ohm-Bereich)

Kanonische Verfahren: [`measurement_resistance_incircuit_005`](../../diagnostics/measurement_procedures/procedures.yaml) (bestückt) und [`measurement_resistance_isolated_006`](../../diagnostics/measurement_procedures/procedures.yaml) (isoliert).

### 2.1 Was misst das DMM tatsächlich?
Das DMM schickt einen definierten, bereichsabhängigen **Prüfstrom $I_{\text{Test}}$** aus der roten Buchse (`V/Ω`) durch das Messobjekt zurück zu `COM` und misst den entstehenden Spannungsabfall $U_{\text{Test}}$. Angezeigt wird der Quotient $R = U_{\text{Test}} / I_{\text{Test}}$.
- Je kleiner der gewählte Ohmbereich, desto höher ist typischerweise der Prüfstrom; je höher der Ohmbereich, desto kleiner der Prüfstrom (exakte Prüfströme und Leerlauf-Prüfspannungen stehen im Handbuch des jeweiligen DMM).
- **Wichtig:** Wenn die Leerlauf-Prüfspannung des DMM im Ohmbereich oberhalb der Durchlassspannung eines parallelen Halbleiterübergangs (z. B. Silizium- oder Schottky-Diode, IC-Schutzdiode) liegt, beginnt dieser Halbleiter zu leiten und verfälscht die Widerstandsmessung. Einige Präzisions-DMMs bieten deshalb einen speziellen **Low-Power-Ohm-Modus** mit sehr kleiner Prüfspannung (unterhalb typischer Halbleiterschwellen).

### 2.2 Typische Messfehler
- **Leitungswiderstand bei kleinen Werten:** Vor Messungen unterhalb ca. 10 Ω Messspitzen zusammenhalten und Eigenwiderstand per `REL`/Nullabgleich abziehen. Für Milliohm-Messungen (z. B. Shunts, Kurzschluss-Eingrenzung entlang einer Leiterbahn) ist eine **4-Leiter-Kelvin-Messung** (Milliohmmeter) erforderlich.
- **Hautwiderstand bei hohen Werten:** Im Megaohm-Bereich führt das gleichzeitige Berühren beider Messspitzen bzw. Bauteilbeine mit den Fingern zu einem parallelen Körperwiderstand, der den Messwert deutlich zu niedrig erscheinen lässt.

---

## 3. Durchgangsprüfung (Continuity)

Kanonisches Verfahren: [`measurement_continuity_007`](../../diagnostics/measurement_procedures/procedures.yaml).

- **Was das DMM tut:** Es prüft auf niederohmige Verbindung und gibt unterhalb einer **geräteabhängigen Schaltschwelle** ein akustisches Signal aus.
- **Zentrale Fehlerquelle (`SRC-GH-EEVBLOG-WIKI`, `SRC-STD-IEC61010-FLUKE`):** Die Piepschwelle ist **nicht** genormt und liegt je nach DMM-Modell sehr unterschiedlich (häufig irgendwo zwischen etwa 10 Ω und über 100 Ω gemäß Gerätehandbuch).
  - Ein **Piepton allein** beweist weder einen harten Kurzschluss (0 Ω) noch eine unter Last tragfähige Verbindung!
  - Eine intakte Hochstrom-Versorgungsschiene (z. B. CPU-/SoC-Core oder Motorwicklung) kann den Durchgangsprüfer piepen lassen, obwohl kein Kurzschluss vorliegt.
  - Umgekehrt kann ein oxidierter Kontakt mit 15 Ω noch piepen, im Betrieb aber durch $U = I \cdot R$ vollständig versagen.
- **Pflichtregel:** Bei jeder Durchgangsprüfung immer den **numerischen Ohm-Wert auf dem Display** mitablesen und im Zweifel in den regulären Ohm-Bereich (bzw. unter Betriebsstrom zur Spannungsabfallmessung) wechseln.

---

## 4. Diodentest (Diode Test)

Kanonisches Verfahren: [`measurement_diode_test_008`](../../diagnostics/measurement_procedures/procedures.yaml).

### 4.1 Was misst das DMM tatsächlich?
Im Diodentest liefert das DMM einen **Konstantstrom** (typischerweise laut Gerätehandbuch im Bereich von ca. 0,5 mA bis 2 mA) bei einer begrenzten Leerlaufspannung (häufig ca. 2 V bis 4 V, modellabhängig) und zeigt direkt den resultierenden **Spannungsabfall in Volt** an.

### 4.2 Einordnung der Messwerte
- **Typische Erfahrungswerte am isolierten Bauteil (keine universellen Datenblattgrenzen!):**
  - Silizium-PN-Übergang in Vorwärtsrichtung: häufig etwa `0,5 V – 0,7 V`; Sperrrichtung: `OL` (Overload).
  - Schottky-Diode in Vorwärtsrichtung: häufig etwa `0,15 V – 0,4 V`; Sperrrichtung: `OL` (bei heißen oder hochstromigen Schottky-Dioden kann auch ein kleiner Sperr-Leckstrom auftreten).
  - Beidseitig nahe `0,000 V`: Kurzschluss (am isolierten Bauteil eindeutig defekt; In-Circuit zuerst Parallelpfad ausschließen!).
  - Beidseitig `OL`: Offener Übergang – **oder** die Vorwärtsspannung ist höher als die DMM-Leerlaufspannung (z. B. bei blauen/weißen LEDs, Serien-Diodenketten in Hochspannungsgleichrichtern oder Zenerdioden in Sperrrichtung).
- **Rail-Signatur im Diodenmodus (`SRC-GH-BDFIX`):** In der Platinendiagnostik wird häufig die Dioden-Spannungsmessung von Versorgungsschienen oder IC-Signalleitungen gegen Masse genutzt (oft rote Spitze an GND, schwarze an Prüfpunkt, um die internen ESD-Substratdioden in Vorwärtsrichtung anzuregen). Da unterschiedliche Techniker und Datenbanken verschiedene Polaritäten nutzen, muss die **verwendete Polarität stets explizit dokumentiert** werden.
- **Grenzen des Diodentests:** Ein bestandener Diodentest bei ~1 mA prüft **nicht**, ob die Diode oder der MOSFET (`measurement_mosfet_static_011`) bei voller Nenn-Sperrspannung durchbricht, unter Betriebstemperatur erhöhten Leckstrom entwickelt oder bei hohen Schaltfrequenzen versagt (`SRC-AN-INFINEON-MOSFET`).

---

## 5. Einfluss paralleler Schaltungspfade (In-Circuit-Effekte)

In einer bestückten Platine liegt ein Bauteil fast nie allein zwischen den beiden Messspitzen. Stets wirken parallele Strompfade mit:

1. **Parallele Widerstände und Lasten:** Der gemessene Gesamtwiderstand $R_{\text{mess}}$ kann niemals größer sein als der tatsächliche Widerstand des Bauteils (außer bei Unterbrechung), wohl aber **deutlich kleiner**.
   - **Praxisregel:** Misst man In-Circuit einen Widerstand **deutlich höher** als den Nennwert (z. B. `OL` statt 10 Ω), ist das Bauteil bzw. seine Lötstelle sehr wahrscheinlich tatsächlich hochohmig/unterbrochen. Misst man ihn **deutlich niedriger** als den Nennwert, kann das völlig normal sein (Parallelpfad)!
2. **Entkoppel- und Siebkondensatoren:** Der Prüfstrom des DMM lädt parallele Kondensatoren auf. Der angezeigte Widerstand startet niedrig und steigt kontinuierlich an. Erst nach Stabilisierung ist ein sinnvoller Gleichstromwert ablesbar (oder bei großen Kapazitäten gar nicht sinnvoll im Ohm-Modus).
3. **Halbleiterübergänge (Umpolprobe!):** Misst man an zwei Knoten mit vertauschten Messspitzen (rot/schwarz tauschen) **unterschiedliche** Widerstandswerte, beeinflusst mindestens ein Halbleiterübergang das Ergebnis.
4. **Niederohmige Versorgungsschienen ≠ automatischer Kurzschluss (`SRC-GH-CIRCUITLENS`):** Moderne Niederspannungs-Hochstromschienen (z. B. Prozessor-Core-, Grafik-, Motor- oder Heizungszweige) besitzen im gesunden Zustand sehr niedrige Widerstände gegen Masse. Ein niedriger Ohm-Wert ohne Schaltplan-, Datenblatt- oder Referenzvergleich ist lediglich eine *Beobachtung*, noch kein bestätigter Kurzschluss!

---

## 6. Wann In-Circuit messen – und wann elektrisch isolieren?

| Situation | In-Circuit sinnvoll? | Elektrische Isolation nötig? | Begründung |
|---|---|---|---|
| Sicherung, Null-Ohm-Brücke, Leiterbahn, Schalter prüfen | **Ja** (erste Vorprüfung) | Nur bei Verdacht auf parallelen Bypass-Pfad | Unterbrechung (`OL`) ist In-Circuit sofort sichtbar; bei 0 Ω prüfen, ob nicht ein paralleler Zweig überbrückt. |
| Einzelnen Widerstand auf Hochohmigkeit/Bruch prüfen | **Ja** (Vorprüfung) | **Ja**, wenn Messwert *kleiner* als Nennwert ist oder exakte Toleranz geprüft werden muss | Parallelpfade können Werte nur senken, nicht erhöhen (außer bei Fremdspannung). |
| Verdächtige Diode / MOSFET nach auffälligem In-Circuit-Wert | Nur als Vorprüfung | **Ja** (mindestens ein Bein bzw. komplettes Bauteil auslöten) | Parallele Spulen, Gate-Pulldowns, parallele MOSFET-Bänke und Snubber täuschen Kurzschlüsse oder niedrige Werte vor. |
| Exakter Wert eines präzisen Mess-/Feedback-Widerstands | **Nein** | **Ja** (einseitig auslöten) | Exakte Bewertung gegen Bauteiltoleranz nur ohne Parallelpfad möglich (`measurement_resistance_isolated_006`). |
| Versorgungsschiene gegen Masse auf groben Kurzschluss prüfen | **Ja** (mit Vorsicht & Vergleich) | Erst bei gezielter **Zweig-Isolation** (Brücke/Ferrit/Regler trennen) | In-Circuit identifiziert betroffene Schiene; schrittweise Zweig-Isolation lokalisiert das defekte Teil. |

---

## 7. Einordnung der Werte und Quellenbezug

- Die genannten Dioden-Flussspannungsbereiche (~0,5–0,7 V Silizium; ~0,15–0,4 V Schottky) und typischen Durchgangsprüfer-Schwellen (~10–100 Ω) sind ausdrücklich **typische Erfahrungswerte (`experience_value`)**, keine universellen Sollwerte. Maßgeblich sind stets das Bauteil-Datenblatt und das Handbuch des eingesetzten Multimeters.
- Quellenreferenzen: `SRC-STD-IEC61010-FLUKE`, `SRC-GH-CIRCUITLENS`, `SRC-GH-EEVBLOG-WIKI`, `SRC-GH-BDFIX`, `SRC-AN-INFINEON-MOSFET`.
