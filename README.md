# CSV Explorer

CSV Explorer is a small web app for quickly exploring tabular data. 
Choose a CSV file, and the app immediately turns it into an interactive line plot and a table, so you can understand data without writing any code. 
The first column is used as the X axis, and every other numeric column is plotted as its own line. 
Below the plot, a table shows the first 100 rows of the file.

This Idea came to my mind, as I need a data analisys tool in two weeks for a research project, 
so this also benefits me personaly!

AI assistance: assistance by Claude (Anthropic).

[YouTube demo](https://youtu.be/OhwhEESnvQE)

## Features

- **Graphical analysis:** interactive line plots of the uploaded data, built with Plotly.
- **Data table:** a table of the datapoints from your file, shown next to the plot.
- **Regression:** fits a regression to the data and shows the resulting graph, the fitted function, and the R² value so you can judge how well the model matches.
- **History:** every analysis is stored in a local SQLite database (sqlite3), so you can look at earlier files and results again.

## What I learned

- Applying math in Python, especially for the regression and R² calculation.
- Working with the libraries Plotly, NumPy and pandas.
- Many new CSS features for building the layout and styling.

## Run it

1. Install the dependencies: `pip install -r requirements.txt`
2. Start the app: `python app.py`
3. Open http://127.0.0.1:8000 in your browser.
