"""Read, analyze, plot, and export Alberta electricity sales."""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


def load_sales(filename, segments):
    """Read and check the prepared CSV.

    Parameters:
        filename: Name of the input CSV.
        segments: Dictionary of menu keys and segment names.

    Returns:
        The data table and a message. If a check fails, the table is None.
    """
    data = pd.read_csv(filename)

    # Check the columns we use in the menu and calculations.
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

    # Each year and month should appear once in the input.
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

    # Customer counts must be positive because we divide by them.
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
    """Ask for input until the user enters a valid choice.

    Parameters:
        prompt: Text to display before the user types.
        options: List of choices or dictionary with choices as keys.

    Returns:
        The user's valid choice as a string.
    """
    choice = input(prompt).strip()
    while choice not in options:
        print("\nInvalid choice. Enter one of the listed options.")
        choice = input(prompt).strip()
    return choice


def select_sales(data, year, segment):
    """Collect the months, sales, and customer counts for a selection.

    Parameters:
        data: Table read from the monthly sales CSV.
        year: Year selected by the user.
        segment: Market segment selected by the user.

    Returns:
        A dictionary containing three lists in month order.
    """
    years = np.array(data["year"])
    months = np.array(data["month"])
    sales = np.array(data[segment + "_gwh"])
    customers = np.array(data[segment + "_customers"])

    # Use the month number as a dictionary key, like the menu numbers.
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
    """Calculate statistics and sales per customer-month.

    Parameters:
        selected: Dictionary containing selected months, sales, and counts.

    Returns:
        A dictionary containing the calculated results.
    """
    sales = np.array(selected["sales_gwh"])
    customers = np.array(selected["customers"])
    total_gwh = np.sum(sales)
    customer_months = np.sum(customers)

    # Convert GWh to kWh and divide by the sum of monthly customer counts.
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
    """Show a line plot of sales and a scatter plot of sales per customer.

    Parameters:
        selected: Dictionary containing selected months, sales, and counts.
        year: Year selected by the user.
        segment: Market segment selected by the user.

    Returns:
        None. Displays both plots in one figure.
    """
    months = selected["month"]
    sales = np.array(selected["sales_gwh"])
    customers = np.array(selected["customers"])

    # Calculate a separate per-customer value for each month.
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
    """Save the current results in a one-row CSV.

    Parameters:
        filename: Name of the output CSV.
        year: Year selected by the user.
        segment: Market segment selected by the user.
        summary: Dictionary of calculated results.

    Returns:
        None. Writes the result to the given file.
    """
    result = {"year": year, "segment": segment}
    for key in summary:
        result[key] = summary[key]

    # Put the one result dictionary inside a list to make one table row.
    table = pd.DataFrame([result])
    table.to_csv(filename, index=False)
