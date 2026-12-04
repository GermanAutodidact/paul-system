---
id: comp_load_cells_and_wheatstone_bridges
title: "Wägezellen, Dehnungsmessstreifen (DMS) und Wheatstone-Brücken"
category: sensors
component_family: "Kraft- und Gewichtssensoren (Dehnungsmessstreifen-Vollbrücke, 4-/6-Leiter-Wägezellen, Instrumentenverstärker und Delta-Sigma-ADCs z. B. HX711-Klasse)"
status: verified
summary: "Systematische Bauteildiagnostik für DMS-Wägezellen, Wheatstone-Brücken, Erregerspannung, mV/V-Differenzsignale, HX711-/ADC-Auswertung, Nullpunkt/Tara und Driftursachen."
evidence_basis:
  - manufacturer_datasheet
  - manufacturer_application_note
  - physics_calculation
  - multiple_independent_sources
safety_level: low_voltage_dc
terminals:
  - "Erregung Plus (E+ / EXC+)"
  - "Erregung Minus (E- / EXC-)"
  - "Differenzielles Messsignal Plus (S+ / SIG+ / A+)"
  - "Differenzielles Messsignal Minus (S- / SIG- / A-)"
  - "Optionale Rückführ-/Sense-Leitungen (Sense+ / Sense-) bei 6-Leiter-Wägezellen und Schirm (Shield)"
typical_failure_modes:
  - "Leitungsbruch, gelöste Lötstelle oder Kontaktkorrosion an den dünnen Wägezellen-Anschlussdrähten (Ausfall der Brücke oder springende Messwerte)"
  - "Mechanische Überlastung / plastische Verformung des Federkörpers mit dauerhaft stark verschobenem Nullpunkt-Offset (Zero Balance außerhalb Spezifikation)"
  - "Feuchtigkeitseintritt oder beschädigte Schutzbeschichtung der DMS mit starkem Isolationsverlust gegen den Metallkörper -> massiver Nullpunkt-Drift und instabile Anzeige"
  - "Fehlerhafte, verrauschte oder instabile Erregerspannung (E+/E-) durch defekten Spannungsregler, gealterte Siebelkos oder gestörten internen Regler des Mess-ADCs (z. B. HX711-Klasse)"
  - "Ausfall oder Lötstellenfehler im Instrumentenverstärker / Delta-Sigma-ADC (z. B. fehlende AVDD/DVDD, gestörte DOUT/PD_SCK-Kommunikation, gestörte Referenzspannung)"
  - "Mechanische Verspannung, Fremdkörper unter der Wägeplattform oder thermisches Kriechen (Creep / Temperaturdrift)"
in_circuit_test_limits: "Im angeschlossenen Zustand verfälschen der Erreger-Regler, Eingangsfilter, Schutzdioden und der Messverstärker/ADC die stromlose Brückenwiderstandsmessung. Für eine verbindliche Symmetrieprüfung der vier Brückenzweige muss die Wägezelle daher elektrisch von der Auswerteplatine getrennt werden. Außerdem reicht ein einfaches Multimeter mit grober Auflösung (z. B. nur 1 mV) oft nicht aus, um kleine Laständerungen im Mikrovoltbereich aufzulösen."
related_measurements:
  - measurement_load_cell_bridge_013
  - measurement_dc_voltage_rail_001
  - measurement_resistance_isolated_006
  - measurement_resistance_incircuit_005
  - measurement_continuity_007
  - measurement_ripple_oscilloscope_012
source_references:
  - SRC-AN-TI-SLYP163
  - SRC-STD-HBM-WHEATSTONE
  - SRC-GH-STRONGTRAK
  - SRC-AN-TI-SBVA094
  - SRC-STD-IEC61010-FLUKE
last_reviewed: "2026-11-19"
---

# Wägezellen, Dehnungsmessstreifen (DMS) und Wheatstone-Brücken

## 1. Funktion und physikalisches Prinzip

Eine elektronische Wägezelle wandelt eine mechanische Kraft bzw. Masse über einen elastischen Federkörper (z. B. Aluminium- oder Edelstahl-Biegebalken) in ein sehr kleines elektrisches Spannungssignal um. Auf dem Federkörper sind in der Regel vier **Dehnungsmessstreifen (DMS)** aufgeklebt, die ihren elektrischen Widerstand bei Dehnung oder Stauchung minimal verändern ($\frac{\Delta R}{R} = k \cdot \varepsilon$).

Um diese winzige Widerstandsänderung präzise und weitgehend temperaturkompensiert zu erfassen, werden die vier DMS zu einer **Wheatstone-Vollbrücke** verschaltet (`SRC-STD-HBM-WHEATSTONE`, `SRC-AN-TI-SLYP163`):
- Zwei gegenüberliegende Knoten (`E+`, `E-`) werden mit einer stabilen Gleichspannung — der **Erregerspannung ($V_\text{exc}$)** — gespeist.
- An den anderen beiden Knoten (`S+`, `S-`) entsteht im unbelasteten Idealzustand eine Differenzspannung von $0\text{ mV}$ (bei einer Gleichtaktspannung von jeweils $\approx \frac{V_\text{exc}}{2}$ gegen `E-`).
- Unter Belastung verstimmt sich die Brücke und erzeugt eine zur Last und zur Erregerspannung proportionale Differenzspannung:

$$U_\text{diff} = U_{S+} - U_{S-} = V_\text{exc} \cdot S_\text{nenn} \cdot \frac{F}{F_\text{nenn}}$$

Dabei ist $S_\text{nenn}$ der **Nennkennwert (Empfindlichkeit)** der Wägezelle in $\text{mV/V}$.

Weil $U_\text{diff}$ typischerweise nur im ein- bis zweistelligen Millivoltbereich (und bei kleinen Auflösungen im Mikrovoltbereich) liegt, folgt dahinter ein rauscharmer **Instrumentenverstärker (INA)** bzw. ein integrierter **Delta-Sigma-ADC mit programmierbarem Vorverstärker (PGA)** — häufig aus der **HX711-Klasse** oder vergleichbaren industriellen Brücken-ADCs. Durch **ratiometrische Messung** (Brückenerregung und ADC-Referenz stammen aus derselben Spannungsquelle) heben sich langsame Schwankungen von $V_\text{exc}$ im Idealfall weitgehend heraus (`SRC-AN-TI-SLYP163`).

## 2. Einsatzbereiche in realen Geräten

- **Elektronische Fein-, Küchen-, Paket- und Industriewaagen:** Einzelpunkt-Wägezellen (Single-Point Load Cells) oder vier zusammengeschaltete Halbbrücken-Sensoren in Personenwaagen.
- **Kraft-, Zug- und Drehmomentmessgeräte:** Prüfstände, Seilzugwaagen, Sport-/Fitness-Kraftsensoren (`SRC-GH-STRONGTRAK`).
- **Dosier- und Abfüllanlagen:** Prozesswaagen mit 6-Leiter-Wägezellen über längere Kabelstrecken.

## 3. Anschlüsse, Bauformen und Kennzeichnung

- **4-Leiter-Wägezelle:** `E+`, `E-`, `S+`, `S-` (plus optionaler Kabelschirm `Shield`).
- **6-Leiter-Wägezelle:** Besitzt zusätzlich `Sense+` und `Sense-`, die direkt an der Brücke angeschlossen sind und der Auswerteelektronik die tatsächliche Brückenspannung zurückmelden, um Spannungsabfälle langer Anschlusskabel zu kompensieren (`SRC-STD-HBM-WHEATSTONE`).
- **Achtung Kabelfarben:** Es gibt **keinen universell gültigen Farbcode** für Wägezellen! Zwar verwenden viele verbreitete Zellen z. B. Rot/Schwarz für Erregung und Weiß/Grün für Signal, jedoch weichen Hersteller regelmäßig davon ab (z. B. Gelb, Blau, Grau). **Anschlussbelegung stets über das konkrete Datenblatt oder durch systematische Widerstandsmessung der Brückenpaare verifizieren!**
- **HX711- und Brücken-ADC-Beschaltung (allgemein):** Analoge Versorgung (`AVDD`), digitale Versorgung (`DVDD`), geregelter Brücken-Erregerausgang (z. B. über externen Längstransistor / `VBG`-Referenz), Differenzeingänge (`INA+/INA-`, ggf. Kanal B), serielle Schnittstelle (`DOUT`, `PD_SCK`) und Abtastraten-Pin (`RATE`). Exakte Pinbelegung und Beschaltung stets dem Datenblatt des verbauten ADCs entnehmen.

## 4. Elektrische Eigenschaften und Datenblattparameter

> [!IMPORTANT]
> Brückenwiderstände (z. B. modellabhängig häufig im Bereich von 350 Ω oder 1000 Ω laut jeweiligem Datenblatt), Nennkennwerte (z. B. 1,0 mV/V oder 2,0 mV/V) und Kalibrierfaktoren sind **keine universellen Sollwerte** (`SRC-STD-HBM-WHEATSTONE`, `SRC-GH-STRONGTRAK`). Sie müssen stets dem konkreten Wägezellen-Datenblatt entnommen oder aus bekannten Größen berechnet werden (`calculated_value`).

**Rechenbeispiel (ausdrücklich als `calculated_value` zur Formelillustration, kein Gerätesollwert):**
Bei einer Wägezelle mit Datenblatt-Empfindlichkeit $S_\text{nenn} = 2{,}0\text{ mV/V}$ und einer gemessenen Erregerspannung $V_\text{exc} = 5{,}0\text{ V}$ ergibt sich bei 100 % Nennlast ein rechnerischer Vollausschlag von:

$$U_\text{diff,FS} = 5{,}0\text{ V} \cdot 2{,}0\text{ mV/V} = 10{,}0\text{ mV}$$

Ein einzelnes Prozent der Nennlast entspricht somit bereits nur noch $0{,}1\text{ mV}$ ($100\,\mu\text{V}$)! Dies erklärt, warum selbst kleinste Kontaktübergangswiderstände, Thermospannungen oder Versorgungsstörungen sofort sichtbare Fehler verursachen.

Relevante Datenblattgrößen:
- **Eingangswiderstand ($R_\text{in}$ zwischen `E+`/`E-`) und Ausgangswiderstand ($R_\text{out}$ zwischen `S+`/`S-`):** Durch interne Temperatur- und Abgleichwiderstände ist $R_\text{in}$ oft etwas höher als $R_\text{out}$ (`SRC-STD-HBM-WHEATSTONE`).
- **Nullpunktabweichung (Zero Balance):** Zulässiger unbelasteter Offset in % vom Nennkennwert (wird im Gerät per **Tara / Zero-Kalibrierung** herausgerechnet).
- **Isolationswiderstand:** Sehr hoher Widerstand (laut Datenblatt typisch im Gigaohm-Bereich) zwischen allen Brückenanschlüssen und dem Metall-Federkörper.
- **Kriechen (Creep) und Temperaturkoeffizienten (TK0, TKC):** Beschreiben die zeitliche und thermische Drift unter konstanter Last.

## 5. Typische Fehlerbilder und Ausfallmechanismen

1. **Gebrochener Anschlussdraht oder kalte Lötstelle:** Die feinen Litzen am Austritt der Wägezelle oder an den Platinenpads brechen durch Bewegung oder Korrosion. Folge: `OL` in einem Brückenzweig, Sättigung des ADC-Wertes oder extreme Sprünge beim Berühren des Kabels.
2. **Mechanische Überlastung / plastische Verformung:** Nach einem Sturz oder Überschreiten der Grenzlast federt der Balken nicht mehr vollständig zurück. Der elektrische Nullpunkt liegt außerhalb des zulässigen Tara-Fensters -> Waage zeigt Fehlercodes (z. B. `ERR` / `EEEE` / `OUT2`) oder lässt sich nicht mehr nullen.
3. **Feuchtigkeit und Isolationsverlust:** Eingedrungene Feuchtigkeit (z. B. bei Küchen- oder Laborwaagen) bildet niederohmige Parallelpfade zwischen DMS und Metallkörper. Folge: stark wandernder Nullpunkt (Drift), unruhige Anzeige und fehlende Reproduzierbarkeit.
4. **Instabile Erregerspannung oder verrauschte Analogversorgung:** Ein gealterter Siebelko, ein defekter LDO oder ein fehlerhafter interner Regler (z. B. externer Transistor an `BASE`/`AVDD` eines HX711-Moduls) lässt $V_\text{exc}$ einbrechen oder verrauschen -> schwankende Messwerte oder eingefrorener Messwert.
5. **ADC- oder Kommunikationsfehler (z. B. HX711-Klasse):** Fehlende `DVDD`/`AVDD`, abgerissene Masseverbindung zwischen Analog- und Digitalteil, klemmende `DOUT`-Leitung oder falscher Takt/Timing vom Mikrocontroller -> Anzeige bleibt bei `0`, zeigt Maximalwert oder friert ein.
6. **Mechanische Nebenschlüsse (Kraftnebenschluss):** Krümel, eingeklemmte Kabel, verbogene Gehäuseteile oder klemmende Überlastanschläge leiten einen Teil der Gewichtskraft am Federkörper vorbei -> Waage wiegt zu wenig, zeigt starke Hysterese oder kehrt nicht auf Null zurück.

## 6. Geeignete Messverfahren

| Ziel der Prüfung | Messverfahren | Betriebszustand | Hinweis |
|---|---|---|---|
| **Dreistufige Komplettprüfung der Wägezelle** (Brückenwiderstände, $V_\text{exc}$, $U_\text{diff}$ ohne/mit Prüfmasse) | `measurement_load_cell_bridge_013` | Stufe 1: spannungsfrei & abgeklemmt; Stufen 2–3: eingeschaltet | Zentrales Verfahren zur Trennung von Wägezellen- und Elektronikdefekt |
| Prüfung der Erregerspannung (`E+` gegen `E-`), Gleichtaktspannung (`S+`/`S-` gegen `E-`) und ADC-Versorgung (`AVDD`/`DVDD`) | `measurement_dc_voltage_rail_001` | Eingeschaltet, ruhig stehend | Im intakten Zustand liegen `S+` und `S-` gegen `E-` jeweils sehr nahe bei $\frac{V_\text{exc}}{2}$ |
| Isolierte Prüfung der 6 möglichen Widerstandspaare (`E+/E-`, `S+/S-` und die 4 Diagonalen) sowie Isolationsprüfung gegen Metallkörper | `measurement_resistance_isolated_006` | Spannungsfrei, Wägezelle abgeklemmt | Die 4 Diagonal-Widerstände (`E+-S+`, `E+-S-`, `E--S+`, `E--S-`) müssen bei intakter unbelasteter Brücke nahezu symmetrisch sein (`SRC-STD-HBM-WHEATSTONE`) |
| Vorprüfung auf groben Kurzschluss auf der Analog-Versorgungsschiene | `measurement_resistance_incircuit_005` | Spannungsfrei | Prüft, ob die Analog-Versorgung des ADCs kurzgeschlossen ist |
| Kabel- und Schirm-Durchgangsprüfung | `measurement_continuity_007` | Spannungsfrei | Erkennt Kabelbrüche und fehlende Schirmanbindung |
| Prüfung auf Versorgungs-Ripple und EMI auf `AVDD` / `E+` | `measurement_ripple_oscilloscope_012` | Eingeschaltet | Hohes Rauschen auf `AVDD`/`E+` oder digitale Einkopplungen erzeugen starke Anzeigedrift |

### Strukturierte Brückensymmetrie-Prüfung (Stufe 1, abgeklemmt)

Bei einer intakten, symmetrischen 4-Leiter-Vollbrücke mit vier gleichen DMS-Widerständen $R$ (ohne asymmetrische Zusatzwiderstände) gilt physikalisch:
- $R_{E+,E-} \approx R_\text{in}$ (laut Datenblatt)
- $R_{S+,S-} \approx R_\text{out}$ (laut Datenblatt)
- Alle vier Brückenzweige (`E+` zu `S+`, `E+` zu `S-`, `E-` zu `S+`, `E-` zu `S-`) sind im unbelasteten Zustand nahezu gleich groß ($\approx 0{,}75 \cdot R$ bei reiner Brücke ohne Vorwiderstände, bzw. symmetrisch paarweise gleich bei internen Kompensationswiderständen). Eine deutliche Asymmetrie oder `OL` beweist einen Brücken- oder Leitungsfehler!

## 7. Grenzen der Messverfahren

- **Auflösungsgrenze einfacher Multimeter:** Ein 3½-stelliges DMM mit 1-mV-Auflösung zeigt bei einer Feinwaage mit $2\text{ mV}$ Vollausschlag kaum eine Änderung bei kleinen Prüfgewichten. Für die mV-Differenzprüfung ist ein DMM mit mindestens $0{,}1\text{ mV}$ (besser $0{,}01\text{ mV}$) Auflösung im mV-DC-Bereich notwendig (`measurement_load_cell_bridge_013`).
- **Isolationsprüfung mit Standard-DMM:** Ein Multimeter misst Widerstände meist nur bis ca. 20–50 MOhm bei geringer Prüfspannung. Beginnende Feuchtigkeitsschäden (z. B. Abfall von mehreren GOhm auf 50–100 MOhm) können bereits starken Drift verursachen, zeigen im Standard-DMM aber noch `OL`!
- **Mikro-Drift und EMI:** Thermospannungen im Mikrovoltbereich oder eingekoppelte Schaltnetzteil-Störungen sind im statischen DMM-DC-Modus oft nicht sichtbar, stören aber einen 24-Bit-Delta-Sigma-ADC massiv.
- **Software-Tara und Kalibrierdaten:** Eine elektrisch einwandfreie Wägezelle und intakte ADC-Hardware können dennoch falsche Gewichtswerte liefern, wenn Kalibrierdaten im EEPROM korrupt sind oder die Kalibrierung nach Reparatur nicht neu durchgeführt wurde.

## 8. Interpretation möglicher Messergebnisse

| Beobachtetes Messergebnis | Fachliche Interpretation | Wirkung auf Hypothesenstatus |
|---|---|---|
| Abgeklemmte Brücke: $R_\text{in}$, $R_\text{out}$ und Diagonalen symmetrisch; im Betrieb $V_\text{exc}$ stabil und $U_{S+,S-}$ steigt unter Prüfmasse gleichmäßig und reproduzierbar an | Wägezelle elektrisch plausibel -> Fehler liegt mit hoher Wahrscheinlichkeit in Verstärker/ADC, Referenz, Lötstellen, Kommunikation oder Firmware/Kalibrierung | Hypothese „Wägezelle defekt“ wird `weakened`/`contradicted`; Fokus auf ADC/Verstärker/Controller |
| Ein Brückenzweig misst abgeklemmt `OL` oder stark asymmetrisch | Leitungsbruch, kalte Lötstelle oder defekter DMS | Hypothese „Wägezelle/Kabel defekt“ wird `supported` (bestätigt) |
| Messbarer Widerstand (< mehrere MOhm im DMM) zwischen einem Brückenleiter und dem Metall-Federkörper | Schwerer Isolationsfehler (Feuchtigkeit, gequetschtes Kabel, beschädigter DMS) | Hypothese „Isolations-/Driftfehler“ wird `supported` (bestätigt) |
| Erregerspannung `E+` gegen `E-` fehlt (0 V) oder bricht ein / schwankt | Fehler in der Stromversorgung, dem LDO oder der Erreger-Regelstufe (z. B. HX711-Längstransistor) | Hypothese „Wägezelle defekt“ vorerst `weakened`; Versorgungspfad vor der Zelle untersuchen |
| Unbelasteter Nullpunkt-Offset $U_{S+,S-}$ ungewöhnlich groß (z. B. nahe Vollausschlag) trotz stabiler $V_\text{exc}$ | Mechanische Überlastung/plastische Verformung der Zelle oder mechanische Blockade/Vorlast | Mechanik prüfen; falls im frei hängenden Zustand unverändert -> Wägezelle mechanisch überlastet (`supported`) |
| $U_{S+,S-}$ bleibt stabil, aber Anzeige driftet oder springt | Störung im Messverstärker, ADC, `AVDD`-Ripple, Referenzspannung, Lötstellen an `INA+/INA-` oder digitale Störung | Hypothese „Elektronik-/ADC-Fehler“ wird `supported` |

## 9. Typische Fehldiagnosen und Fallstricke

- **Display bleibt dunkel oder zeigt Fehlermeldung -> sofort Wägezelle oder Display tauschen:** Bei einer Feinwaage mit dunklem Display ist die Ursache primär in der Energieversorgung, den Spannungsreglern oder dem Controller zu suchen — die Wägezelle legt das Display nur indirekt lahm, falls sie z. B. die Erregerschiene kurzschließt!
- **Differenzsignal gegen Masse statt direkt zwischen `S+` und `S-` messen:** Gegen `E-` liegen beide Signalleitungen bei ca. $\frac{V_\text{exc}}{2}$ (z. B. ~2,5 V bei 5 V Erregung). Die eigentliche Nutzinformation im Millivoltbereich verschwindet dabei in der Gleichtaktspannung — immer direkt zwischen `S+` und `S-` messen (`measurement_load_cell_bridge_013`)!
- **Unterschiedliche Kalibrierfaktoren anderer Geräte übernehmen:** Kalibrierfaktoren sind individuell für jede Kombination aus Wägezelle, Verstärkung und Mechanik (`SRC-GH-STRONGTRAK`).
- **Mechanische Fehler übersehen:** Ein einziges Haar, ein Staubkorn oder ein angeklemmtes Kabel unter der Wägeplatte verursacht reproduzierbare Gewichtsabweichungen und Drift, obwohl die gesamte Elektronik einwandfrei ist.
- **Ungeeignete Masseführung bei Reparaturen:** Lange, ungeschirmte Leitungen oder gemeinsame Führung mit getakteten Versorgungsströmen koppeln Störungen in die Mikrovolt-Brückensignale ein (`SRC-AN-TI-SBVA094`, `SRC-AN-TI-SLYP163`).

## 10. Sinnvolle Folgemessungen

1. **Bei bestätigtem Ausfall der Erregerspannung:** Versorgung vor dem Erreger-Regler (`measurement_dc_voltage_rail_001`) und Stromaufnahme prüfen; Wägezelle kurz abklemmen, um zu klären, ob die Zelle die Versorgung herunterzieht oder der Regler selbst defekt ist.
2. **Bei plausibler Wägezelle, aber fehlerhafter Anzeige:**
   - Gleichtaktspannung an `S+` und `S-` gegen `E-` prüfen (muss im Gleichtakt-Eingangsbereich des Verstärkers/ADCs liegen!).
   - Am ADC (z. B. HX711-Klasse): `AVDD`, `DVDD`, Referenzspannung (`VBG`), Eingangsfilterwiderstände/-kondensatoren sowie `DOUT` und `PD_SCK` (mit Oszilloskop/Logikanalysator) prüfen.
3. **Bei langsamem Drift:** `AVDD`/`E+` mit dem Oszilloskop auf Rauschen prüfen (`measurement_ripple_oscilloscope_012`), Lötstellen rund um die analogen Eingänge reinigen (Flussmittelreste entfernen!) und mechanische Aufhängung kontrollieren.
4. **Nach Reparatur / Zellenwechsel:** Nullpunkt-Offset verifizieren und eine dokumentierte Mehrpunkt-Kalibrierung mit bekannten Prüfgewichten durchführen.

## 11. Statische Basisprüfung vs. Beurteilung unter realen Betriebsbedingungen

| Prüfebene | Was wird erfasst? | Was bleibt unerkannt? |
|---|---|---|
| **Statische Basisprüfung (abgeklemmte Brückenwiderstände im DMM)** | Kabelbruch, offener DMS, grobe Brückenasymmetrie, grober Isolationskurzschluss gegen den Metallkörper | Mechanische Überlast-Hysterese, Kriechen (Creep) unter Dauerlast, Temperaturdrift, feuchtebedingte Hochohm-Leckpfade (> 50 MOhm), Rauschen der Erregerspannung, ADC-/Verstärkerlinearität |
| **Beurteilung unter realen Betriebsbedingungen** | Stabile Erregerspannung `E+/E-`, sauberes mV-Differenzsignal `S+/S-` über mehrere Laststufen (`measurement_load_cell_bridge_013`), Rückkehr zum Nullpunkt (Wiederholgenauigkeit/Hysterese), Langzeitstabilität über Minuten (Drift/Creep) und störungsfreier Digitalausgang des ADCs | Erfordert ruhige, waagerechte Aufstellung, konstante Umgebungstemperatur und kalibrierte Prüfgewichte |

## 12. Quellenbasis und Evidenzeinordnung

- **Primäre technische Quellen:** Brückenmesssysteme, Ratiometrie und kleine Differenzsignale (`SRC-AN-TI-SLYP163`), Aufbau, 4-/6-Leiter-Anschluss und Brückenprüfung von Wägezellen (`SRC-STD-HBM-WHEATSTONE`), Masseführung in Präzisions-Messschaltungen (`SRC-AN-TI-SBVA094`) sowie DMM-Messsicherheit (`SRC-STD-IEC61010-FLUKE`).
- **Ergänzender Praxisbezug:** Zusammenhang von mV/V, HX711, Tara, Kalibrierung und Drift (`SRC-GH-STRONGTRAK`, strikt ohne Übernahme projektspezifischer Kalibrierwerte).
- **Datenblattpflicht:** Nennlast, Brückenwiderstände ($R_\text{in}$, $R_\text{out}$), Nennkennwert (mV/V), zulässige Erregerspannung, Kabelfarben sowie Pinout und Verstärkung des ADCs sind stets den konkreten Datenblättern zu entnehmen.
