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
