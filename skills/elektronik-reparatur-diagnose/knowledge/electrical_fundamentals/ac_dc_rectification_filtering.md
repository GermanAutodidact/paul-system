---
id: fund_ac_dc_rectification_filtering
title: "Wechsel- und Gleichspannung, Gleichrichtung, Glättung, Siebung, Impedanz und AC-/DC-Pfade"
category: electrical_fundamentals
status: verified
summary: "Verhalten von Wechsel- und Gleichgrößen, Gleichrichterschaltungen, Glättung und Siebung, frequenzabhängige Impedanz von Kapazitäten und Induktivitäten sowie Trennung von AC- und DC-Pfaden in der Elektronikdiagnostik."
evidence_basis:
  - physics_calculation
  - manufacturer_application_note
  - multiple_independent_sources
safety_level: mains_or_high_energy
related_components:
  - comp_diodes_zener_schottky_rectifiers
  - comp_capacitors
  - comp_inductors_transformers_fuses
  - comp_smps_and_power_stages
related_measurements:
  - measurement_dc_voltage_rail_001
  - measurement_ac_voltage_input_002
  - measurement_diode_test_008
  - measurement_capacitance_009
  - measurement_esr_010
  - measurement_ripple_oscilloscope_012
  - measurement_hv_discharge_verify_014
related_architectures: []
source_references:
  - SRC-AN-ADI-SMPS-LAB
  - SRC-AN-ADI-AN1144
  - SRC-AN-MICROCHIP-AN27
  - SRC-GH-SMPS-GUIDE
  - SRC-STD-IEC61010-FLUKE
last_reviewed: "2026-11-19"
---

# Wechsel- und Gleichspannung, Gleichrichtung, Glättung, Siebung, Impedanz und AC-/DC-Pfade

## 1. Gleichspannung (DC) und Wechselspannung (AC)

### 1.1 Gleichgrößen und Mischspannungen
- **Reine Gleichspannung (DC):** Polarität und Betrag bleiben zeitlich konstant (z. B. idealisierte Batterie oder stabilisierte Versorgungsschiene).
- **Wechselspannung (AC):** Periodisch wechselnde Polarität mit zeitlichem Mittelwert 0 (z. B. sinusförmige Netzspannung oder Transformator-Sekundärspannung).
- **Mischspannung (DC + AC-Anteil):** In realen Schaltungen existiert fast nie eine „perfekte“ Gleichspannung. Versorgungsschienen tragen einen überlagerten Wechselanteil (**Restwelligkeit / Ripple** und hochfrequente Schaltspitzen); analoge Verstärkerstufen überlagern ein Wechselspannungssignal einem Gleichspannungs-Arbeitspunkt (Bias).

### 1.2 Kennwerte von Wechselgrößen
- **Effektivwert ($U_{\text{rms}}$):** Derjenige Gleichspannungswert, der an einem ohmschen Widerstand dieselbe mittlere Heizleistung umsetzt. Für eine **reine Sinusspannung** gilt:

$$U_{\text{Spitze}} = \hat{U} = U_{\text{rms}} \cdot \sqrt{2} \approx U_{\text{rms}} \cdot 1{,}414$$

- **Spitze-Spitze-Wert ($U_{\text{pp}}$):** Differenz zwischen positivem und negativem Maximum ($U_{\text{pp}} = 2 \cdot \hat{U}$ bei symmetrischer Sinusspannung). Ausgangs-Ripple von Netzteilen wird im Datenblatt meist in $\text{mV}_{\text{pp}}$ bei definierter Messbandbreite (z. B. 20 MHz) angegeben (`SRC-AN-ADI-AN1144`).
- **Diagnostische Konsequenz:** Einfache, mittelwertbildende Multimeter sind nur für reine Sinusspannungen bei Netzfrequenz kalibriert. Bei phasenangeschnittenen Spannungen, Rechteck- oder Schaltnetzteilsignalen zeigen sie stark falsche Werte; hier sind **True-RMS-Multimeter** (innerhalb ihrer Bandbreite) oder ein Oszilloskop erforderlich.

---

## 2. Gleichrichtung, Glättung und Siebung

### 2.1 Einweg- und Vollweg-/Brückengleichrichtung
- **Einweggleichrichtung (1 Diode):** Nutzt nur eine Halbwelle. Die Grundfrequenz der pulsierenden Gleichspannung entspricht der Eingangsfrequenz $f_{\text{AC}}$; sie erzeugt höhere Restwelligkeit und belastet Transformatoren unsymmetrisch mit Gleichstromanteil.
- **Brückengleichrichtung (4 Dioden, B2U):** Nutzt beide Halbwellen. Die Grundfrequenz der Welligkeit verdoppelt sich auf $2 \cdot f_{\text{AC}}$. Pro Halbwelle liegen stets **zwei** Dioden in Reihe im Strompfad, sodass die Flussspannung beider Dioden ($2 \cdot U_F$) von der Spitzenspannung abgezogen wird.

**Rechenbeispiel (Berechneter Wert – idealisierte Leerlaufabschätzung, kein universeller Sollwert):**
Bei einer sinusförmigen Effektivspannung von $U_{\text{rms}} = 12\ \text{V}$ (z. B. einer sekundären Transformatorwicklung unter Nennbedingungen) beträgt die theoretische Spitzenspannung $\hat{U} \approx 12\ \text{V} \cdot 1{,}414 \approx 17{,}0\ \text{V}$. Abzüglich zweier leitender Silizium-Gleichrichterdioden (angenommener Rechenwert $2 \cdot 0{,}7\ \text{V} = 1{,}4\ \text{V}$) ergibt sich am Ladekondensator im Leerlauf rechnerisch etwa $15{,}6\ \text{V}$ Gleichspannung.
- **Sicherheitsrelevant für Netz-Primärkreise:** Bei Netzspannung (z. B. 230 V AC effektiv im europäischen Netz) lädt sich der Zwischenkreiskondensator nach der Gleichrichtung auf rund $230\ \text{V} \cdot \sqrt{2} \approx 325\ \text{V}$ DC auf (bei aktiver PFC-Stufe häufig noch höher, schaltungsabhängig im Bereich um ca. 380–400 V DC laut jeweiligem Design). Solche Zwischenkreiskondensatoren stellen auch nach Netztrennung akute Lebensgefahr dar ([`measurement_hv_discharge_verify_014`](../../diagnostics/measurement_procedures/procedures.yaml)).

### 2.2 Glättung (Ladekondensator) und Siebung (RC-/LC-Filter)
- **Glättung:** Ein parallel zum Gleichrichterausgang geschalteter Ladekondensator speichert Energie während der Spannungsspitzen und speist die Last während der Spannungstäler.
  - Näherungsbeziehung für die kapazitive Restwelligkeit bei konstantem Laststrom $I_{\text{Last}}$:

$$\Delta U_{\text{Ripple,C}} \approx \frac{I_{\text{Last}}}{f_{\text{Ripple}} \cdot C}$$

- **Einfluss des ESR:** Reale Elektrolytkondensatoren besitzen einen äquivalenten Serienwiderstand ($\text{ESR}$). Der impulsförmige Lade-/Entladestrom $\Delta I$ erzeugt zusätzlich einen ohmschen Ripple-Anteil $\Delta U_{\text{ESR}} = \Delta I \cdot \text{ESR}$ und innere Eigenerwärmung ($P_{\text{ESR}} = I_{\text{Ripple,rms}}^2 \cdot \text{ESR}$).
- **Siebung:** Nachgeschaltete RC-, LC- oder Pi-Filter (z. B. Induktivität + Ausgangskondensatoren) dämpfen die verbleibende Restwelligkeit und hochfrequente Schaltstörungen weiter ab.
- **Typisches Fehlerbild in der Praxis:**
  - Ein ausgetrockneter Glättungs- oder Ausgangselko (sinkende Kapazität, stark steigender ESR) erhöht den Ripple massiv. Das DMM im DC-Modus zeigt dabei manchmal noch eine scheinbar plausible Mittelspannung, während Controller, ADCs oder Regelkreise bereits abstürzen oder brummen.
  - Eine ausgefallene Diode in einem Brückengleichrichter verwandelt eine Vollweggleichrichtung in eine Einweggleichrichtung (Welligkeitsfrequenz halbiert sich, Ripple steigt sprunghaft) oder führt bei Diodenkurzschluss zum sofortigen Auslösen der Eingangssicherung.

---

## 3. Impedanz und frequenzabhängiges Verhalten

In Wechselstrom- und getakteten Schaltungen reicht der reine Gleichstromwiderstand $R$ nicht aus. Die komplexe Impedanz $Z$ beschreibt den frequenzabhängigen Wechselstromwiderstand aus ohmschem Anteil $R$ und Blindwiderstand (Reaktanz) $X$.

### 3.1 Ideale Reaktanzen
- **Kapazitiver Blindwiderstand ($X_C$):**

$$X_C = \frac{1}{2 \cdot \pi \cdot f \cdot C}$$

  - Für Gleichstrom ($f = 0$) wirkt ein idealer Kondensator wie eine **Unterbrechung** ($X_C \to \infty$).
  - Mit steigender Frequenz sinkt $X_C$: Ein Kondensator leitet Wechselstromanteile zunehmend niederohmig ab (Entkopplung nach Masse) oder koppelt sie durch (Signalkopplung).

- **Induktiver Blindwiderstand ($X_L$):**

$$X_L = 2 \cdot \pi \cdot f \cdot L$$

  - Für Gleichstrom ($f = 0$) wirkt eine ideale Spule wie ein **Kurzschluss** (in der Praxis bleibt ihr Wicklungswiderstand $R_{\text{DC}}$).
  - Mit steigender Frequenz steigt $X_L$: Induktivitäten blocken schnelle Stromänderungen (Filterdrosseln, EMI-Gleichtaktdrosseln, Speicherdrosseln in Schaltreglern).

### 3.2 Reale parasitäre Effekte
- **Realer Kondensator:** Besteht aus Kapazität $C$, Serienwiderstand $\text{ESR}$, Serieninduktivität $\text{ESL}$ und parallelem Isolations-/Leckwiderstand $R_{\text{Leak}}$. Oberhalb seiner Eigenresonanzfrequenz $f_{\text{res}} = \frac{1}{2\pi\sqrt{L \cdot C}}$ wirkt ein Kondensator überwiegend induktiv! Deshalb werden auf Platinen häufig große Elektrolytkondensatoren (Energiespeicher für tiefere Frequenzen) mit kleinen Keramikkondensatoren (MLCCs, sehr niedrige ESL/ESR für hohe Frequenzen) parallel kombiniert.
- **Reale Induktivität:** Besitzt neben $L$ einen ohmschen Drahtwiderstand $R_{\text{DC}}$, parasitäre Wicklungskapazität und magnetische Kernsättigung. Sättigt ein Kern (z. B. durch Überstrom oder Windungsschluss), bricht die Induktivität schlagartig zusammen – der Strom steigt extrem steil an und kann Schalttransistoren zerstören.

---

## 4. Gleich- und Wechselstrompfade in derselben Schaltung

Ein zentraler Schlüssel zum Schaltungsverständnis ist die gedankliche Trennung von **DC-Pfad** und **AC-Pfad**:

| Element | Verhalten im DC-Pfad ($f = 0$) | Verhalten im AC-/HF-Pfad ($f > 0$) | Diagnostische Konsequenz |
|---|---|---|---|
| Serien-Koppelkondensator | Trennt Gleichspannungspotenziale (DC-Block) | Leitet Wechselsignal weiter | DC-Messung vor und hinter dem Kondensator liefert gezielt unterschiedliche Arbeitspunkte; ein Leckstrom/Kurzschluss verschiebt den DC-Arbeitspunkt der Folgestufe. |
| Entkoppel-/Abblockkondensator (gegen GND) | Hochohmig (nur winziger Leckstrom) | Niederohmiger Kurzschluss für Ripple und Störungen nach GND | Kurzgeschlossener MLCC zieht die gesamte DC-Schiene auf 0 V; offener/gebrochener MLCC lässt DC-Spannung normal, verursacht aber HF-Instabilität oder EMV-/ADC-Störungen. |
| Filterdrossel / Ferritperle in Serie | Niederohmiger DC-Pfad ($R_{\text{DC}}$) | Hohe Impedanz für hochfrequente Störungen | Unterbrochene Ferritperle unterbricht DC komplett; gute Trennstelle zur Zweig-Isolation bei Kurzschlusssuche. |
| Transformator | Galvanische DC-Trennung zwischen Primär- und Sekundärseite | Magnetische AC-/Impuls-Energieübertragung | Kein DC-Durchgang zwischen Primär und Sekundär (außer Fehler!); jede Wicklung einzeln auf Durchgang und gegen andere Wicklungen auf Isolation prüfen. |

### Rückstrompfade (Return Paths)
- Gleichstrom nimmt den Pfad des geringsten **ohmschen Widerstands**.
- Hochfrequenter Wechsel- bzw. Schaltstrom (z. B. in Schaltreglern oder schnellen Digitalsignalen) nimmt den Pfad der geringsten **Induktivität** (kleinste eingeschlossene Schleifenfläche, direkt unterhalb der Signalleitung in der Massefläche).
- **Messbezug (`SRC-AN-ADI-SMPS-LAB`, `SRC-AN-ADI-AN1144`):** Eine lange Krokodil-Masseleitung am Oszilloskop-Tastkopf vergrößert diese Schleife massiv und erzeugt künstliche Störspitzen, die gar nicht auf der Versorgungsschiene existieren. Deshalb wird Ripple direkt am Ausgangskondensator mit kurzer Massefeder gemessen ([`measurement_ripple_oscilloscope_012`](../../diagnostics/measurement_procedures/procedures.yaml)).

---

## 5. Nutzen für die systematische Fehlersuche

1. **Verbindung von DC- und AC-Prüfung:** Eine korrekte DC-Messung an einer Versorgungsschiene ([`measurement_dc_voltage_rail_001`](../../diagnostics/measurement_procedures/procedures.yaml)) beweist *nicht*, dass Siebung und Glättung intakt sind. Bei instabilen Geräten, Brummen, ADC-Zittern oder periodischen Resets stets zusätzlich die Wechselspannungskomponente (Ripple per Oszilloskop [`measurement_ripple_oscilloscope_012`](../../diagnostics/measurement_procedures/procedures.yaml) bzw. Kondensator-ESR [`measurement_esr_010`](../../diagnostics/measurement_procedures/procedures.yaml) und Kapazität [`measurement_capacitance_009`](../../diagnostics/measurement_procedures/procedures.yaml)) prüfen.
2. **Stufenweise Prüfung vom Eingang zur Last:**
   - AC-Eingang / Sekundärwicklung prüfen ([`measurement_ac_voltage_input_002`](../../diagnostics/measurement_procedures/procedures.yaml))
   - Gleichrichterdioden im spannungsfreien Zustand prüfen ([`measurement_diode_test_008`](../../diagnostics/measurement_procedures/procedures.yaml))
   - Glättungskondensator und Ausgangsfilterung auf Kurzschluss, Kapazität und ESR prüfen (im Primärkreis zwingend erst nach [`measurement_hv_discharge_verify_014`](../../diagnostics/measurement_procedures/procedures.yaml)).

---

## 6. Einordnung der Werte und Quellenbezug

- Die Formeln für Effektivwert, $X_C$, $X_L$ und kapazitive Restwelligkeit sind **physikalische Gesetzmäßigkeiten (`physics_calculation`)** unter idealisierten Randbedingungen.
- Alle Zahlenbeispiele (z. B. 12 V AC → ~15,6 V DC Leerlauf; 230 V AC → ~325 V DC) sind **berechnete Rechenbeispiele** zur Veranschaulichung und ersetzen keine gerätespezifische Schaltplan- oder Datenblattangabe.
- Quellenreferenzen: `SRC-AN-ADI-SMPS-LAB`, `SRC-AN-ADI-AN1144`, `SRC-AN-MICROCHIP-AN27`, `SRC-GH-SMPS-GUIDE`, `SRC-STD-IEC61010-FLUKE`.
