Dataset: Globalstrahlung München (PVGIS-SARAH3)

Datei:
- `Timeseries_48.137_11.575_SA3_1kWp_crystSi_14_35deg_0deg_2023_2023.csv`

Inhalt:
- Standort: 48.137 N, 11.575 E (München)
- Höhe: 524 m
- Quelle: PVGIS-SARAH3
- PV-System: 1.0 kWp kristallines Silizium
- Neigung: 35°
- Azimut: 0°
- Systemverluste: 14 %

Spalten:
- `time`: Zeitstempel im Format JJJJMMTT:HHMM, jeweils 10 Minuten nach der Stunde (z. B. 08:10, 09:10, 10:10)
- `P`: Leistung / Ertrag des PV-Systems
- `Gb(i)`: direkte Strahlung auf die geneigte Fläche
- `Gd(i)`: diffuse Strahlung
- `Gr(i)`: reflektierte Strahlung
- `H_sun`: Höhenwinkel/Sonnenstrahlung
- `T2m`: Lufttemperatur in 2 m Höhe
- `WS10m`: Windgeschwindigkeit in 10 m Höhe
- `Int`: Index/Intensität

Achtung:
- Trotz des `:10`-Offsets sind die Messungen stündlich aufgezeichnet (immer jeweils 10 Minuten nach der vollen Stunde).
- Wenn weitere große Dateien hinzukommen, lege sie am besten in `data/large/` ab.
