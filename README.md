# CSV Explorer

CSV Explorer is a small web app for quickly exploring tabular data.
Choose a CSV file, and the app immediately turns it into an interactive line plot and a table, so you can understand your data without writing any code.
The first column is used as the X axis, and every other numeric column is plotted as its own line.
Below the plot, a table shows the first 100 rows of the file.

This idea came to my mind because I need a data analysis tool in two weeks for a research project, so this also benefits me personally.

AI assistance: assistance by Claude (Anthropic).

[YouTube demo](https://youtu.be/OhwhEESnvQE)

## Why this project?

Spreadsheet programs can plot data, but every new dataset means clicking through the same menus again. Writing a fresh plotting script each time is just as repetitive.
I wanted one tool where I only pick a file and immediately see the shape of my data, as a first impression of trends, and a fitted curve with a quality measure.
The goal is not to replace a full statistics package, but to get from raw CSV files to a first insight in just a few seconds.

## How it works

1. Start the app and open localhost:800 it in your browser.
2. Choose a CSV file to upload
3. The file is read with pandas. The first column becomes the X axis.
4. Every other numeric column is drawn as its own line in an interactive Plotly chart. Columns that are not numeric are not plotted.
5. A table below the chart shows the first 100 rows, so you can compare the picture with the actual numbers.
6. A regression is calculated and shown as a graph together with its function and its R² value.
7. The analysis is saved to a local history, so you can come back to it later.

## Expected CSV format

- The first column contains the X values, for example time, distance or an index.
- The remaining columns contain the measurements you want to see as lines.
- Columns with text are ignored for the plot.

If a plot looks wrong, make sure to check first, that the X column really is the first column of your file.

## Features

- **Graphical analysis:** interactive line plots built with Plotly. You can hover over points to read values, zoom into a region, and hide single lines through the legend.
- **Data table:** a table with the first 100 rows of the file, shown next to the plot.
- **Regression:** the app fits a regression to the data and shows the resulting graph, the fitted function, and the R² value.
- **History:** every analysis is stored in a local SQLite database (sqlite3), so earlier files and results can be looked at again without uploading anything twice.

## A note on the regression and R²

R² describes how much of the variation in the data is explained by the fitted function. A value close to 1 means the curve follows the data closely; a value close to 0 means it explains very little. A high R² does not prove that the chosen model is the right one. Always compare the fitted curve with the data in the plot, especially when the data contains outliers or only a few points, as the function tends to be less acurate with less datapoints.

## Technologies / Stack

- **Python** for the application logic and the math
- **pandas** for reading and handling the CSV data
- **NumPy** for numerical calculations such as the regression
- **Plotly** for interactive charts
- **sqlite3** for the local history database
- **HTML and CSS** for the user interface

## What I learned

- Applying math in Python, especially for the regression and the R² calculation.
- Working with the libraries Plotly, NumPy and pandas, and understanding how data transfers between them.
- Many new CSS features for building the layout and styling the interface (I knew like nothing about it before)
- Storing and reading data with SQLite instead of keeping everything in memory.
- How important it is to test with messy, real-world CSV files and not only with clean example data (I generated this with claude)

## Installation and usage

1. Install the dependencies: `pip install -r requirements.txt`
2. Start the app: `python app.py`
3. Open http://127.0.0.1:8000 in your browser.

I recommend using a virtual environment so the packages do not mix with other projects(its a pre stting in vsc btw):

    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    python app.py

**Troubleshooting:** the very first start can take a while, because importing pandas and NumPy for the first time may be slow, for example while a virus scanner checks the freshly installed files. If it seems stuck, wait a minute or two before cancelling.

## Limitations

- The table shows only the first 100 rows, even if the file is larger, though feel free to clone and rewrite this!
- Only numeric columns are plotted.
- The regression is a statistical fit, not proof of a real relationship, but still good enough for my case.
- The app is meant to run locally on your own computer, not as a public website.

## Credits

Built as a personal project, AI assistance by Claude (Anthropic).

