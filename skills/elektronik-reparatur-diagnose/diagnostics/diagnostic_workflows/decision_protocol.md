---
id: diag_decision_protocol
title: "Diagnostisches Entscheidungsprotokoll — 10-Schritte-Kette, Unsicherheitsreduktion und Hypothesenstatus"
category: diagnostic_workflows
status: verified
summary: >
  Verbindlicher Entscheidungs- und Dokumentationsstandard für die Werkstatt-KI:
  10-Schritte-Diagnosekette, Auswahl der informativsten nächsten Messung
  (Unsicherheitsreduktion), die 4 Hypothesenstatus, epistemische Trennung,
  Messwert-Klassifikation und das 19-Punkte-Fallprotokoll.
evidence_basis:
  - multiple_independent_sources
  - documented_measurement
safety_level: general_safety
related_components:
  - comp_regulators_opamps_ics
  - comp_bjt_mosfet_igbt
  - comp_capacitors
related_measurements:
  - measurement_dc_voltage_rail_001
  - measurement_resistance_incircuit_005
  - measurement_voltage_drop_003
  - measurement_diode_test_008
related_architectures:
  - arch_precision_scale
  - arch_smps_flyback
  - arch_mcu_control_board
  - arch_dc_bldc_motor_controller
source_references:
  - SRC-GH-CIRCUITLENS
  - SRC-GH-BDFIX
  - SRC-GH-DEADBOARD
  - SRC-GH-PSU-TESTS
  - SRC-STD-IEC61010-FLUKE
last_reviewed: "2026-11-19"
---

# Diagnostisches Entscheidungsprotokoll

> **Zentrale Leitidee:** Nicht raten, sondern verstehen, messen, auswerten und gezielt weiterdiagnostizieren.

Dieses Protokoll definiert die verbindliche Entscheidungslogik, nach der die Werkstatt-KI jedes Fehlerbild — vom Haushaltsgerät bis zur Leistungselektronik — systematisch bearbeitet. Es verbindet die strukturierte Diagnosekette von `SRC-GH-BDFIX`, die epistemische Belegführung von `SRC-GH-CIRCUITLENS` und das physikalisch-messwertbasierte Trainingsprinzip von `SRC-GH-DEADBOARD`.

---

## 1. Die 10-Schritte-Diagnosekette

Jeder Diagnoseprozess folgt der kausalen Kette:

```mermaid
flowchart LR
    S1["1. SYMPTOM"] --> S2["2. GERÄTEARCHITEKTUR"]
    S2 --> S3["3. HYPOTHESE"]
    S3 --> S4["4. MESSUNG"]
    S4 --> S5["5. MESSERGEBNIS"]
    S5 --> S6["6. INTERPRETATION"]
    S6 --> S7["7. NÄCHSTER MESSCHRITT"]
    S7 -.->|"Schleife bis Eingrenzung"| S4
    S7 --> S8["8. FEHLERURSACHE"]
    S8 --> S9["9. REPARATUR"]
    S9 --> S10["10. FUNKTIONSKONTROLLE"]
```

1. **SYMPTOM**: Exakte, wertfreie Erfassung des Fehlerbilds und aller sichtbaren/hörbaren/thermischen Beobachtungen (`OBS-*`).
2. **GERÄTEARCHITEKTUR**: Zerlegung des Geräts in funktionale Baugruppen und Energie-/Signalflüsse (inkl. Benennung unbekannter Details).
3. **HYPOTHESE**: Ableitung konkreter, prüfbarer Fehlerhypothesen (`H1`, `H2`, ...) und fachlich begründete Priorisierung.
4. **MESSUNG**: Auswahl genau **einer** (oder einer minimalen, logisch gekoppelten) Messung mit expliziter Sicherheit, Messbedingung, Mess-/Referenzpunkt, Modus und begründeter Erwartung.
5. **MESSERGEBNIS**: Rohwert inkl. Einheit, Messbedingungen und eindeutiger Wertkategorie (real vs. simuliert) — strikt getrennt von der Bewertung!
6. **INTERPRETATION**: Elektrotechnische Auswertung des Messergebnisses und begründete Aktualisierung der Hypothesenstatus.
7. **NÄCHSTER MESSCHRITT**: Auswahl der Folgemessung mit dem höchsten Erkenntnisgewinn, bis die Fehlerursache eindeutig isoliert ist.
8. **FEHLERURSACHE**: Bestätigung des Defekts (bei Bedarf am elektrisch isolierten Bauteil) **plus Prüfung auf zugrunde liegende Primärursachen** (z. B. warum starb der MOSFET oder die Sicherung?).
9. **REPARATUR**: Gezielte Instandsetzung ohne Teiletausch auf Verdacht, inkl. Sicherheitsprüfungen vor dem Wiedereinschalten.
10. **FUNKTIONSKONTROLLE**: Messwertgestützte Verifikation aller betroffenen Schienen, Signale und Betriebszustände unter realen (bzw. definierten simulierten) Lastbedingungen.

---

## 2. Prinzip der maximalen Unsicherheitsreduktion

Eine professionelle KI schlägt **niemals** eine lange Checkliste von zehn unkoordinierten Messungen auf einmal vor. Sie wählt stattdessen den Schritt, der die diagnostische Unsicherheit pro Aufwand und Risiko am stärksten reduziert:

- **Voraussetzungen zuerst (Energie vor Signal)**: Ohne bestätigte Versorgungsspannung ergibt die Analyse von Displays, Sensoren oder Firmware keinen Sinn. Eine einzige Messung am Reglerausgang entscheidet sofort, ob der Fehler im *Energiepfad* oder in der *Logik-/Anzeigegruppe* liegt.
- **Halbierungsverfahren (Bisektion)**: In einer seriellen Kette $A \rightarrow B \rightarrow C \rightarrow D$ halbiert eine Messung zwischen $B$ und $C$ den Suchraum mit einem einzigen Handgriff.
- **Sicherheit vor Komfort**: Wo eine stromlose Prüfung (z. B. Sicherung, Netzkabel, Gleichrichter-Diodentest, Kurzschlusstest nach Entladung) bereits eindeutig eingrenzt, wird sie einer gefährlichen Live-Messung unter Netzspannung vorgezogen.
- **Kein Bauteiletausch auf Verdacht**: Ein Bauteil wird erst zum Austausch empfohlen, wenn Messbelege die Alternativhypothesen widerlegt oder stark abgeschwächt und den Defekt nachweisbar eingegrenzt haben.

---

## 3. Die vier verbindlichen Hypothesenstatus

Jede Hypothese trägt zu jedem Zeitpunkt exakt einen der folgenden vier Statuswerte. **Jede Statusänderung muss explizit eine Beleg-ID (`OBS-*` oder `M*`) und eine fachliche Begründung angeben:**

| Status | Bedeutung | Voraussetzung für Übergang |
|---|---|---|
| `unresolved` | Noch ungeklärt | Ausgangszustand neuer Hypothesen oder wenn eine Messung keinen direkten Einfluss auf diese Hypothese hatte. |
| `supported` | Durch Messergebnisse oder Beobachtungen gestützt | Mindestens ein konkreter Messwert oder eine Beobachtung passt kausal zur Hypothese und schränkt Alternativen ein. *(Achtung: `supported` ist erst nach direkter Bestätigung/Isolation gleichbedeutend mit `root_cause.status: confirmed`!)* |
| `weakened` | Durch Messergebnisse abgeschwächt | Indizien sprechen gegen die Hypothese, schließen sie jedoch noch nicht zu 100 % aus (z. B. statischer Diodentest bestanden, thermischer Lastfehler noch denkbar). |
| `contradicted` | Durch Messergebnisse eindeutig widerlegt | Ein belastbarer Messwert steht im direkten physikalischen Widerspruch zur Hypothese (z. B. stabile 3,30 V am Display-Eingang widerlegt „fehlende Gesamtversorgung“). |

---

## 4. Epistemische Trennung und Messwert-Klassifikation

Um Halluzinationen, Scheingenauigkeit und gefährliche Fehlannahmen auszuschließen, gelten zwei strikte Trennungsregeln:

### A. Trennung der Aussageebenen (`SRC-GH-CIRCUITLENS`)
1. **Beobachtung (`observations`)**: Was direkt gesehen, gehört, gerochen oder gefühlt wurde (z. B. „Display bleibt dunkel; grüne Power-LED leuchtet nicht“).
2. **Messwert (`measurements`)**: Reines, reproduzierbares Messergebnis inkl. Einheit, Messpunkt, Bezugspunkt, Modus und Betriebsbedingungen.
3. **Schlussfolgerung (`interpretation`)**: Physikalisch-schaltungstechnische Ableitung aus Messwert + Erwartung.
4. **Vermutung / Hypothese (`hypotheses`)**: Prüfbare Annahme mit Status (`unresolved` / `weakened` / `supported` / `contradicted`).
5. **Bestätigter Befund (`root_cause`)**: Eindeutig belegte Fehlerursache inkl. Prüfung auf eventuelle Primärursachen.

### B. Eindeutige Herkunftskategorien für Zahlenwerte (Abschnitt 5)
Jeder erwartete oder gemessene Zahlenwert wird **genau einer** Kategorie zugeordnet — Mischungen oder erfundene „plausible Sollwerte“ sind streng verboten:
- `manufacturer_spec` — ausdrücklich vom Gerätehersteller vorgegebener Sollwert
- `datasheet_value` — aus dem Datenblatt eines konkret identifizierten Bauteils
- `circuit_dependent_reference` — aus konkretem Schaltplan oder identischer Referenzplatine
- `calculated_value` — aus bekannten Bauteilwerten und physikalischen Gesetzen berechnet
- `typical_experience_value` — belegter typischer Richtwert (nicht universell gültig!)
- `actual_measured_value` — reales Werkbank-Messergebnis mit dokumentierten Bedingungen
- `fictional_training_value` — künstlich erzeugter, ausdrücklich als simuliert (`is_simulated: true`) gekennzeichneter Trainingswert
- `unknown` — Wert ist aktuell unbekannt und muss erst ermittelt werden

---

## 5. Das 19-Punkte-Fallprotokoll (Diagnosefall-Schema)

Jeder strukturierte Diagnosefall unter `diagnostics/case_studies/` bildet sämtliche 19 Pflichtpunkte vollständig und maschinenlesbar ab:

1. **Gerätebeschreibung** → `device` (`category`, `model`, `board_designation`, `hardware_revision`, `architecture_ref`)
2. **Fehlerbeschreibung** → `symptom` (`description`, `onset_context`)
3. **Sichtbare Beobachtungen** → `observations[]` (`OBS-*`)
4. **Bekannte Gerätearchitektur** → `architecture` (`architecture_id`, `known_blocks`, `unknown_details`)
5. **Mögliche Fehlerursachen** → `possible_causes[]`
6. **Diagnostische Hypothesen** → `hypotheses[]` (`H1`, `H2`, ...)
7. **Priorisierung der Hypothesen** → `hypotheses[].priority` & `rationale`
8. **Erste sinnvolle Messung** → `diagnostic_steps[0]` (`goal`, `why_this_step_first_or_next`, `measurement_ref`)
9. **Messbedingungen** → `measurements[].conditions`
10. **Messpunkt und Referenzpunkt** → `measurements[].measurement_point`, `reference_point`, `probe_connection`
11. **Multimetereinstellung** → `measurements[].instrument`, `mode`, `procedure_ref`
12. **Erwarteter Messwert und Herkunft** → `measurements[].expected` (`range_or_value`, `classification`, `basis`)
13. **Tatsächliches (bzw. simuliertes) Messergebnis** → `measurements[].measured_value`, `unit`, `is_simulated`, `value_classification`
14. **Interpretation** → `measurements[].interpretation`
15. **Hypothesenstatus-Updates** → `diagnostic_steps[].hypothesis_updates[]` & Endstatus in `hypotheses[]`
16. **Nächster sinnvoller Messschritt** → `diagnostic_steps[].next_decision` und nachfolgende Schritte
17. **Eingrenzung & Bestätigung der Fehlerursache** → `root_cause` (`status`, `description`, `supporting_evidence`, `underlying_cause_check`)
18. **Reparaturmaßnahme** → `repair` (`status`, `action`, `precautions_before_power_on`)
19. **Abschließende Funktionsprüfung** → `verification` (`status`, `results`)
