"""Supporting functions for Alberta Electricity Monthly Sales."""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


def load_sales(filename, segments):
    """Read and inspect the CSV. Return cleaned data and messages.

    Parameters:
        filename: Path to the bundled sales CSV.
        segments: Dictionary mapping menu keys to CSV column prefixes.

    Returns:
        A pair containing the cleaned DataFrame and a status message.
        If the CSV has invalid data, the first item is None.
    """
    data = pd.read_csv(filename)

    # Build the required column names from the segment choices.

    columns = ["year", "month"]
    for segment in segments.values():
        columns.append(segment + "_gwh")
        columns.append(segment + "_customers")

    # Treat values that cannot be read as numbers as missing.
    for column in columns:
        if column not in data.columns:
            return None, f"Missing required column {column}."
        data[column] = pd.to_numeric(data[column], errors="coerce")

    # Keep complete observations and report gaps instead of estimating sales.
    original_count = len(data)
    data = data.dropna(subset=columns)
    if data.empty or not np.isfinite(data[columns].to_numpy()).all():
        return None, "The CSV has no usable observations or contains infinity."
    # Check the dates before converting them to integer labels.
    for column in ["year", "month"]:
        if ((data[column] % 1) != 0).any():
            return None, f"{column} must contain whole numbers."
        data[column] = data[column].astype(int)
    if ((data["month"] < 1) | (data["month"] > 12)).any() or (data["year"] < 1).any():
        return None, "Check year and month values in the CSV."
    if data.duplicated(subset=["year", "month"]).any():
        return None, "Duplicate year and month entries found."

    # Each customer count must be positive for the per-customer calculation.
    for segment in segments.values():
        sales = data[segment + "_gwh"]
        customers = data[segment + "_customers"]
        if (sales < 0).any() or (customers <= 0).any() or ((customers % 1) != 0).any():
            return None, f"Invalid sales or customer counts for {segment}."

    data = data.sort_values(["year", "month"])
    dropped = original_count - len(data)
    return data, f"Loaded {len(data)} monthly rows. Dropped {dropped} incomplete rows."


def ask_choice(prompt, options):
    """Ask for a choice until the entry is valid.

    Parameters:
        prompt: Text shown in the input box.
        options: List of valid entries or dictionary with valid entries as keys.

    Returns:
        The accepted entry as a string.
    """
    choice = input(prompt).strip()
    while choice not in options:
        print("Invalid choice. Enter one of the listed options.")
        choice = input(prompt).strip()
    return choice


def select_sales(data, year, segment):
    """Filter the sales table by year and market segment.

    Parameters:
        data: Cleaned monthly sales DataFrame.
        year: Year to keep, as an integer.
        segment: Column prefix for the selected market segment.

    Returns:
        A DataFrame with month, sales_gwh and customers columns.
    """
    # Give each selection the same column names for analysis and plotting.
    columns = ["month", segment + "_gwh", segment + "_customers"]
    selected = data[data["year"] == year][columns].copy()
    selected.columns = ["month", "sales_gwh", "customers"]
    return selected


def summarize_sales(selected):
    """Calculate sales statistics and customer-weighted sales intensity.

    Parameters:
        selected: DataFrame of months for one year and market segment.

    Returns:
        A dictionary with the count of months, GWh statistics, summed
        customer counts and kWh per customer-month.
    """
    sales = selected["sales_gwh"].to_numpy()
    total_gwh = np.sum(sales)
    # Summing monthly counts yields customer-months. One GWh equals 1,000,000 kWh.
    customer_months = np.sum(selected["customers"].to_numpy())
    return {
        "months": len(sales),
        "sum_gwh": total_gwh,
        "mean_gwh": np.mean(sales),
        "min_gwh": np.min(sales),
        "max_gwh": np.max(sales),
        "customer_months": int(customer_months),
        "kwh_per_customer_month": total_gwh * 1_000_000 / customer_months,
    }


def plot_sales(selected, year, segment):
    """Show a sales line chart and a per-customer sales bar chart.

    Parameters:
        selected: DataFrame of months, sales and customer counts.
        year: Year displayed in the figure title.
        segment: Market segment displayed in the figure title.

    Returns:
        None. Matplotlib displays the figure.
    """
    months = selected["month"].to_numpy()
    sales = selected["sales_gwh"].to_numpy()
    intensity = sales * 1_000_000 / selected["customers"].to_numpy()

    # Leave gaps in the line wherever a month is missing.
    monthly_line = np.full(12, np.nan)
    for index in range(len(months)):
        monthly_line[months[index] - 1] = sales[index]

    # Put both charts on one figure with the same month labels.
    fig, axes = plt.subplots(2, 1, figsize=(9, 7))
    fig.suptitle(f"{segment.title()} electricity distribution sales | {year}")
    axes[0].plot(range(1, 13), monthly_line, color="#175f82", marker="o")
    axes[0].set_title("Monthly electricity sales")
    axes[0].set_ylabel("Sales (GWh)")
    axes[1].bar(months, intensity, color="#21846d")
    axes[1].set_title("Monthly electricity sales per reported customer")
    axes[1].set_ylabel("Sales per customer (kWh)")
    for axis in axes:
        axis.set_xlabel("Month (1 = Jan, 12 = Dec)")
        axis.set_xticks(range(1, 13))
        axis.grid(axis="y", alpha=0.25)
        axis.set_axisbelow(True)
    fig.tight_layout()
    plt.show()


def export_summary(filename, year, segment, summary):
    """Save a one-row CSV with the selected analysis results.

    Parameters:
        filename: Output CSV path.
        year: Selected year as an integer.
        segment: Selected market segment name.
        summary: Dictionary returned by summarize_sales.

    Returns:
        None. The results are saved to the specified file.
    """
    # Put the selection labels and the calculated values in the same row.
    result = {"year": year, "segment": segment}
    for key in summary:
        result[key] = summary[key]
    pd.DataFrame([result]).to_csv(filename, index=False, float_format="%.6f")
