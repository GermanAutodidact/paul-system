---
id: measurement_procedures_index
title: "Übersicht der standardisierten Messverfahren"
category: measurement_technology
status: verified
summary: "Einstieg und Zuordnungstabelle für alle 14 strukturierten Messverfahren in procedures.yaml."
evidence_basis:
  - manufacturer_application_note
  - multiple_independent_sources
safety_level: mixed_signal
related_components:
  - comp_resistors_and_potentiometers
  - comp_capacitors
  - comp_diodes_zener_schottky_rectifiers
  - comp_bjt_mosfet_igbt
  - comp_regulators_opamps_ics
  - comp_load_cells_and_wheatstone_bridges
related_measurements:
  - measurement_dc_voltage_rail_001
  - measurement_ac_voltage_input_002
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
  - measurement_load_cell_bridge_013
  - measurement_hv_discharge_verify_014
source_references:
  - SRC-STD-IEC61010-FLUKE
  - SRC-AN-ADI-SMPS-LAB
  - SRC-AN-TI-SBVA094
  - SRC-AN-INFINEON-MOSFET
last_reviewed: "2026-11-19"
---

# Standardisierte Messverfahren (`procedures.yaml`)

Alle maschinenlesbaren Messverfahren sind zentral in [procedures.yaml](procedures.yaml) abgelegt und schema-validiert.

> [!IMPORTANT]
> Kein Messverfahren enthält universelle Sollwerte für unbekannte Geräte. Erwartungswerte müssen stets aus Schaltplan, Bauteildatenblatt, Herstellerdokumentation oder nachvollziehbarer Berechnung abgeleitet und sauber klassifiziert werden.

## Katalog

| ID | Messverfahren | Betriebs-/Spannungszustand | Primärer Diagnosezweck |
|---|---|---|---|
| `measurement_dc_voltage_rail_001` | Gleichspannung an Versorgungsschiene | `energized` | Prüfen, ob eine Baugruppe korrekt versorgt wird |
| `measurement_ac_voltage_input_002` | Wechselspannung an Eingang/Trafo | `energized` | Netz-, Schalter-, Sicherungs- und Trafo-Eingangsprüfung |
| `measurement_voltage_drop_003` | Spannungsabfall unter Last | `energized` | Hochohmige Kontakte, Relais, Schalter, Massepfade aufdecken |
| `measurement_dc_current_series_004` | Strommessung (Serie / Labornetzteil) | `energized_current_limited` | Leerlauf, Überstrom, Kurzschluss- oder Anlaufverhalten |
| `measurement_resistance_incircuit_005` | Widerstandsmessung In-Circuit | `de_energized_and_discharged` | Orientierende Rail- und Pfadprüfung unter Beachtung paralleler Pfade |
| `measurement_resistance_isolated_006` | Widerstandsmessung isoliert | `de_energized_and_discharged` | Eindeutige Verifikation einzelner Widerstände/Spulen/Sicherungen |
| `measurement_continuity_007` | Durchgangsprüfung | `de_energized_and_discharged` | Leiterbahnen, Sicherungen, Kabel und Masseverbindungen verfolgen |
| `measurement_diode_test_008` | Diodentest & Rail-Signatur | `de_energized_and_discharged` | Halbleiterübergänge und reproduzierbare Referenzsignaturen |
| `measurement_capacitance_009` | Kapazitätsmessung (isoliert) | `de_energized_and_discharged` | Kapazitätsverlust und Unterbrechung prüfen |
| `measurement_esr_010` | ESR-Messung | `de_energized_and_discharged` | Alterung/Austrocknung von Elektrolyt- und Tantalkondensatoren |
| `measurement_mosfet_static_011` | Statische MOSFET-Prüfung | `de_energized_and_discharged` | Gate-Oxid, Drain-Source, Body-Diode und Gate-Widerstand |
| `measurement_ripple_oscilloscope_012` | Ripple & Schaltknoten (Oszilloskop) | `energized` | Restwelligkeit, Regelkreisstabilität, Hiccup-Modus (Tip-and-Barrel) |
| `measurement_load_cell_bridge_013` | Wägezellen-Brückenprüfung | `device_dependent` | Brückenwiderstände, Erregung und mV-Differenzsignal |
| `measurement_hv_discharge_verify_014` | HV-Restladungs- & Spannungsfreiheitsprüfung | `de_energized_and_discharged` | Zwingende Sicherheitsprüfung vor Arbeiten an Primär-/Zwischenkreisen |
