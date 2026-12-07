# German-Pension-Calculator
Python CLI tool to estimate German statutory pension points (Entgeltpunkte), contributions, and gross monthly pension from annual Meldebescheinigung zur Sozialversicherung (RV-Brutto) CSV data—including future salary projections and Elternzeit / Kindererziehungszeiten credits.

# German Statutory Pension Estimator (`Entgeltpunkte` Calculator)

A lightweight, zero-dependency Python tool that calculates your accumulated German statutory pension points (**Entgeltpunkte**), total contributions paid, and estimated gross monthly pension from a simple CSV file.

It is designed around the annual **beitragspflichtiges Bruttoarbeitsentgelt** (*RV-Brutto*) reported on your employer's **Meldebescheinigung zur Sozialversicherung**, and supports both multi-year future projections and **Elternzeit / Kindererziehungszeiten** (child-raising pension credits).

---

## Features

- **Official & Provisional DRV Parameters:** Uses historical and provisional *Durchschnittsentgelt* (national average earnings) and *Beitragsbemessungsgrenze* (annual contribution ceiling) figures from the *Deutsche Rentenversicherung (DRV)*.
- **Automatic Contribution Capping:** Caps annual salary inputs at each year's statutory *Beitragsbemessungsgrenze*.
- **Future Year Projections:** Automatically projects *Durchschnittsentgelt* and contribution ceilings beyond 2027 using a configurable annual wage-growth rate (default `3.0%`).
- **Elternzeit / Kindererziehungszeiten Support:** Adds `~0.0833` pension points per month (`1.0` EP / 12 months) for primary-caregiver child-raising periods on top of any salary points earned that year, respecting the combined annual contribution cap.
- **Zero External Dependencies:** Built exclusively with Python's standard library (`csv`, `pathlib`).

---

## Quick Start

### 1. Prerequisites
- Python **3.10+** (uses standard library only—no `pip install` required).

### 2. Prepare Your `earnings.csv`
Create an `earnings.csv` file in the project root directory with the following columns:

| Column | Required | Description |
| :--- | :---: | :--- |
| `year` | Yes | Calendar year (e.g., `2024`). |
| `bruttoarbeitsentgelt` | Yes | Annual pension-liable gross pay (*RV-Brutto* / *beitragspflichtiges Bruttoarbeitsentgelt*) in EUR from your *Meldebescheinigung zur Sozialversicherung* (or your estimated gross pay for future years). |
| `elternzeit_months` | No | Number of months (`0`–`12`) in that calendar year credited as *Kindererziehungszeit* (up to 36 months per child starting the calendar month after birth). Leave `0` or blank if not applicable. |

#### Example `earnings.csv`
```csv
year,bruttoarbeitsentgelt,elternzeit_months
2022,58000,0
2023,62500,0
2024,65000,0
2025,68000,0
2026,18500,12
2027,73500,12
2028,76000,4
2029,78500,0
2030,81000,0
```
---

### 3. Run the Estimator
Run with default settings (`earnings.csv`, `3.0%` projected wage growth, `€42.52` *Rentenwert*):

```
bash
python pension_estimator.py
```

CLI Options

```
Flag	Short	Default	Description
--csv <path>
	-c	earnings.csv	Path to your input CSV file.
--growth <rate>
	-g	0.03	Assumed annual wage growth rate (decimal) for projecting Durchschnittsentgelt and ceilings beyond 2027. Set to 0.0 if entering future salaries in constant current-year purchasing power.
--rentenwert <eur>
	-r	42.52	Monthly EUR value per pension point (Aktueller Rentenwert, valid from July 1, 2026).
--help
	-h	—	Show all available CLI arguments and defaults.
```

#### Use a custom CSV file path
```
python pension_estimator.py --csv data/my_2026_projection.csv
```
#### Evaluate future salaries in today's purchasing power (0% wage inflation)
```
python pension_estimator.py --growth 0.0
```

#### Combine custom file, growth rate, and Rentenwert
```
python pension_estimator.py -c scenario_b.csv -g 0.025 -r 43.50
```

#### Sample Output
```

Year   |  Input Gross | EZ Mos | Salary EP | Child EP | Total EP | Status
-----------------------------------------------------------------------------
2022   | € 58,000.00 |      0 |    1.3792 |   0.0000 |   1.3792 | Official/Prov.
2023   | € 62,500.00 |      0 |    1.3972 |   0.0000 |   1.3972 | Official/Prov.
2024   | € 65,000.00 |      0 |    1.3805 |   0.0000 |   1.3805 | Official/Prov.
2025   | € 68,000.00 |      0 |    1.3836 |   0.0000 |   1.3836 | Official/Prov.
2026   | € 18,500.00 |     12 |    0.3562 |   1.0000 |   1.3562 | Official/Prov.
2027   | € 73,500.00 |     12 |    1.3751 |   1.0000 |   1.9868 | Official/Prov.
2028   | € 76,000.00 |      4 |    1.3804 |   0.3333 |   1.7137 | Projected*
...
```

### 4. Configuration

You can adjust the baseline assumptions at the top of pension_estimator.py:
• AKTUELLER_RENTENWERT (42.52): Current monthly euro value per pension point (Aktueller Rentenwert, valid from July 1, 2026).
• RV_CONTRIBUTION_RATE (0.186): Combined employer + employee statutory pension contribution rate (18.6%).
• ASSUMED_ANNUAL_WAGE_GROWTH (0.03): Annual growth rate (3.0%) used to project Durchschnittsentgelt and Beitragsbemessungsgrenze for years beyond 2027. Set to 0.0 if entering future salaries in constant current-year purchasing power.


