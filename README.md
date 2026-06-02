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
