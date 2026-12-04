---
id: diag_common_fault_patterns
title: "Typische Fehlerbilder in elektronischen Schaltungen — Signaturen, Ursachen und Abgrenzung"
category: fault_patterns
status: verified
summary: >
  Systematischer Katalog zentraler Fehlerklassen auf Bauteil- und Platinenebene:
  Kurzschluss, Unterbrechung, Leckstrom, Parameterdrift, erhöhter ESR, kalte
  Lötstelle, Lötbrücke, Korrosion und intermittierende Fehler — jeweils mit
  elektrischer Signatur, Messverfahren und typischen Verwechslungsgefahren.
evidence_basis:
  - manufacturer_application_note
  - multiple_independent_sources
  - documented_measurement
safety_level: mixed_signal
related_components:
  - comp_resistors_and_potentiometers
  - comp_capacitors
  - comp_diodes_zener_schottky_rectifiers
  - comp_bjt_mosfet_igbt
  - comp_regulators_opamps_ics
  - comp_inductors_transformers_fuses
related_measurements:
  - measurement_dc_voltage_rail_001
  - measurement_voltage_drop_003
  - measurement_dc_current_series_004
  - measurement_resistance_incircuit_005
  - measurement_resistance_isolated_006
  - measurement_continuity_007
  - measurement_diode_test_008
  - measurement_capacitance_009
  - measurement_esr_010
  - measurement_ripple_oscilloscope_012
related_architectures:
  - arch_smps_flyback
  - arch_precision_scale
  - arch_dc_bldc_motor_controller
  - arch_vacuum_cleaner
  - arch_mcu_control_board
source_references:
  - SRC-GH-DEADBOARD
  - SRC-GH-CIRCUITLENS
  - SRC-GH-BDFIX
  - SRC-AN-ADI-AN1144
  - SRC-AN-INFINEON-MOSFET
  - SRC-AN-TI-SLYP163
last_reviewed: "2026-11-19"
---

# Typische Fehlerbilder in elektronischen Schaltungen

Eine strukturierte Diagnose ordnet gemessene Abweichungen präzisen **Fehlerklassen** zu. Inspiriert von physikalisch modellierten Fehlerbildern (`SRC-GH-DEADBOARD`, `SRC-GH-CIRCUITLENS`) und Hersteller-Applikationsschriften fasst dieser Katalog die neun wichtigsten Fehlerbilder auf Platinen- und Bauteilebene zusammen.

---

## 1. Kurzschluss (Short Circuit)

- **Physikalische Ursache**: Durchgeschlagenes Dielektrikum (z. B. mechanisch gerissener Keramikkondensator/MLCC), thermisch legierter Halbleiterübergang (MOSFET Drain-Source, Schottky-Diode, TVS-Diode), Metallisierungsschaden im IC oder ungewollte leitfähige Brücke.
- **Elektrische Signatur**:
  - Versorgungsspannung bricht auf nahezu $0\,\text{V}$ ein oder Schaltregler taktet im periodischen Schutzmodus (Hiccup).
  - Vorgelagerte Sicherung löst aus; strombegrenztes Labornetzteil geht sofort in die Strombegrenzung (CC).
  - Stromloser Widerstand gegen Masse extrem niedrig und in beiden Polaritäten meist symmetrisch (Ausnahme: durchgeschlagener Halbleiter mit Rest-Serienwiderstand).
- **Geeignete Messverfahren**: [`measurement_resistance_incircuit_005`](../measurement_procedures/procedures.yaml), [`measurement_diode_test_008`](../measurement_procedures/procedures.yaml), Abschnitts-Isolation, Millivolt-Verfolgung ([`measurement_voltage_drop_003`](../measurement_procedures/procedures.yaml)) und thermische Lokalisierung (siehe [rail_short_circuit_triage.md](../troubleshooting_methods/rail_short_circuit_triage.md)).
- **Verwechslungsgefahr**: Regulär niederohmige Core-Versorgungsschienen moderner Prozessoren oder Motorwicklungen.

---

## 2. Unterbrechung (Open Circuit)

- **Physikalische Ursache**: Ausgelöste Sicherung oder Thermosicherung, thermisch durchgebrannter Widerstand (z. B. Anlauf-, Gate- oder Shunt-Widerstand), gebrochene Leiterbahn, abgerissene Durchkontaktierung (Via), gerissener Bonddraht, Kabelbruch oder abgebrannte Kohlebürste.
- **Elektrische Signatur**:
  - Vor dem betroffenen Element liegt die volle Betriebsspannung an; dahinter $0\,\text{V}$ (oder ein schwebendes Potenzial).
  - Über dem offenen Element fällt unter Betriebsbedingungen die **volle anliegende Spannung** ab ([`measurement_voltage_drop_003`](../measurement_procedures/procedures.yaml)).
  - Stromlos gemessen: `OL` (unendlicher Widerstand) bzw. drastisch über Sollwert.
- **Geeignete Messverfahren**: [`measurement_dc_voltage_rail_001`](../measurement_procedures/procedures.yaml), [`measurement_voltage_drop_003`](../measurement_procedures/procedures.yaml), [`measurement_continuity_007`](../measurement_procedures/procedures.yaml), [`measurement_resistance_isolated_006`](../measurement_procedures/procedures.yaml).
- **Verwechslungsgefahr**: Eine aktive Abschaltung (z. B. gesperrter MOSFET wegen fehlendem `Enable`-Signal oder blockiertem BMS) erzeugt ebenfalls $0\,\text{V}$ am Ausgang — das Bauteil selbst ist aber nicht defekt unterbrochen, sondern wird schlicht nicht angesteuert!

---

## 3. Leckstrom (Leakage Current / Soft Short)

- **Physikalische Ursache**: Vorgeschädigtes Kondensator-Dielektrikum (Elko, Tantal, MLCC), gealterte Sperrschicht in Dioden/MOSFETs, Feuchtigkeit oder Flussmittel-/Elektrolytrückstände auf hochohmigen Leiterplattenknoten.
- **Elektrische Signatur**:
  - Oft kein harter $0\,\Omega$-Kurzschluss, sondern ein ungewöhnlicher Parallelwiderstand im Bereich einiger zehn Ohm bis Megaohm (häufig spannungs- oder temperaturabhängig!).
  - Erhöhte Ruhestromaufnahme ([`measurement_dc_current_series_004`](../measurement_procedures/procedures.yaml)), schneller Akkuverlust, verschobene Vorspannung in hochohmigen Analog-/Sensorkreisen oder scheinbar zu hohe Kapazitätsanzeige am DMM ([`measurement_capacitance_009`](../measurement_procedures/procedures.yaml)).
- **Geeignete Messverfahren**: Strommessung am Labornetzteil, isolierte Isolations-/Widerstandsmessung, Spannungsprüfung an hochohmigen Teilern (z. B. Feedback- oder Sensorpfad), thermische Erwärmung.
- **Verwechslungsgefahr**: Ein Leckstrom tritt teils erst nahe der Nennspannung oder bei Betriebstemperatur auf und bleibt bei der 1-V-Prüfspannung eines DMMs unauffällig.

---

## 4. Parameterdrift (Value Drift)

- **Physikalische Ursache**: Langzeit-Übertemperatur an Widerständen (besonders Anlauf-, Snubber- und Feedback-Widerständen), mechanische Ermüdung oder Feuchtigkeit an Dehnungsmessstreifen (`SRC-AN-TI-SLYP163`), Alterung von Optokoppler-LEDs (sinkendes Stromübertragungsverhältnis CTR) oder Referenzspannungsquellen.
- **Elektrische Signatur**:
  - Schaltung funktioniert scheinbar teilweise noch, verlässt aber Toleranzfenster: zu niedrige/zu hohe Ausgangsspannung, langsames Weglaufen eines Sensor-Nullpunkts (Zero-Drift), verschobene Schaltschwellen.
  - Messwert weicht schleichend von der berechneten oder datenblattbasierten Erwartung ab.
- **Geeignete Messverfahren**: [`measurement_resistance_isolated_006`](../measurement_procedures/procedures.yaml), [`measurement_dc_voltage_rail_001`](../measurement_procedures/procedures.yaml), [`measurement_load_cell_bridge_013`](../measurement_procedures/procedures.yaml).
- **Verwechslungsgefahr**: In-Circuit-Widerstandsmessungen zeigen durch Parallelpfade fast immer *kleinere* Werte als der Aufdruck — ein hochohmig gedrifteter Widerstand kann daher erst nach einseitigem Auslöten sicher quantifiziert werden.

---

## 5. Erhöhter ESR (Equivalent Series Resistance)

- **Physikalische Ursache**: Austrocknung des flüssigen Elektrolyts in Aluminium-Elektrolytkondensatoren (beschleunigt durch Wärme und hohen Ripple-Strom) oder interne Kontaktkorrosion.
- **Elektrische Signatur**:
  - Die reine DC-Spannungsmessung wirkt im Leerlauf oft noch scheinbar korrekt, bricht aber unter Last ein oder zeigt massive Wechselspannungs-Restwelligkeit (`SRC-AN-ADI-AN1144`).
  - Schaltnetzteile starten im kalten Zustand schwer (da ESR kalt deutlich höher ist), gehen in Hiccup-Schleifen oder erzeugen Instabilitäten in nachgelagerten Mess- und MCU-Schaltungen.
  - Wichtig: Ein gealterter Elko kann äußerlich völlig plan aussehen (keine Wölbung) und sogar eine noch halbwegs normale Kapazität zeigen, während sein ESR bereits um den Faktor 10 bis 100 über dem Datenblattwert liegt!
- **Geeignete Messverfahren**: [`measurement_esr_010`](../measurement_procedures/procedures.yaml), [`measurement_ripple_oscilloscope_012`](../measurement_procedures/procedures.yaml) und ergänzend [`measurement_capacitance_009`](../measurement_procedures/procedures.yaml).
- **Verwechslungsgefahr**: Parallele intakte Kondensatoren auf derselben Schiene senken den In-Circuit-ESR-Messwert und können einen einzelnen trockenen Elko maskieren.

---

## 6. Kalte und gerissene Lötstelle (Cold / Cracked Solder Joint)

- **Physikalische Ursache**: Mechanische Zug-/Biegebelastung (Steckbuchsen, Taster, schwere Transformatoren), zyklische thermische Ausdehnung (Leistungswiderstände, MOSFETs, Regler) oder unzureichende Benetzung bei der Fertigung.
- **Elektrische Signatur**:
  - Erhöhter, oft schwankender Übergangswiderstand oder vollständige Unterbrechung.
  - Unter realer Last entsteht ein deutlicher, lokaler Spannungsabfall über der Lötstelle ([`measurement_voltage_drop_003`](../measurement_procedures/procedures.yaml)) inkl. lokaler Erwärmung.
  - Häufig druck-, klopf- oder temperaturabhängiges Verhalten.
- **Geeignete Messverfahren**: Sichtprüfung unter Vergrößerung, [`measurement_voltage_drop_003`](../measurement_procedures/procedures.yaml) unter Last, vorsichtige isolierte Druckprobe bei laufender Messung.
- **Verwechslungsgefahr**: Beim Aufdrücken einer Multimeter-Messspitze auf den Bauteilpin drückt man eine gerissene Lötstelle oft unbewusst zusammen — der Fehler verschwindet während der Messung! Daher möglichst am **Nachbar-Pad oder der weiterführenden Leiterbahn** statt direkt auf dem lockeren Pin kontaktieren.

---

## 7. Lötbrücke (Solder Bridge)

- **Physikalische Ursache**: Lotüberschuss bei Hand- oder Reflow-Lötung, gelöste Lotkugeln oder mechanisch verschmierte Zinnreste zwischen eng benachbarten Pads (z. B. 0,5-mm-Pitch-ICs).
- **Elektrische Signatur**:
  - Direkte niederohmige Verbindung ($< 0{,}5\,\Omega$) zwischen zwei elektrisch eigentlich getrennten Netzen (z. B. Datenleitung gegen GND, benachbarte IC-Pins oder Versorgung gegen Signal).
  - Typisch nach Vorreparaturen oder an stark überhitzten Leistungsbauteilen.
- **Geeignete Messverfahren**: Optische Inspektion unter Mikroskop/Lupe (Schräglicht!), [`measurement_continuity_007`](../measurement_procedures/procedures.yaml) zwischen benachbarten Pins (Abgleich gegen Pinout/Schaltplan, da manche Nachbarpins regulär gebrückt sind!).

---

## 8. Korrosion und Feuchtigkeitsschaden

- **Physikalische Ursache**: Ausgelaufene Alkalibatterien (Kalilauge), ausgetretener Kondensator-Elektrolyt, Kondenswasser oder aggressive Umgebungsdämpfe.
- **Elektrische Signatur**:
  - Doppelwirkung: Einerseits **Kriechströme/Leckpfade** zwischen Leiterbahnen (besonders kritisch in hochohmigen Sensor-, Wägezellen- und Feedback-Schaltungen), andererseits **weggefressene Kupferbahnen, Vias und Bauteilanschlüsse** (Unterbrechung).
  - Verursacht oft erratische Messwertdrift, Fehlauslösungen von Tasten oder totalen Versorgungsausfall.
- **Geeignete Messverfahren**: Visuelle Begutachtung, Durchgangsprüfung ([`measurement_continuity_007`](../measurement_procedures/procedures.yaml)) aller betroffenen Vias und Leiterbahnsegmente, nach fachgerechter Reinigung/Neutralisation erneute Widerstands- und Funktionsprüfung.

---

## 9. Intermittierende Fehler (Intermittent Faults)

- **Physikalische Ursache**: Kombination aus Haarrissen in Leiterbahnen/Lötstellen, oxidierten Steck- oder Relaiskontakten, Kabelbrüchen in bewegten Leitungen (z. B. Staubsauger-Netzkabel, Wägezellenkabel), thermisch kritischen Halbleitern oder grenzwertigem ESR.
- **Elektrische Signatur**:
  - Gerät verhält sich auf dem Werkbanktisch zeitweise völlig unauffällig und fällt erst unter Wärme, mechanischer Bewegung, Vibration oder realer Betriebslast aus.
- **Geeignete Messverfahren**:
  - Langzeit- oder Min/Max-Aufzeichnung am DMM bzw. Trigger-Aufzeichnung am Oszilloskop.
  - Systematische, jeweils **einzelne** Variation von Einflussgrößen: (1) mechanische Bewegung an Kabeln/Steckern, (2) lokale Erwärmung/Abkühlung, (3) schrittweise Belastung — niemals alles gleichzeitig verändern, sonst bleibt die Ursache unklar!
