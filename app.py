import io
import sqlite3
import datetime

import pandas as pd
import plotly.express as px
from flask import Flask, render_template, request
from pandas.api.types import is_numeric_dtype

from regression import describe, fit_regression

app = Flask(__name__)


def init_db():
    with sqlite3.connect("history.db") as db:
        db.execute(
            "CREATE TABLE IF NOT EXISTS history ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "filename TEXT NOT NULL, timestamp TEXT NOT NULL)"
        )


def sort_by_time(data, x, german):
    data = data.copy()
    if not is_numeric_dtype(data[x]):
        data[x] = pd.to_datetime(
            data[x], format="%d.%m.%Y %H:%M" if german else "ISO8601"
        )
    return data.sort_values(x).reset_index(drop=True)


def add_curves(figure, data, x, columns):
    if is_numeric_dtype(data[x]):
        hours, var, lines = data[x], "x", [f"x = {x}"]
    else:
        time = data[x]  # already datetime, see sort_by_time
        hours = (time - time.min()).dt.total_seconds() / 3600
        var = "t"
        lines = [f"t = hours since {time.min():%d.%m.%Y %H:%M}"]

    for column in columns:
        fit = fit_regression(hours, data[column])
        if fit is None:
            lines.append(f"{column}: no fit found")
            continue
        figure.add_scatter(x=data[x], y=fit["y"], mode="lines",line={"color": "black", "width": 1.5}, name=f"fit {column}")
        lines.append(f"{column}: {describe(fit, var)}")
    return lines


def summarize(data, columns):
    return data[columns].agg(["min", "max", "mean", "median"]).round(3).to_html()


@app.route("/", methods=["GET", "POST"])
def index():
    chart = table = error = ""
    stats = []
    summary = ""
    if request.method == "POST":
        try:
            upload = request.files["file"]
            text = upload.read().decode("utf-8-sig")
            # Semicolon files are German style: decimal comma
            german = ";" in text.split("\n")[0]
            data = pd.read_csv(io.StringIO(text), sep=";" if german else ",",
                               decimal="," if german else ".")
            x = data.columns[0]
            data = sort_by_time(data, x, german)
            y = [c for c in data.select_dtypes("number").columns if c != x]
            if not y:
                raise ValueError("No numeric columns to plot.")
            add_history([upload])
            figure = px.line(data, x=x, y=y)
            try:
                stats = add_curves(figure, data, x, y)
            except ValueError as problem:
                error = f"Plotted without regression: {problem}"
            chart = figure.to_html(full_html=False)
            table = data.head(100).to_html(index=False)
            summary = summarize(data, y)
        except ValueError as problem:
            error = str(problem)
    return render_template("index.html", chart=chart, table=table,
                           error=error, stats=stats, summary=summary)


def add_history(files):
    saved = []
    with sqlite3.connect("history.db") as db:
        for file in files:
            if file.filename.endswith(".csv"):
                db.execute(
                    "INSERT INTO history (filename, timestamp) VALUES (?, ?)",
                    (file.filename,
                     datetime.datetime.now().isoformat(sep=" ", timespec="seconds")),
                )
                saved.append(file.filename)
    return saved


@app.route("/history", methods=["GET"])
def show_history():
    with sqlite3.connect("history.db") as db:
        history_entries = db.execute(
            "SELECT filename, timestamp FROM history ORDER BY timestamp DESC"
        ).fetchall()
    return render_template("history.html", history_entries=history_entries)


init_db()

if __name__ == "__main__":
    app.run(port=8000)
