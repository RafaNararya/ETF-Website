from flask import Flask, render_template, request
import os
import sqlite3
import requests
from APIStarter import plotlyGraphing
import json
import pandas as pd

app = Flask(__name__)

'''@app.route('/')
def index():
    plotDir = os.path.join(app.root_path, "static", "plots")

    # Get all the PNG filenames in the static/plots folder
    plot_files = [f"{fileName}" for fileName in os.listdir(plotDir) if fileName.endswith(".png")]
    print(plot_files)
    # Render the HTML and pass the plot filenames
    return render_template("index.html", plots=plot_files)'''

graphingETFs = pd.read_pickle("graphingETFs.pkl")
graphingYTDETFs = pd.read_pickle("graphingYTDETFs.pkl")


@app.route('/')
def index():
    sqliteConnector = sqlite3.connect("sqlAPIStarter.db")
    finalCursor = sqliteConnector.cursor()

    finalCursor.execute("SELECT ETFs FROM Etfs WHERE Rankings <= 5 ORDER BY Rankings")
    justNames = finalCursor.fetchall()
    
    justNames = [row[0] for row in justNames]

    sqliteConnector.close()

    maxGraphs, yearGraphs = plotlyGraphing(graphingETFs, graphingYTDETFs)

    return render_template("index.html", max_Graphs = maxGraphs, year_Graphs = yearGraphs, ETFNames = justNames)


@app.route('/top5etfs')
def statsAndCalc():
    editing = sqlite3.connect("sqlAPIStarter.db")
    cursor = editing.cursor()

    cursor.execute("SELECT * FROM Etfs WHERE Rankings <= 5 ORDER BY Rankings")

    topFiveResults = cursor.fetchall()

    editing.close()

    print(topFiveResults)

    return render_template('top5etfs.html', fiveETFs=topFiveResults)

@app.route('/allETFs')
def allOfIt():
    editingTwo = sqlite3.connect("sqlAPIStarter.db")
    cursorTwo = editingTwo.cursor()

    cursorTwo.execute("SELECT * FROM Etfs ORDER BY Rankings")

    allResults = cursorTwo.fetchall()

    editingTwo.close()

    print(allResults)

    return render_template('alletfs.html', everything=allResults)
 
@app.route('/simulate', methods=['GET', 'POST'])
def calculation():
    justETF = sqlite3.connect("sqlAPIStarter.db")
    cursorThree = justETF.cursor()

    cursorThree.execute("SELECT ETFs FROM Etfs")
    justETFResults = cursorThree.fetchall()

    print(justETFResults)
    
    moneyReturn=0

    if request.method == "POST":
        etf = request.form.get("etfs")
        money = float(request.form.get("initialInvestment"))
        years = float(request.form.get("yearsInvestment"))

        cursorThree.execute("SELECT [Median Return] FROM Etfs WHERE ETFs = ?", (etf,))
        medianReturn = cursorThree.fetchall()

        medianReturnReal = medianReturn[0][0]

        moneyReturn = round(((money * (1 + (medianReturnReal/100)) ** years) - money), 2)
    else:
        moneyReturn = 0

    justETF.close()
    
    return render_template('calculator.html', ETFs=justETFResults, moneyMax = moneyReturn)


if __name__ == "__main__":
    app.run(debug=True)