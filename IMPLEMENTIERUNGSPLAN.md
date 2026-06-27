# Implementierungsplan: PV-Ertragsprognose München

## Status quo
✅ **Bereits implementiert:**
- Daten aus `data/Timeseries_48.137_11.575_SA3_1kWp_crystSi_14_35deg_0deg_2023_2023.csv` laden
- Feature Engineering (Strahlungs-, Wetter-, Zeit-Features)
- Train/Test-Split (80/20 zeitbasiert)
- LinearRegression trainiert
- DecisionTreeRegressor trainiert
- Modellbewertung (RMSE, MAE, R²)
- Eingabemaske mit `ipywidgets`

---

## Was ändert sich

### 1. Vereinfachte Eingabemaske (Zelle 8)
**Nur diese Parameter:**
- `Systemgröße (kWp)` — Slider/Text
- `Systemverluste (%)` — Slider
- `Stunde (0-23)` — Slider
- `Monat (1-12)` — Slider

**Nicht mehr in der Eingabemaske:**
- Standort (Breite/Länge) — fest auf München 48.137 / 11.575
- Strahlungswerte (Gb, Gd, Gr) — aus den historischen München-Daten genommen
- Temperatur, Windgeschwindigkeit — aus den historischen München-Daten genommen

### 2. Neue Logik: Werte aus München-Datensatz auslesen
**Neue Hilfsfunktion in Zelle 5 oder früher:**
```python
def get_weather_for_hour_month(df, hour, month):
    """
    Filtert München-Datensatz nach Stunde und Monat.
    Liefert durchschnittliche Strahlung, Temperatur, Wind.
    """
    mask = (df.index.hour == hour) & (df.index.month == month)
    subset = df[mask]
    if len(subset) == 0:
        return None  # Fallback: avg über alle Daten
    return {
        'Gb(i)': subset['Gb(i)'].mean(),
        'Gd(i)': subset['Gd(i)'].mean(),
        'Gr(i)': subset['Gr(i)'].mean(),
        'H_sun': subset['H_sun'].mean(),
        'T2m': subset['T2m'].mean(),
        'WS10m': subset['WS10m'].mean(),
    }
```

### 3. Prognose-Funktion
**In Zelle 8 — vereinfachte Signatur:**
```python
def predict_prognose(system_size, verluste, hour, month):
    """
    Nimmt 4 Parameter, lädt Wetter aus München-Daten,
    gibt beide Prognosen aus.
    """
    weather = get_weather_for_hour_month(df, hour, month)
    if weather is None:
        print("Keine Daten für diese Stunde/Monat gefunden.")
        return
    
    X_new = pd.DataFrame({
        'Gb(i)': [weather['Gb(i)']],
        'Gd(i)': [weather['Gd(i)']],
        'Gr(i)': [weather['Gr(i)']],
        'H_sun': [weather['H_sun']],
        'T2m': [weather['T2m']],
        'WS10m': [weather['WS10m']],
        'hour_sin': [np.sin(2 * np.pi * hour / 24)],
        'hour_cos': [np.cos(2 * np.pi * hour / 24)],
        'month_sin': [np.sin(2 * np.pi * (month - 1) / 12)],
        'month_cos': [np.cos(2 * np.pi * (month - 1) / 12)]
    })
    
    faktor = system_size * (1 - verluste / 100)
    p_lin = modell_lin.predict(X_new)[0] * faktor
    p_tree = modell_tree.predict(X_new)[0] * faktor
    
    print(f"📍 München | {hour:02d}:00 Uhr | {month}. Monat")
    print(f"Systemgröße: {system_size} kWp | Verluste: {verluste}%")
    print()
    print(f"🔵 LinearRegression:  {p_lin:.2f} kW")
    print(f"🟢 DecisionTree:      {p_tree:.2f} kW")
```

---

## Umsetzungs-Schritte

### Phase 1: Code-Struktur anpassen
1. **Zelle 5** — Neue Funktion `get_weather_for_hour_month()` hinzufügen
2. **Zelle 8** — Eingabemaske vereinfachen (nur 4 Parameter)
3. **Zelle 8** — Prognose-Funktion vereinfachen (nur 4 Parameter)
4. **Zelle 8** — Output formatieren (München-Info, beide Modelle nebeneinander)

### Phase 2: Test
- Notebook öffnen
- Kernel wählen
- "Run All Cells" ausführen
- Mit verschiedenen Stunden/Monaten/Größen testen

### Phase 3: Abgabe vorbereiten
- README aktualisieren (nur München, 2 Modelle)
- Notebook speichern + committen

---

## Finale Notebook-Struktur

| Zelle | Titel | Was es macht |
|-------|-------|-----------|
| 1 | Überschrift | Markdowntext |
| 2 | Imports | pandas, numpy, sklearn |
| 3 | Datenladen | Munich-CSV einlesen |
| 4 | Datenüberblick | head(), shape, columns |
| 5 | Hilfsfunktion | `get_weather_for_hour_month()` |
| 6 | Feature Engineering | X, y vorbereiten |
| 7 | Train/Test-Split | 80/20 Split |
| 8 | Modelltraining | LinearRegression + DecisionTree |
| 9 | Modellbewertung | RMSE, MAE, R² auf Test-Set |
| **10** | **Eingabemaske & Prognose** | 4 Slider + Ausgabe (neu vereinfacht) |

---

## Output-Beispiel

```
📍 München | 10:00 Uhr | 6. Monat
Systemgröße: 3.5 kWp | Verluste: 15%

🔵 LinearRegression:  2.45 kW
🟢 DecisionTree:      2.38 kW
```

---

## Aufwand

| Task | Aufwand |
|------|---------|
| Hilfsfunktion schreiben | 5 min |
| Eingabemaske vereinfachen | 5 min |
| Prognose-Funktion anpassen | 5 min |
| Testen | 5 min |
| **Total** | **~20 min** |
