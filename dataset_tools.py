"""Read, analyze, plot, and export Alberta electricity sales."""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


def load_sales(filename, segments):
    """Read the CSV using the sector names. Return the data and a status message."""
    data = pd.read_csv(filename)

    # Check for missing columns and values
    required_columns = ["year", "month"]
    for key in segments:
        segment = segments[key]
        required_columns.append(segment + "_gwh")
        required_columns.append(segment + "_customers")

    for column in required_columns:
        if column not in data.columns:
            return None, f"The CSV is missing {column}."
        if data[column].isnull().sum() > 0:
            return None, f"The CSV has missing values in {column}."

    if len(data) == 0:
        return None, "The CSV has no monthly rows."

    # Check for duplicate months
    years = np.array(data["year"])
    months = np.array(data["month"])
    seen_months = {}
    for index in range(len(years)):
        month = months[index]
        if month not in range(1, 13):
            return None, "Month numbers must be from 1 to 12."
        month_key = f"{years[index]}-{month}"
        if month_key in seen_months:
            return None, f"The CSV repeats month {month_key}."
        seen_months[month_key] = True

    # Check sales and customer counts
    for key in segments:
        segment = segments[key]
        for count in data[segment + "_customers"]:
            if count <= 0:
                return None, f"Customer counts must be positive for {segment}."
        for sales in data[segment + "_gwh"]:
            if sales < 0:
                return None, f"Sales must be zero or positive for {segment}."

    return data, f"Loaded electricity sales data for {len(data)} months."


def ask_choice(prompt, options):
    """Show the prompt until the user picks a valid option. Return their choice."""
    choice = input(prompt).strip()
    while choice not in options:
        print("Invalid choice. Enter one of the listed options.")
        choice = input(prompt).strip()
    return choice


def select_sales(data, year, segment):
    """Return the months, sales, and customer counts for the chosen year and segment."""
    years = np.array(data["year"])
    months = np.array(data["month"])
    sales = np.array(data[segment + "_gwh"])
    customers = np.array(data[segment + "_customers"])

    # Save sales and customer counts by month
    sales_by_month = {}
    customers_by_month = {}
    for index in range(len(years)):
        if years[index] == year:
            month = months[index]
            sales_by_month[month] = sales[index]
            customers_by_month[month] = customers[index]

    selected = {"month": [], "sales_gwh": [], "customers": []}
    for month in range(1, 13):
        if month in sales_by_month:
            selected["month"].append(month)
            selected["sales_gwh"].append(sales_by_month[month])
            selected["customers"].append(customers_by_month[month])

    return selected


def summarize_sales(selected):
    """Use the selected data to calculate and return sales stats and sales per customer-month."""
    sales = np.array(selected["sales_gwh"])
    customers = np.array(selected["customers"])
    total_gwh = np.sum(sales)
    customer_months = np.sum(customers)

    # Convert GWh to kWh before dividing
    intensity = total_gwh * 1000000 / customer_months
    return {
        "months": len(sales),
        "sum_gwh": total_gwh,
        "mean_gwh": np.mean(sales),
        "min_gwh": np.min(sales),
        "max_gwh": np.max(sales),
        "customer_months": int(customer_months),
        "kwh_per_customer_month": intensity,
    }


def plot_sales(selected, year, segment):
    """Show both charts for the selected data, year, and segment. Return nothing."""
    months = selected["month"]
    sales = np.array(selected["sales_gwh"])
    customers = np.array(selected["customers"])

    # Find the kWh per customer for each month
    monthly_intensity = sales * 1000000 / customers

    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    axes[0].plot(months, sales, color="blue")
    axes[0].set_title(f"{segment} sales in {year}")
    axes[0].set_xlabel("Month (1 = Jan, 12 = Dec)")
    axes[0].set_ylabel("Sales (GWh)")
    axes[0].grid()

    axes[1].scatter(months, monthly_intensity, color="green")
    axes[1].set_title(f"{segment} sales per customer in {year}")
    axes[1].set_xlabel("Month (1 = Jan, 12 = Dec)")
    axes[1].set_ylabel("Sales per customer (kWh)")
    axes[1].grid()
    plt.show()


def export_summary(filename, year, segment, summary):
    """Save the year, segment, and results to the given CSV file. Return nothing."""
    result = {"year": year, "segment": segment}
    for key in summary:
        result[key] = summary[key]

    # Save the results in one CSV row
    table = pd.DataFrame([result])
    table.to_csv(filename, index=False)
