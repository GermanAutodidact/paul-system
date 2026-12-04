---
id: comp_capacitors
title: "Kondensatoren (Keramik/MLCC, Elektrolyt, Polymer, Tantal und Folie)"
category: components
component_family: "Passive kapazitive Bauelemente (MLCC, Aluminium-Elektrolyt, Polymer, Tantal, Folien- und Sicherheitskondensatoren)"
status: verified
summary: "Systematische Bauteildiagnostik für Keramik-, Elektrolyt- und Folienkondensatoren mit Fokus auf Kapazität, ESR, Leckstrom, Biegerisse, Alterung und sichere Entladung."
evidence_basis:
  - manufacturer_datasheet
  - manufacturer_application_note
  - physics_calculation
  - multiple_independent_sources
safety_level: mains_or_high_energy
terminals:
  - "Anschluss 1 / Pluspol (+ bei polarisierten Elektrolyt- und Tantalkondensatoren)"
  - "Anschluss 2 / Minuspol (- bei polarisierten Elektrolyt- und Tantalkondensatoren)"
typical_failure_modes:
  - "ESR-Anstieg und Kapazitätsverlust bei nassen Aluminium-Elektrolytkondensatoren durch thermisch beschleunigte Elektrolyt-Austrocknung"
  - "Niederohmiger Kurzschluss oder erhöhter Leckstrom bei MLCCs durch mechanische Biegerisse (Flex Cracks), thermischen Schock oder Überspannung"
  - "Kurzschluss mit thermischer Zerstörung bei Tantalkondensatoren nach Verpolung, Einschaltstromspitzen oder Überspannung"
  - "Schleichender Kapazitätsverlust bei selbstheilenden Metallpapier-/Folienkondensatoren (z. B. X2-Entstör- und Netzteil-Kondensatoren) durch wiederholte Impulsdurchschläge"
  - "Auslaufen von Elektrolyt mit anschließender Leiterbahn- und Durchkontaktierungskorrosion sowie parasitären Kriechströmen"
in_circuit_test_limits: "In-Circuit-Kapazitätsmessungen sind auf Versorgungsschienen nahezu immer unbrauchbar, weil alle parallelen Entkoppelkondensatoren summiert und durch Halbleiterpfade verfälscht werden. In-Circuit-ESR-Messungen können als schnelle Vorprüfung dienen, jedoch maskieren parallel geschaltete intakte Kondensatoren einen einzelnen defekten Elko; sichere Bewertung erfordert Ausbau."
related_measurements:
  - measurement_hv_discharge_verify_014
  - measurement_resistance_incircuit_005
  - measurement_capacitance_009
  - measurement_esr_010
  - measurement_ripple_oscilloscope_012
  - measurement_dc_voltage_rail_001
source_references:
  - SRC-AN-ADI-AN1144
  - SRC-AN-ADI-SMPS-LAB
  - SRC-AN-MICROCHIP-AN27
  - SRC-STD-IEC61010-FLUKE
  - SRC-GH-EEVBLOG-WIKI
  - SRC-GH-CIRCUITLENS
last_reviewed: "2026-11-19"
---

# Kondensatoren (Keramik/MLCC, Elektrolyt, Polymer, Tantal und Folie)

## 1. Funktion und physikalisches Prinzip

Kondensatoren speichern elektrische Energie im elektrischen Feld zwischen zwei durch ein Dielektrikum getrennten Elektroden ($Q = C \cdot U$, gespeicherte Energie $E = \frac{1}{2} C U^2$). Für Gleichstrom sperren sie im eingeschwungenen Zustand (bis auf den realen Leckstrom), während sie für Wechselstrom einen frequenzabhängigen Blindwiderstand darstellen:

$$X_C = \frac{1}{2 \pi f C}$$

Ein realer Kondensator verhält sich jedoch nicht ideal. Sein Ersatzschaltbild besteht neben der Kapazität $C$ aus dem **äquivalenten Serienwiderstand (ESR)**, der **äquivalenten Serieninduktivität (ESL)** sowie einem parallelen **Isolations- bzw. Leckwiderstand ($R_\text{leak}$)**. In der Praxis sind es sehr häufig nicht nur Abweichungen der Kapazität, sondern vor allem ein erhöhter ESR oder unzulässiger Leckstrom, die Schaltungen funktionsunfähig machen.

## 2. Einsatzbereiche in realen Geräten

- **Keramikkondensatoren (MLCC):**
  - *Klasse 1 (z. B. C0G/NP0):* Temperatur- und spannungsstabile Zeitglieder, Oszillatoren, präzise Filter und Messschaltungen.
  - *Klasse 2 (z. B. X7R, X5R):* Lokale Abblockung und Entkopplung direkt an IC-Versorgungspins, Ausgangsfilter hochfrequenter Schaltregler.
- **Aluminium-Elektrolytkondensatoren (nass & leitfähiges Polymer):** Zwischenkreisspeicherung (Bulk-Kondensatoren im Primärkreis), Glättung und Siebung von Versorgungsschienen, Stütz- und Anlaufkondensatoren für PWM-Controller.
- **Tantalkondensatoren:** Kompakte Energiespeicher und Siebkondensatoren in Niederspannungs- und Industrieplatinen (strikte Spannungs-Derating-Anforderungen beachten).
- **Folienkondensatoren (MKP, MKT, Polystyrol/Polypropylen):**
  - *X- und Y-Sicherheitskondensatoren:* Funkentstörung am Netzeingang (nur durch typgeprüfte Sicherheitskondensatoren derselben Klasse ersetzen!).
  - *Snubber-, Resonanz-, Kondensatornetzteil- und Audio-Koppelkondensatoren:* Hohe Impulsfestigkeit, niedriger Verlustfaktor und geringe Verzerrung.

## 3. Anschlüsse, Bauformen und Kennzeichnung

- **Unpolarisierte Typen (MLCC, Folie, bipolare Elkos):** Einbaurichtung elektrisch beliebig. SMD-MLCCs sind in der Regel unbeschriftet — Wert und Spannungsfestigkeit stammen aus Schaltplan, Stückliste oder Referenzmessung.
- **Polarisierte Typen (Alu-Elko, Polymer, Tantal):** Strenge Polung beachten!
  - *Radial-THT-Elkos:* Der Minuspol ist in der Regel durch einen Streifen auf dem Mantel und das kürzere Bein gekennzeichnet.
  - *SMD-Alu-Elkos:* Farbige Markierung auf dem Becher kennzeichnet üblicherweise den Minuspol (im Zweifel Datenblatt prüfen).
  - *SMD-Tantalkondensatoren:* **Achtung Verwechslungsgefahr!** Der Balken auf dem Gehäuse markiert bei Tantalkondensatoren typischerweise den **Pluspol (Anode)** — genau umgekehrt zu den meisten Aluminium-Elkos. Polung immer am konkreten Datenblatt und Platinenaufdruck verifizieren.

## 4. Elektrische Eigenschaften und Datenblattparameter

> [!IMPORTANT]
> Kapazitätstoleranzen, zulässige ESR-Grenzwerte, Ripple-Strom-Ratings und Lebensdauerangaben sind streng serien- und herstellerspezifisch. Pauschale ESR-Tabellen sind lediglich grobe Erfahrungswerte (`experience_value`) und ersetzen nicht das Datenblatt der konkreten Baureihe.

Wichtige Datenblattgrößen:

- **Nennkapazität und Toleranz:** Bei vielen Elektrolytkondensatoren ±20 %, bei Folien- und Klasse-1-MLCCs deutlich enger.
- **Nennspannung ($U_R$) und DC-Bias-Effekt:** Klasse-2-MLCCs (z. B. X5R/X7R) verlieren unter anliegender Gleichspannung einen erheblichen Teil ihrer effektiven Kapazität; der Effekt hängt stark von Baugröße, Dielektrikum und Hersteller ab.
- **ESR und Verlustfaktor ($\tan\delta$):** Bestimmen die Restwelligkeit ($\Delta U_\text{ESR} = \Delta I_\text{Ripple} \cdot \text{ESR}$) sowie die Eigenerwärmung ($P_\text{ESR} = I_\text{rms}^2 \cdot \text{ESR}$). Der ESR nasser Elkos ist zudem stark temperaturabhängig (kalt deutlich höher als im warmen Betrieb).
- **Zulässiger Rippelstrom ($I_R$) und Temperatur-/Lebensdauerklasse:** Eine hohe Betriebstemperatur (durch Umgebungswärme oder hohe Ripple-Ströme) verkürzt die Lebensdauer nasser Elkos drastisch.
- **Leckstrom ($I_\text{leak}$):** Steigt mit Temperatur, anliegender Spannung und Alterung des Dielektrikums.
- **Dielektrische Absorption:** Nach kurzzeitigem Entladen kann sich über die Zeit wieder eine gefährliche Restspannung am Kondensator aufbauen (Spannungserholung).

## 5. Typische Fehlerbilder und Ausfallmechanismen

1. **Austrocknung nasser Aluminium-Elektrolytkondensatoren:** Der flüssige Elektrolyt diffundiert über Jahre und Wärme durch die Gummidichtung. Folgen: stark steigender ESR, sinkende Kapazität, hohe Restwelligkeit, Startprobleme von Schaltnetzteilen (insbesondere kleine Anlauf-Elkos am PWM-Controller, die oft äußerlich völlig unauffällig aussehen!).
2. **Aufgewölbte Kappe, geöffnete Sollbruchstelle, Elektrolytaustritt:** Folge interner Gasbildung durch Übertemperatur, Verpolung, Überspannung oder übermäßigen Ripple-Strom. Ausgelaufener Elektrolyt ist leitfähig und korrosiv — er zerstört benachbarte Leiterbahnen und erzeugt Kriechströme.
3. **Biegerisse (Flex Cracks) bei SMD-MLCCs:** Mechanische Platinenbiegung (beim Verschrauben, Stecken oder Trennen von Nutzen) verursacht feine Risse in der Keramik. Feuchtigkeit und Spannung führen zu internen Kurzschlüssen oder thermischem Durchgehen — eine der häufigsten Ursachen für kurzgeschlossene Versorgungsschienen.
4. **Leckstrom- und Kurzschlussfehler bei Tantalkondensatoren:** Empfindlich gegen Spannungsspitzen und Einschaltstromstöße; fallen häufig niederohmig aus und verfärben/verkohlen dabei.
5. **Kapazitätsverlust bei X2-Folienkondensatoren (besonders in kapazitiven Netzteilen):** Wiederholte Netztransienten führen zu lokalen Selbstheilungen der Metallisierung; die Fläche schrumpft, die Kapazität sinkt drastisch, und die versorgte Schaltung bricht unter Last zusammen, obwohl kein Kurzschluss vorliegt.

## 6. Geeignete Messverfahren

| Ziel der Prüfung | Messverfahren | Betriebszustand | Hinweis |
|---|---|---|---|
| **Zwingende Sicherheitsprüfung vor jeder berührenden Messung** | `measurement_hv_discharge_verify_014` | Allpolig getrennt & entladen | Restspannung direkt an den Anschlüssen prüfen und nach kurzer Wartezeit erneut kontrollieren |
| Prüfung auf groben Kurzschluss | `measurement_resistance_incircuit_005` | Spannungsfrei & entladen | Steigender Ohm-Wert deutet auf normale Aufladung; dauerhaft nahe 0 Ohm auf Kurzschluss (oder niederohmige Parallellast) |
| Kapazitätsbestimmung | `measurement_capacitance_009` | Spannungsfrei, entladen & **isoliert** | Mindestens ein Anschluss ausgelötet; bei Elkos zwingend mit ESR-Messung kombinieren |
| Alterungs- und Innenwiderstandsprüfung | `measurement_esr_010` | Spannungsfrei & entladen | 100-kHz-ESR- oder LCR-Meter; Prüffrequenz und Bauteiltemperatur dokumentieren |
| Beurteilung im realen Betrieb (Ripple / Siebwirkung) | `measurement_ripple_oscilloscope_012` | Eingeschaltet unter Last | Direkt am Kondensator mit kurzer Massefeder (Tip-and-Barrel) messen (`SRC-AN-ADI-SMPS-LAB`, `SRC-AN-ADI-AN1144`) |
| Gleichspannung / Betriebsspannungsprüfung | `measurement_dc_voltage_rail_001` | Eingeschaltet | Prüft, ob Nennspannung eingehalten und kein starker Spannungseinbruch vorliegt |

### Spezifische Sicherheitsanforderungen

- **Lebens- und Geräteschutz bei Restladung:** Zwischenkreis- und Hochvolt-Kondensatoren speichern lebensgefährliche Energie, auch lange nach Ziehen des Netzsteckers (z. B. bei defektem Entladewiderstand oder unterbrochener Schaltstufe). Niemals mit einem Schraubendreher kurzschließen (Lichtbogen-, Spritzer- und Leiterbahnschaden)! Stattdessen kontrolliert über einen ausreichend dimensionierten, isolierten Leistungswiderstand entladen und Spannungsfreiheit mit `measurement_hv_discharge_verify_014` bestätigen (`SRC-STD-IEC61010-FLUKE`).
- **Messgeräteschutz:** Ein geladener Kondensator zerstört Kapazitäts- und ESR-Meter unmittelbar.
- **Sicherheitskondensatoren (X/Y):** Im Netzeingang ausschließlich durch zertifizierte Typen gleicher Klasse und Spannungsfestigkeit ersetzen.

## 7. Grenzen der Messverfahren

- **In-Circuit-Kapazitätsmessung:** Auf Versorgungsschienen liegen zahlreiche Kondensatoren parallel; das DMM misst die Gesamtsumme plus Verfälschung durch Halbleiterpfade.
- **Verfälschung durch Leckstrom beim DMM-Kapazitätsbereich:** Viele Multimeter messen die Kapazität über die Ladezeit mit einem Konstantstrom. Ein Kondensator mit hohem Leckstrom lädt langsamer auf — das DMM zeigt dann eine **scheinbar viel zu hohe Kapazität** oder `OL` an!
- **In-Circuit-ESR-Messung:** Ein einzelner defekter hochohmiger Elko neben mehreren intakten Parallelkondensatoren oder niederohmigen Keramikkondensatoren kann durch die Parallelschaltung einen unauffälligen Gesamt-ESR vortäuschen.
- **Fehlende Nennspannung beim Handmessgerät:** DMM und ESR-Meter prüfen nur bei sehr kleiner Spannung (Millivolt bis wenige Volt). Spannungsabhängige Durchschläge, Leckströme nahe Nennspannung und der DC-Bias-Kapazitätsverlust von MLCCs bleiben dabei verborgen.
- **Thermische Abhängigkeit:** Ein gealterter Elko kann im kalten Zustand einen drastisch erhöhten ESR zeigen, der bei Erwärmung (z. B. nach kurzem Betrieb oder Föhn-Test) vorübergehend sinkt — oder umgekehrt erst bei Betriebstemperatur stark leckt.

## 8. Interpretation möglicher Messergebnisse

| Beobachtetes Messergebnis | Fachliche Interpretation | Wirkung auf Hypothesenstatus |
|---|---|---|
| Isolierte Kapazität im Toleranzbereich **und** ESR gemäß Serien-Datenblatt | Elektrische Grundparameter bei kleiner Prüfspannung unauffällig | Hypothese „Kapazitäts-/ESR-Alterung“ wird `weakened` (Leckstrom bei Nennspannung ggf. noch offen) |
| Isolierte Kapazität stark erniedrigt (insb. bei X2-Folien- oder Elko-Typen) | Austrocknung, Selbstheilungsverlust oder mechanischer Defekt (z. B. gerissener MLCC) | Hypothese „Kondensator defekt“ wird `supported` (bestätigt) |
| Isolierter ESR deutlich über Datenblattwert trotz scheinbar unauffälliger Kapazität | Elektrolytalterung oder interne Kontaktdegradation; führt zu hohem Ripple und Eigenerwärmung | Hypothese „ESR-Fehler“ wird `supported` (bestätigt) |
| DMM-Kapazitätsmessung zeigt unrealistisch hohen Wert oder pendelt/läuft über | Starker Leckstrom verfälscht Ladezeitmessung | Hypothese „Dielektrikums-/Leckstromfehler“ wird `supported`; per Isolations-/Widerstandsmessung prüfen |
| Dauerhafter Kurzschluss (~0 Ohm) an MLCC-Bank im eingebauten Zustand | Entweder defekter MLCC, defektes IC oder anderer Kurzschluss auf der gemeinsamen Schiene | `unresolved` für einzelnen MLCC — Kurzschluss gezielt eingrenzen (Sichtprüfung, Wärmebild/strombegrenzte Prüfung, selektive Isolation) |
| Hoher schaltfrequenter Ripple direkt am Ausgangselko (`measurement_ripple_oscilloscope_012`) | Erhöhter ESR, Kapazitätsverlust oder Überlast/Regelungsproblem | Hypothese „Ausgangsfilter geschwächt“ wird `supported`; Elko ausgebaut auf ESR/C prüfen |

## 9. Typische Fehldiagnosen und Fallstricke

- **„Sieht äußerlich gut aus, also ist der Elko intakt“:** Ein erheblicher Teil defekter Elkos — besonders kleine Primär-Anlaufkondensatoren und trockene Hochtemperatur-Elkos — wölbt sich niemals sichtbar auf.
- **„Kapazität stimmt, also ist der Elko gut“:** Ohne ESR-Prüfung werden ausgetrocknete Schaltnetzteil-Elkos regelmäßig übersehen.
- **„Alle Kondensatoren auf Verdacht tauschen (Recapping) ohne Fehlerdiagnose“:** Verdeckt die eigentliche Fehlerursache (z. B. defektes Feedback, thermische Überlast, defekter Halbleiter) und erzeugt zusätzliche Lötrisiken.
- **Falscher Ersatztyp bei Schaltreglern:** Ein Standard-Elko statt des im Datenblatt geforderten Low-ESR-Typs überhitzt schnell; umgekehrt können manche ältere Linearregler bei zu niedrigem ESR (z. B. blindem Tausch von Tantal/Elko gegen MLCC) instabil schwingen!
- **Fehlinterpretation von Oszilloskop-Ripple durch lange Krokodilklemme:** Eine lange Masseleitung fängt Schaltfelder ein und täuscht massiven Ripple bzw. defekte Ausgangskondensatoren vor (`SRC-AN-ADI-SMPS-LAB`).

## 10. Sinnvolle Folgemessungen

1. **Bei auffälligem In-Circuit-ESR oder -Ripple:** Betroffenen Kondensator nach sicherer Entladung auslöten und isoliert mit `measurement_capacitance_009` und `measurement_esr_010` gegen das Serien-Datenblatt prüfen.
2. **Bei Kurzschluss auf einer MLCC-entkoppelten Versorgungsschiene:** Nicht wahllos alle MLCCs ablöten; erst Sichtprüfung auf Risse/Verfärbungen (insb. nahe Befestigungsschrauben und Steckern), dann gezielte Eingrenzung (z. B. thermisch mit stark strombegrenztem Labornetzteil unterhalb der Nennspannung der Schiene).
3. **Bei bestätigtem Elko-Ausfall:** Betriebsspannung (Überspannung?), Umgebungstemperatur (Nähe zu Kühlkörper/Leistungswiderstand) und Restwelligkeit nach Ersatz prüfen (`measurement_dc_voltage_rail_001`, `measurement_ripple_oscilloscope_012`), um einen raschen Folgeausfall zu verhindern.
4. **Bei ausgelaufenem Elektrolyt:** Umliegende Leiterbahnen, Durchkontaktierungen (Vias) und SMD-Bauteile unter Vergrößerung prüfen und per `measurement_continuity_007` auf Korrosionsunterbrechungen testen.

## 11. Statische Basisprüfung vs. Beurteilung unter realen Betriebsbedingungen

| Prüfebene | Was wird erfasst? | Was bleibt unerkannt? |
|---|---|---|
| **Statische Basisprüfung (DMM-Ohm, isolierte Kapazität, 100-kHz-ESR bei Raumtemperatur)** | Kapazitätsverlust, erhöhter ESR, grobe Kurzschlüsse und Unterbrechungen im spannungslosen Zustand | Leckstrom und Durchschläge nahe Nennspannung, temperaturabhängige Aussetzer, DC-Bias-Verlust bei MLCCs, reales Ripple-Dämpfungsverhalten und Eigenerwärmung unter Nenn-Ripple-Strom |
| **Beurteilung unter realen Betriebsbedingungen** | Ausgangs-Ripple direkt am Kondensator unter Nennlast (`measurement_ripple_oscilloscope_012`), thermische Erwärmung im Dauerbetrieb, Spannungsstabilität beim Kalt- und Warmstart sowie Regelkreisstabilität | Erfordert sicheren Messaufbau (bei Primärkreisen Differenzialtastkopf / Sicherheitsgrenzen beachten) |

## 12. Quellenbasis und Evidenzeinordnung

- **Primäre Herstellerquellen:** Ripple- und Schaltknoten-Messtechnik (`SRC-AN-ADI-SMPS-LAB`, `SRC-AN-ADI-AN1144`), systematische SMPS-Fehlersuche (`SRC-AN-MICROCHIP-AN27`) und elektrische Sicherheit nach IEC 61010 (`SRC-STD-IEC61010-FLUKE`).
- **Ergänzende Diagnosemethodik:** In-Circuit-Messgrenzen und evidenzbasierte Kurzschluss-Triage (`SRC-GH-CIRCUITLENS`, `SRC-GH-EEVBLOG-WIKI`).
- **Datenblattpflicht:** Nennkapazität, Toleranz, ESR-Grenzwert bei definierter Frequenz und Temperatur, Ripple-Strom-Rating, Polung und Sicherheitsklasse (X/Y) müssen zwingend dem Datenblatt des konkreten Kondensators entnommen werden.
