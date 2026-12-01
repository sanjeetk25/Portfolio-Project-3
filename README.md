# Alberta Electricity Sales Data Analysis Program

This Python project analyzes Alberta electricity distribution sales and customer counts from 2012 to 2016. The dataset contains 60 months of data from the [Alberta Utilities Commission’s Monthly Sales History reports](https://www.auc.ab.ca/annual-electricity-data/).

## How to run it in GitHub Codespaces

1. Open the repository in Codespaces.
2. In the Codespace terminal, install the packages:

   ```bash
   python -m pip install pandas numpy matplotlib ipykernel
   ```

3. Open `Portfolio Project 3.ipynb` and select a Python kernel from the Codespace.
4. Click **Run All**. When the notebook asks for a menu number, enter **1** to load the data.

## Menu options

| Option | What it does |
| --- | --- |
| 1 | Load the electricity sales CSV. |
| 2 | Show how many months of data are available for each year. |
| 3 | Choose a year and a market segment, then calculate total, average, minimum, and maximum monthly sales. |
| 4 | Show a line chart of monthly sales and a scatter plot of monthly sales per customer. |
| 5 | Export the current results to a CSV file. |
| 6 | Exit the program. |

For a quick demo, choose **1** to load the data, then **3** to analyze **2012 Residential**. Choose **4** to see the charts or **5** to export the results.

## Sales per customer

The program also calculates **kWh per customer-month**. It converts the selected electricity sales from GWh to kWh, then divides by the sum of the monthly customer counts. This helps compare sales across market segments with different numbers of customers.

## Project files

- `PP3 - AUC Electricity Sales Data Analysis.ipynb` starts the program and contains the interactive menu.
- `electricity_tools.py` contains the functions for loading data, calculating results, plotting, and exporting.
- `auc_monthly_sales.csv` contains the monthly sales and customer counts used by the notebook.