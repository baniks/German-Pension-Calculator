import argparse
import csv
from pathlib import Path

# Official Deutsche Rentenversicherung (DRV) historical & provisional parameters
# Format: year: {"avg_salary": Durchschnittsentgelt (€), "cap": Beitragsbemessungsgrenze (€)}
DRV_DATA = {
    2015: {"avg_salary": 35363, "cap": 72600},
    2016: {"avg_salary": 36187, "cap": 74400},
    2017: {"avg_salary": 37077, "cap": 76200},
    2018: {"avg_salary": 38212, "cap": 78000},
    2019: {"avg_salary": 39301, "cap": 80400},
    2020: {"avg_salary": 39167, "cap": 82800},
    2021: {"avg_salary": 40463, "cap": 85200},
    2022: {"avg_salary": 42053, "cap": 84600},
    2023: {"avg_salary": 44732, "cap": 87600},
    2024: {"avg_salary": 47085, "cap": 90600},
    2025: {"avg_salary": 49147, "cap": 96600},
    2026: {"avg_salary": 51944, "cap": 101400},  # Provisional
    2027: {"avg_salary": 53452, "cap": 106200},  # Provisional (€8,850/month)
}

# Default constants
BASE_YEAR = 2026
DEFAULT_RENTENWERT = 42.52  # Valid from July 1, 2026
DEFAULT_WAGE_GROWTH = 0.03  # 3.0% annual wage growth beyond 2027 for working years
DEFAULT_PENSION_GROWTH = 0.02  # 2.0% annual Rentenwert adjustment until age 67 (DRV benchmark)
RETIREMENT_AGE = 67
RV_CONTRIBUTION_RATE = 0.186
POINTS_PER_ELTERNZEIT_MONTH = 1.0 / 12.0


def get_drv_parameters(year: int, wage_growth: float) -> tuple[float, float, bool]:
    """Returns (avg_salary, cap, is_projected) for any given year."""
    if year in DRV_DATA:
        return DRV_DATA[year]["avg_salary"], DRV_DATA[year]["cap"], False

    latest_year = max(DRV_DATA.keys())
    if year > latest_year:
        years_ahead = year - latest_year
        growth_factor = (1 + wage_growth) ** years_ahead
        return (
            round(DRV_DATA[latest_year]["avg_salary"] * growth_factor, 2),
            round(DRV_DATA[latest_year]["cap"] * growth_factor, 2),
            True,
        )

    raise ValueError(f"Year {year} is earlier than supported historical data ({min(DRV_DATA.keys())}).")


def load_earnings_from_csv(filepath: Path) -> list[tuple[int, float, int]]:
    """Reads (year, bruttoarbeitsentgelt, elternzeit_months) from CSV."""
    records = []
    with open(filepath, mode="r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            if not row.get("year") or not row.get("bruttoarbeitsentgelt"):
                continue
            year = int(row["year"].strip())
            gross = float(row["bruttoarbeitsentgelt"].strip().replace(",", "."))
            ez_raw = row.get("elternzeit_months", "").strip()
            ez_months = int(ez_raw) if ez_raw else 0

            if not (0 <= ez_months <= 12):
                raise ValueError(f"Invalid elternzeit_months ({ez_months}) in year {year}. Must be 0-12.")

            records.append((year, gross, ez_months))
    return sorted(records, key=lambda x: x[0])


def estimate_pension_from_csv(
    csv_path: Path,
    rentenwert: float = DEFAULT_RENTENWERT,
    wage_growth: float = DEFAULT_WAGE_GROWTH,
    birth_year: int | None = None,
    pension_growth: float = DEFAULT_PENSION_GROWTH,
) -> None:
    records = load_earnings_from_csv(csv_path)

    total_points = 0.0
    total_salary_contributions = 0.0
    total_ez_months = 0
    has_projections = False

    header = (
        f"{'Year':<6} | {'Input Gross':>12} | {'EZ Mos':>6} | {'Salary EP':>9} | "
        f"{'Child EP':>8} | {'Total EP':>8} | {'Status'}"
    )
    print(header)
    print("-" * len(header))

    for year, gross, ez_months in records:
        avg_salary, cap, is_projected = get_drv_parameters(year, wage_growth)
        if is_projected:
            has_projections = True

        capped_gross = min(gross, cap)
        salary_points = round(capped_gross / avg_salary, 4)
        child_points = round(ez_months * POINTS_PER_ELTERNZEIT_MONTH, 4)

        max_annual_points = round(cap / avg_salary, 4)
        combined_year_points = min(round(salary_points + child_points, 4), max_annual_points)
        salary_contribution = round(capped_gross * RV_CONTRIBUTION_RATE, 2)

        total_points += combined_year_points
        total_salary_contributions += salary_contribution
        total_ez_months += ez_months

        status = "Projected*" if is_projected else "Official/Prov."
        print(
            f"{year:<6} | €{gross:>10,.2f} | {ez_months:>6} | {salary_points:>9.4f} | "
            f"{child_points:>8.4f} | {combined_year_points:>8.4f} | {status}"
        )

    monthly_pension_today = total_points * rentenwert

    print("-" * len(header))
    print(f"Total Elternzeit / Child Credits : {total_ez_months} months")
    print(f"Total Accumulated Pension Points : {total_points:.4f} EP (frozen upon leaving Germany)")
    print(f"Direct Salary Contributions Paid : €{total_salary_contributions:,.2f}")
    print(f"Gross Monthly Pension (2026 EUR) : €{monthly_pension_today:,.2f} / month (at €{rentenwert:.2f}/EP)")

    if birth_year is not None:
        retirement_year = birth_year + RETIREMENT_AGE
        years_until_67 = max(0, retirement_year - BASE_YEAR)
        future_rentenwert = rentenwert * ((1 + pension_growth) ** years_until_67)
        monthly_pension_at_67 = total_points * future_rentenwert

        print("-" * len(header))
        print(f"Statutory Retirement Year (67)   : {retirement_year} ({years_until_67} years from {BASE_YEAR})")
        print(
            f"Est. Rentenwert in {retirement_year}          : €{future_rentenwert:,.2f} / EP "
            f"(at {pension_growth * 100:.1f}% annual adjustment)"
        )
        print(f"Est. Gross Monthly Pension at 67 : €{monthly_pension_at_67:,.2f} / month (nominal)")

    if total_ez_months > 36:
        print(
            f"\nNote: You entered {total_ez_months} months of Elternzeit. "
            "DRV grants up to 36 months of Kindererziehungszeit per child (72 months for 2 children, etc.)."
        )

    if has_projections:
        print(
            f"\n*Years after {max(DRV_DATA.keys())} project Durchschnittsentgelt and cap using "
            f"{wage_growth * 100:.1f}% annual wage growth."
        )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Estimate German statutory pension points (Entgeltpunkte) and age-67 payout from a CSV file."
    )
    parser.add_argument(
        "-c", "--csv",
        type=Path,
        default=Path("earnings.csv"),
        help="Path to the input CSV file (default: earnings.csv)",
    )
    parser.add_argument(
        "-b", "--birth-year",
        type=int,
        default=None,
        help="Your birth year (e.g., 1990) to project nominal pension at age 67",
    )
    parser.add_argument(
        "-p", "--pension-growth",
        type=float,
        default=DEFAULT_PENSION_GROWTH,
        help=f"Assumed annual Rentenwert growth rate until age 67 as decimal (default: {DEFAULT_PENSION_GROWTH})",
    )
    parser.add_argument(
        "-g", "--growth",
        type=float,
        default=DEFAULT_WAGE_GROWTH,
        help=f"Assumed annual wage growth rate for working years > 2027 as decimal (default: {DEFAULT_WAGE_GROWTH})",
    )
    parser.add_argument(
        "-r", "--rentenwert",
        type=float,
        default=DEFAULT_RENTENWERT,
        help=f"Base monthly EUR value per pension point in 2026 (default: {DEFAULT_RENTENWERT})",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    if not args.csv.exists():
        print(f"Error: File '{args.csv}' not found.")
        raise SystemExit(1)

    estimate_pension_from_csv(
        csv_path=args.csv,
        rentenwert=args.rentenwert,
        wage_growth=args.growth,
        birth_year=args.birth_year,
        pension_growth=args.pension_growth,
    )
