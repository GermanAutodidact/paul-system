---
id: fund_voltage_current_resistance_ohm
title: "Spannung, Strom, Widerstand, Ohmsches Gesetz, Kirchhoffsche Regeln und elektrische Leistung"
category: electrical_fundamentals
status: verified
summary: "Elektrotechnische Grundgrößen, Ohmsches Gesetz, Kirchhoffsche Knoten- und Maschenregeln sowie elektrische Leistung und Verlustleistung mit unmittelbarem Bezug zu realen Schaltungsauswirkungen und systematischer Fehlersuche."
evidence_basis:
  - physics_calculation
  - multiple_independent_sources
  - manufacturer_application_note
safety_level: low_voltage_dc
related_components:
  - comp_resistors_and_potentiometers
  - comp_inductors_transformers_fuses
  - comp_regulators_opamps_ics
related_measurements:
  - measurement_dc_voltage_rail_001
  - measurement_voltage_drop_003
  - measurement_dc_current_series_004
  - measurement_resistance_incircuit_005
  - measurement_resistance_isolated_006
related_architectures: []
source_references:
  - SRC-AN-TI-SBVA094
  - SRC-STD-IEC61010-FLUKE
  - SRC-GH-DEADBOARD
  - SRC-GH-CIRCUITLENS
last_reviewed: "2026-11-19"
---

# Spannung, Strom, Widerstand, Ohmsches Gesetz, Kirchhoffsche Regeln und elektrische Leistung

## 1. Diagnostischer Zweck

Elektrotechnische Grundgesetze sind in der Elektronikdiagnostik keine abstrakte Theorie, sondern das physikalische Modell, aus dem jeder reale Messwert entsteht. Eine Werkstatt-KI darf Messwerte nicht als isolierte Zahlen betrachten, sondern muss sie als Folge von Potenzialdifferenzen, Strompfaden, Bauteilwiderständen und Leistungsbilanzen in einer konkreten Schaltung interpretieren.

---

## 2. Grundgrößen in realen Schaltungen

### 2.1 Elektrische Spannung ($U$, Einheit: Volt, V)
- **Physikalische Bedeutung:** Elektrische Potenzialdifferenz zwischen **zwei** definierten Punkten (Messpunkt und Bezugspunkt). Eine Angabe wie „5 V an Pin 3“ ist ohne Bezugspunkt (z. B. Sekundär-GND) unvollständig.
- **Auswirkung in realen Schaltungen:** Spannung ist die treibende Ursache für Stromfluss. Liegt an einem Schaltungsknoten eine Spannung an, beweist das allein noch keinen Stromfluss (z. B. bei offener Last dahinter). Umgekehrt bedeutet eine gemessene Spannung von 0 V zwischen zwei Punkten entweder, dass beide auf demselben Potenzial liegen (intakter niederohmiger Leiter oder Kurzschluss) oder dass vor beiden Punkten keine Quelle wirkt.
- **Diagnostischer Nutzen:** Durch gezielte Spannungsmessungen entlang eines Versorgungspfads ([`measurement_dc_voltage_rail_001`](../../diagnostics/measurement_procedures/procedures.yaml)) lässt sich schnell eingrenzen, bis zu welchem Punkt Energie ankommt und ab welchem Punkt sie verloren geht.

### 2.2 Elektrischer Strom ($I$, Einheit: Ampere, A)
- **Physikalische Bedeutung:** Ladungstransport pro Zeiteinheit durch einen Leiterquerschnitt oder ein Bauteil. Strom fließt **durch** ein Element und setzt einen geschlossenen Stromkreis voraus.
- **Auswirkung in realen Schaltungen:** Überhöhter Strom erzeugt magnetische und vor allem thermische Belastung ($P = I^2 \cdot R$). Zu geringer oder fehlender Strom trotz anliegender Versorgungsspannung weist auf eine Unterbrechung, einen hochohmigen Kontakt, eine nicht freigegebene Stufe (Enable/Reset) oder eine aktive Schutzabschaltung hin.
- **Diagnostischer Nutzen:** Die Beobachtung der Stromaufnahme – im Kleinspannungsbereich idealerweise über ein strombegrenztes Labornetzteil ([`measurement_dc_current_series_004`](../../diagnostics/measurement_procedures/procedures.yaml)) – liefert eine globale Zustandsdiagnose (Leerlauf, Normalbetrieb, Überlast/Kurzschluss), ohne sofort Bauteile auszulöten.

### 2.3 Elektrischer Widerstand ($R$, Einheit: Ohm, Ω)
- **Physikalische Bedeutung:** Verhältnis aus anliegender Spannung und resultierendem Gleichstrom in einem linearen, ohmschen Element.
- **Auswirkung in realen Schaltungen:** Nicht nur diskrete Widerstände besitzen Widerstand. Auch Leiterbahnen, Durchkontaktierungen (Vias), Sicherungen, Relaiskontakte, Steckverbinder, Lötstellen, Transformatorwicklungen und eingeschaltete MOSFET-Kanäle ($R_{\text{DS(on)}}$) weisen reale ohmsche Anteile auf. Korrosion, Ermüdung oder thermische Überlastung erhöhen Übergangswiderstände erheblich.
- **Wichtige Abgrenzung:** Halbleiter (Dioden, Transistoren, ICs) verhalten sich **nicht-linear**; ihr scheinbarer Widerstand hängt von Spannung, Polarität, Strom und Temperatur ab. Deshalb liefern stromlose Widerstandsmessungen in bestückten Schaltungen ([`measurement_resistance_incircuit_005`](../../diagnostics/measurement_procedures/procedures.yaml)) oft keinen direkten Bauteilwert.

---

## 3. Das Ohmsche Gesetz in der Praxis

$$U = R \cdot I \qquad I = \frac{U}{R} \qquad R = \frac{U}{I}$$

### 3.1 Reale Auswirkungen und Spannungsabfall
Jeder reale Leiter oder Kontakt mit Übergangswiderstand $R_{\text{Ü}}$ erzeugt unter Betriebsstrom $I_{\text{Last}}$ einen Spannungsabfall:

$$U_{\text{drop}} = I_{\text{Last}} \cdot R_{\text{Ü}}$$

**Rechenbeispiel (Berechneter Wert – kein allgemeiner Sollwert):**
Fließt durch einen gealterten Steckkontakt mit $R_{\text{Ü}} = 0{,}8\ \Omega$ ein Laststrom von $I_{\text{Last}} = 2{,}5\ \text{A}$, fällt am Kontakt eine Spannung von

$$U_{\text{drop}} = 2{,}5\ \text{A} \cdot 0{,}8\ \Omega = 2{,}0\ \text{V}$$

ab, und am Kontakt entsteht eine lokale Verlustleistung von $P = I^2 \cdot R = (2{,}5\ \text{A})^2 \cdot 0{,}8\ \Omega = 5{,}0\ \text{W}$.
- **Folge 1:** Hinter dem Kontakt bricht die Versorgungsspannung unter Last um 2,0 V ein (im Leerlauf ohne Strom ist der Fehler an der Spannung oft kaum sichtbar!).
- **Folge 2:** Der Kontakt erhitzt sich stark, oxidiert weiter und verschlimmert den Fehler selbstverstärkend (thermisches Weglaufen des Übergangswiderstands).

### 3.2 Nutzen für die Fehlersuche
- **Spannungsabfallmessung unter Last** ([`measurement_voltage_drop_003`](../../diagnostics/measurement_procedures/procedures.yaml)) macht genau diesen Effekt sichtbar: Ist $I_{\text{Last}} > 0$, zeigt ein erhöhtes $U_{\text{drop}}$ über eine Sicherung, einen Schalter, ein Relais oder einen Massepfad sofort den fehlerhaften Übergangswiderstand.
- **Indirekte Strommessung über bekannte Widerstände:** Ist ein Shunt- oder Serienwiderstand $R_{\text{Shunt}}$ aus dem Schaltplan oder Aufdruck bekannt (Datenblatt-/Schaltungsreferenz), lässt sich der reale Strom ohne Auftrennen des Stromkreises über $I = U_{\text{Shunt}} / R_{\text{Shunt}}$ bestimmen.

---

## 4. Kirchhoffsche Regeln

### 4.1 Kirchhoffsche Knotenregel (KCL – Strombilanz)
An jedem elektrischen Knoten ist die Summe aller zufließenden Ströme gleich der Summe aller abfließenden Ströme:

$$\sum I_{\text{zu}} = \sum I_{\text{ab}}$$

**Bedeutung für die Diagnose:**
- **Parallelschaltung von Lasten:** Wenn eine gemeinsame Versorgungsschiene mehrere Baugruppen speist (z. B. Regler, MCU, Display-Treiber, Entkoppelkondensatoren), entspricht der gemessene Gesamtstrom der Summe aller Teilströme. Ein zu hoher Gesamtstrom sagt allein noch nicht, *welcher* Zweig defekt ist.
- **Verzweigungspfad-Analyse:** Erst durch gezieltes Auftrennen von Zweigen (z. B. Auslöten einer Serien-Ferritperle, einer Brücke oder Sicherung) oder durch Messung kleiner Spannungsabfälle entlang einzelner Zweigleiterbahnen lässt sich feststellen, in welchen Knotenast der Fehlerstrom abfließt.
- **Paralleler Gesamtwiderstand:** Bei parallelen ohmschen Pfaden gilt $\frac{1}{R_{\text{ges}}} = \sum \frac{1}{R_i}$. Der gemessene In-Circuit-Widerstand zwischen zwei Knoten ist daher stets **kleiner oder gleich** dem kleinsten einzelnen Parallelpfad (und kann durch leitende Halbleiter noch weiter sinken).

### 4.2 Kirchhoffsche Maschenregel (KVL – Spannungsbilanz)
In jeder geschlossenen Masche ist die Summe aller Quellenspannungen gleich der Summe aller Spannungsabfälle:

$$\sum U_k = 0$$

**Bedeutung für die Diagnose:**
- **Unterbrechung im Serienpfad:** Liegt in einer geschlossenen Versorgungsmasche (Quelle → Sicherung → Schalter → Last → Rückleiter) eine Unterbrechung vor (z. B. ausgelöste Sicherung oder offener Relaiskontakt), fließt kein Strom ($I = 0$). Damit fällt über alle intakten niederohmigen Elemente praktisch 0 V ab – die **gesamte** Quellenspannung steht über der Unterbrechungsstelle an.
- **Reihenschaltung von Spannungsabfällen:** In einem Linearregler- oder Transistorpfad gilt $U_{\text{in}} = U_{\text{Regler}} + U_{\text{Last}} + U_{\text{Leitung}}$. Stimmt diese Summe bei einer Messung nicht, liegt fast immer ein falscher Bezugspunkt, eine fehlerhafte Masseverbindung oder ein zusätzlicher unerwarteter Spannungsabfall im Rückleiter vor.

---

## 5. Elektrische Leistung und Verlustleistung

### 5.1 Grundformeln (Gleichstrom / rein ohmsche Last)

$$P = U \cdot I = I^2 \cdot R = \frac{U^2}{R}$$

- **Nutzleistung vs. Verlustleistung:** Nicht die gesamte aufgenommene Leistung wird in Nutzfunktion umgesetzt. Der Differenzbetrag $P_V = P_{\text{in}} - P_{\text{out}}$ wird fast vollständig in Wärme umgewandelt.
- **Thermischer Zusammenhang:** Die Bauteiltemperatur ergibt sich aus Umgebungstemperatur, Verlustleistung und thermischem Widerstand $R_{\text{th}}$ (Datenblattwert des konkreten Bauteils und seiner Kühlung):

$$T_J = T_A + P_V \cdot R_{\text{thJA}}$$

### 5.2 Reale Schaltungsauswirkungen und Fehlerbilder
- **Quadratische Stromabhängigkeit ($P = I^2 \cdot R$):** Eine Verdopplung des Stroms vervierfacht die Verlustleistung in einem ohmschen Widerstand, einer Leiterbahn oder einem leitenden MOSFET-Kanal ($R_{\text{DS(on)}}$). Schon eine moderate Überlast oder eine schlecht gekühlte Endstufe kann deshalb rasch zum thermischen Ausfall führen.
- **Leistungsgrenzen (Derating):** Widerstände, Regler und Leistungshalbleiter dürfen ihre Nennleistung gemäß Datenblatt oft nur bis zu einer bestimmten Umgebungstemperatur voll ausschöpfen; darüber hinaus muss die zulässige Leistung reduziert werden (Derating-Kurve im Datenblatt).
- **Wärmesignatur als Diagnosehinweis:** Ein auffällig heißes Bauteil ist ein starker Hinweis auf hohe lokale Verlustleistung ($P_V = U \cdot I$). Es ist jedoch noch kein automatischer Beweis dafür, dass dieses Bauteil die *Primärursache* ist:
  - Ein heißer Linearregler kann selbst intakt sein und lediglich durch einen Kurzschluss oder eine Überlast in der nachgeschalteten Baugruppe überlastet werden.
  - Ein verbrannter Serien- oder Shunt-Widerstand ist häufig die *Folge* eines kurzgeschlossenen Halbleiters oder Kondensators dahinter.

---

## 6. Typische Fehldiagnosen und Vermeidungsregeln

| Beobachtung / Messwert | Häufiger Fehlschluss | Fachlich korrekte Einordnung & nächster Schritt |
|---|---|---|
| Spannung an Last fehlt (0 V), Eingangsspannung vorhanden | „Last oder Display ist defekt“ | Nach KVL prüfen, wo die Spannung abfällt: Sicherung, Schalter, Regler oder Massepfad unterbrochen? |
| Durchgangsprüfer piept über Schalter/Kontakt | „Kontakt ist unter Last sicher intakt“ | Durchgangsprüfung arbeitet mit kleinem Prüfstrom; unter Betriebsstrom Spannungsabfall messen ([`measurement_voltage_drop_003`](../../diagnostics/measurement_procedures/procedures.yaml)). |
| Linearregler wird sehr heiß | „Regler defekt, sofort tauschen“ | Nach $P_V = (U_{\text{in}} - U_{\text{out}}) \cdot I_{\text{out}}$ prüfen, ob $U_{\text{in}}$ zu hoch oder der Laststrom $I_{\text{out}}$ durch einen Folgefehler überhöht ist. |
| Niedriger Widerstand auf bestückter Versorgungsschiene | „Eindeutiger Kurzschluss“ | KCL / Parallelpfade berücksichtigen (niederohmige Hochstromlasten, Parallelzweige, Halbleiter); Schaltungsarchitektur prüfen, ggf. Zweig isolieren. |

---

## 7. Einordnung der Werte und Quellenbezug

- Alle physikalischen Gleichungen dieses Artikels sind **physikalische Gesetzmäßigkeiten (`physics_calculation`)** für lineare, stationäre bzw. lokal gültige Gleichstromverhältnisse.
- Das angeführte Zahlenbeispiel ($R_{\text{Ü}} = 0{,}8\ \Omega$, $I_{\text{Last}} = 2{,}5\ \text{A}$, $U_{\text{drop}} = 2{,}0\ \text{V}$, $P = 5{,}0\ \text{W}$) ist ausdrücklich ein **berechnetes Rechenbeispiel** und kein geräte- oder bauteilübergreifender Grenzwert.
- Reale Grenzwerte für zulässige Spannungen, Ströme, $R_{\text{DS(on)}}$, Kontaktwiderstände und $R_{\text{thJA}}$ sind stets dem jeweiligen Herstellerdatenblatt oder Schaltplan zu entnehmen.
- Quellenreferenzen: `SRC-AN-TI-SBVA094`, `SRC-STD-IEC61010-FLUKE`, `SRC-GH-DEADBOARD`, `SRC-GH-CIRCUITLENS`.
