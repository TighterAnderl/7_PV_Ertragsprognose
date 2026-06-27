# PV Ertragsprognose

Kurz: Starterprojekt für die PV-Ertragsprognose.

Struktur
- `nb_pv_ertragsprognose.ipynb` — Starter-Notebook
- `data/` — Rohdaten / Beispiel-Datasets

Kernel / Environment
Wähle im Notebook als Kernel `environment_it_energy`.
Falls der Kernel fehlt, registriere ihn (Conda):

```powershell
conda activate environment_it_energy
python -m pip install ipykernel
python -m ipykernel install --user --name environment_it_energy --display-name "Python (environment_it_energy)"
```

Ausführen
1. Notebook öffnen
2. Kernel `environment_it_energy` auswählen
3. "Run All Cells"

Eigenes Programm
- `pv_app.py` ist jetzt als eigenständiges Programm verfügbar.
- Starte es mit:

```powershell
python pv_app.py
```

- Für eine Prognose zu einer bestimmten Stunde:

```powershell
python pv_app.py --size 3.0 --loss 14 --hour 12 --month 6
```

- Für eine Jahresertragsprognose auf Basis der historischen Stundenwerte:

```powershell
python pv_app.py --annual --size 3.0 --loss 14
```

- Für zwei separate Plot-Dateien (lineare Regression und Decision Tree):

```powershell
python pv_app.py --plot
```

Es werden dann zwei Dateien erzeugt:
- `linear_regression.png`
- `decision_tree.png`

Daten
- Die vorhandene Datei ist unter `data/Timeseries_48.137_11.575_SA3_1kWp_crystSi_14_35deg_0deg_2023_2023.csv` abgelegt.
- Das Notebook liest diese Datei direkt ein und zeigt die ersten Zeilen an.
- Es enthält bereits einen Regressionsworkflow mit LinearRegression und DecisionTreeRegressor.
- Das Notebook kann nach einem lokalen Datensatz für einen Standort suchen, wenn du Breite/Länge eingibst.
- Am Ende gibt es eine Eingabemaske, in der du Systemgröße, Verluste, Standort, Stunde, Monat, Strahlung, Temperatur, Wind und Strahlungskomponenten eingeben kannst.
- Falls du weitere Datensätze hinzufügst, lege sie in `data/` oder `data/large/` ab und dokumentiere sie in `data/README.md`.

Git / Abgabe
Das Projekt ist als lokales Git-Repository initialisiert.
Um zu einem Remote zu pushen, erstelle vorher ein Remote-Repository (GitHub/GitLab) und dann:

```bash
git remote add origin <REMOTE_URL>
git branch -M main
git push -u origin main
```

Hinweis
- Große Rohdaten ggf. nicht hochladen — stattdessen in `data/README.md` dokumentieren oder einen Link bereitstellen.
