import requests
#requests is a module used to send requests to HTTP
import pandas as pd
import matplotlib.pyplot as plt
import yfinance as yf
from bs4 import BeautifulSoup
import numpy as np
import time
from datetime import datetime
import io
import os
from flask import Flask, render_template
from dotenv import load_dotenv
import plotly.express as px
import plotly.io as pio
import json
import pickle

load_dotenv()





baseUrl = "https://www.alphavantage.co/query"
apiKeyAlpha = os.getenv("alphaKey")

apiKeyPolygon = os.getenv("polygonKey")
ticker = "VOO"

global tickersToBeEvaluated
tickersToBeEvaluated = pd.DataFrame({
    "ETFs": ["SPY", "VOO", "IVV", "VTI", "QQQ", "VUG", "VEA", "VTV", "IEFA", "BND",  
"AGG", "IWF", "IJH", "IJR", "VIG", "VGT", "VWO", "IEMG", "IWM", "VXUS",  
"VO", "GLD", "XLK", "RSP", "SCHD", "VB", "ITOT", "BNDX", "IWD", "VYM",  
"IVW", "TLT", "EFA", "SPLG", "SCHX", "QUAL", "IBIT", "XLF", "VCIT", "VT",  
"MUB", "SCHF", "IWR", "VV", "IWB", "VEU", "DIA", "IXUS", "QQQM", "XLV"],

    "Expense Ratio": 
[0.09, 0.03, 0.03, 0.03, 0.20, 0.04, 0.06, 0.04, 0.07, 0.03,  
0.03, 0.19, 0.05, 0.06, 0.06, 0.10, 0.08, 0.09, 0.19, 0.08,  
0.04, 0.40, 0.09, 0.20, 0.06, 0.05, 0.03, 0.07, 0.19, 0.06,  
0.18, 0.15, 0.32, 0.02, 0.03, 0.15, 0.12, 0.09, 0.04, 0.07,  
0.05, 0.06, 0.19, 0.04, 0.15, 0.07, 0.16, 0.07, 0.15, 0.09],


    "YTD": 
[0, 0, 0, 0, 0, 0, 0, 0, 0, 0,  
0, 0, 0, 0, 0, 0, 0, 0, 0, 0,  
0, 0, 0, 0, 0, 0, 0, 0, 0, 0,  
0, 0, 0, 0, 0, 0, 0, 0, 0, 0,  
0, 0, 0, 0, 0, 0, 0, 0, 0, 0],


    "Median Return": 
[0, 0, 0, 0, 0, 0, 0, 0, 0, 0,  
0, 0, 0, 0, 0, 0, 0, 0, 0, 0,  
0, 0, 0, 0, 0, 0, 0, 0, 0, 0,  
0, 0, 0, 0, 0, 0, 0, 0, 0, 0,  
0, 0, 0, 0, 0, 0, 0, 0, 0, 0],


    "Average Daily Trading Volume": 
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0,  
0, 0, 0, 0, 0, 0, 0, 0, 0, 0,  
0, 0, 0, 0, 0, 0, 0, 0, 0, 0,  
0, 0, 0, 0, 0, 0, 0, 0, 0, 0,  
0, 0, 0, 0, 0, 0, 0, 0, 0, 0],

    "Tracking Error":
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0,  
0, 0, 0, 0, 0, 0, 0, 0, 0, 0,  
0, 0, 0, 0, 0, 0, 0, 0, 0, 0,  
0, 0, 0, 0, 0, 0, 0, 0, 0, 0,  
0, 0, 0, 0, 0, 0, 0, 0, 0, 0]


})

graphingETFs = pd.DataFrame()

indexETFTicker = "^GSPC"

def trackingErrorEvaluation(etfPanda): 
    try:
        indexData = yf.Ticker(indexETFTicker).history(period="1y")
        indexData["Daily Return"] = indexData["Close"].pct_change() #Calculate the open and close difference in a day
        for etf in etfPanda["ETFs"]: #Iterate through purely the ETFs column of the 
            etfData = yf.Ticker(etf).history(period="1y")

            etfData["Daily Return"] = etfData["Close"].pct_change() #Calculate the open and close difference in a day
            

            #This creates a panda Data Frame with the "ETF Return" and "Index Return" column headers
            combinedData = pd.DataFrame({
                "ETF Return": etfData["Daily Return"],
                "Index Return": indexData["Daily Return"]
            }).dropna()
            

            #since a new unseen column header for the Data Frame was named, it will be added onto the existing panda data frame
            combinedData["Return Difference"] = combinedData["ETF Return"] - combinedData["Index Return"]
            trackingError = ((np.std(combinedData["Return Difference"])) * 100)
            etfPanda["Tracking Error"] = etfPanda["Tracking Error"].astype(float)
            etfPanda.loc[etfPanda["ETFs"] == etf, "Tracking Error"] = trackingError
        print("Done with all the Tracking Error Evaluations")
        return etfPanda
    except Exception as e:
        print(f"Something is wrong pal {e}")

def retrievingStatsPolygon(etfDataFrame, apiKey):
    startDate = datetime(datetime.now().year, 1, 1).strftime("%Y-%m-%d")
    endDate = datetime.now().strftime("%Y-%m-%d")
    for etf in etfDataFrame["ETFs"]:
        url = f"https://api.polygon.io/v2/aggs/ticker/{etf}/range/1/day/{startDate}/{endDate}?adjusted=true&sort=asc&apiKey={apiKey}"

        response = requests.get(url)

        if response.status_code == 200:
            data = response.json()
            results = data.get("results", [])

            df = pd.DataFrame(results)

            df["Date"] = pd.to_datetime(df["t"], unit="ms")
            df.set_index("Date", inplace = True)
            df = df.rename(columns={"o": "open", "h": "high", "l": "low", "c": "close", "v": "volume"})
            

            count = 1
            total = 0
            for volume in df["volume"]:
                count += 1
                total += volume
            
            avgVolumeTraded = int(total/count)
            
            beginningClose = df["close"].iloc[0] 
            finalClose = df["close"].iloc[-1]

            yearToDate = ((finalClose - beginningClose) / beginningClose) * 100

            etfDataFrame["YTD"] = etfDataFrame["YTD"].astype(float)
            etfDataFrame.loc[etfDataFrame["ETFs"] == etf, "YTD"] = yearToDate
            print(f"{etf} year to date successfully calculated and added")

            etfDataFrame["Average Daily Trading Volume"] = etfDataFrame["Average Daily Trading Volume"].astype(int)
            etfDataFrame.loc[etfDataFrame["ETFs"] == etf, "Average Daily Trading Volume"] = avgVolumeTraded
            print(f"{etf} average daily volume traded successfully calculated and added")

        else:
            print(f"Error: {response.status_code} - {response.text}")
        time.sleep(15) #to ensure Im under 5 calls per minute. Should take no more than 15 mins
    return etfDataFrame

def retrievingStatsYahooFinance(tickersDataFrame): 
    # 12/17/24: using yfinance. The calculations are slightly slightly off
    for etf in tickersDataFrame["ETFs"]:
        try:                                                                                                                                                                                                                                                           
            # Fetch 10 years of historical data for the ETF
            moreData = yf.Ticker(etf).history(period="max", actions=True)

            moreData["Year"] = moreData.index.year


            yearlyReturns = []
            groupings = moreData.groupby("Year")
            for year, group in groupings:
                if len(group) > 1:
                    # Extract the initial and final closing prices
                    initialCloseMore = group["Close"].iloc[0]
                    finalCloseMore = group["Close"].iloc[-1]
                    yearlyPercentage = ((finalCloseMore - initialCloseMore) / initialCloseMore)
                    yearlyReturns.append(yearlyPercentage)
            
            if yearlyReturns:
                medianPercentage = round((pd.Series(yearlyReturns).median()) * 100, 2)
            else:
                return None

            # Update the DataFrame with the calculated values
            tickersDataFrame["Median Return"] = tickersDataFrame["Median Return"].astype(float)
            tickersDataFrame.loc[tickersDataFrame["ETFs"] == etf, "Median Return"] = medianPercentage
            
            print(f"{etf} Median Return Calculation complete")
        except Exception as e:
            # Print the error and skip the current ETF
            print(f"Error processing {etf}: {e}")

            
    return tickersDataFrame

def stockAndETFMetricEvaluation(dataFrame):
    dataFrame["Norm Expense Ratio"] = 1 - ((dataFrame["Expense Ratio"] - dataFrame["Expense Ratio"].min()) / (dataFrame["Expense Ratio"].max() - dataFrame["Expense Ratio"].min()))
    dataFrame["Norm YTD"] = (dataFrame["YTD"] - dataFrame["YTD"].min()) / (dataFrame["YTD"].max() - dataFrame["YTD"].min())
    dataFrame["Norm Median Return"] = (dataFrame["Median Return"] - dataFrame["Median Return"].min()) / (dataFrame["Median Return"].max() - dataFrame["Median Return"].min())
    dataFrame["Norm Average Daily Trading Volume"] = (dataFrame["Average Daily Trading Volume"] - dataFrame["Average Daily Trading Volume"].min()) / (dataFrame["Average Daily Trading Volume"].max() - dataFrame["Average Daily Trading Volume"].min())
    dataFrame["Norm Tracking Error"] = 1 - ((dataFrame["Tracking Error"] - dataFrame["Tracking Error"].min()) / (dataFrame["Tracking Error"].max() - dataFrame["Tracking Error"].min()))


    scoringWeights = {
        "normER": .25,
        "normYTD": .15,
        "normMR": .2,
        "normADTV": .05,
        "normTE": .35}


    dataFrame["Overall Score"] = (
        dataFrame["Norm Expense Ratio"] * scoringWeights["normER"] +
        dataFrame["Norm YTD"] * scoringWeights["normYTD"] + 
        dataFrame["Norm Median Return"] * scoringWeights["normMR"] + 
        dataFrame["Norm Average Daily Trading Volume"] * scoringWeights["normADTV"] + 
        dataFrame["Norm Tracking Error"] * scoringWeights["normTE"]
    )

    dataFrame["Rankings"] = dataFrame["Overall Score"].rank(ascending = False)
    return dataFrame.sort_values("Rankings")

def yahooMaxToDateGraph(fiveETFs):
    allETFData = pd.DataFrame()
    for etf in fiveETFs["ETFs"]:
        try:
            data = yf.Ticker(etf).history(period="max", actions=True)
            monthlyData = data.resample("ME ").mean()

            monthlyData["ETFs"] = etf

            allETFData = pd.concat([allETFData, monthlyData])
        except Exception as e:
            print(f"There's an issue with processing {etf}: {e}")

    return allETFData

def yearToDateData(ETFs, apiKey):
    startDate = datetime(datetime.now().year, 1, 1).strftime("%Y-%m-%d")
    endDate = datetime.now().strftime("%Y-%m-%d")
    yearToDateGraphingData = pd.DataFrame()

    for etf in ETFs["ETFs"]:
        url = f"https://api.polygon.io/v2/aggs/ticker/{etf}/range/1/day/{startDate}/{endDate}?adjusted=true&sort=asc&apiKey={apiKey}"

        response = requests.get(url)

        if response.status_code == 200:
            data = response.json()
            results = data.get("results", [])

            df = pd.DataFrame(results)

            df["Date"] = pd.to_datetime(df["t"], unit="ms")
            df.set_index("Date", inplace = True)
            df = df.rename(columns={"o": "open", "h": "high", "l": "low", "c": "close", "v": "volume"})
            
            singleETFGraphingData = df
            singleETFGraphingData["ETFs"] = etf

            yearToDateGraphingData = pd.concat([yearToDateGraphingData, singleETFGraphingData])
        else:
            print(f"Error: {response.status_code} - {response.text}")
        time.sleep(15) #to ensure Im under 5 calls per minute. Should take no more than 15 mins
    
    return yearToDateGraphingData

'''def plotEverything(maxToDateGraphs, yearToDateGraphs, save_dir="/Users/mrafa/.vscode/project/static/plots"):
    
    #check if the save directory exists, if not, create a save directory that defaults to "static/plots"
    if not os.path.exists(save_dir):
        os.makedirs(save_dir)

    for etf in maxToDateGraphs["ETFs"].unique():

        maxData = maxToDateGraphs[maxToDateGraphs["ETFs"] == etf]
        ytdData = yearToDateGraphs[yearToDateGraphs["ETFs"] == etf]

        plt.figure(figsize=(10, 5))
        plt.plot(maxData.index, maxData["Close"], label=f"{etf} Max-To-Date (Monthly Average Closing Prices)")
        plt.title(f"{etf} Maximum To Date Performance")
        plt.xlabel("Date")
        plt.ylabel("Monthly Avg Closing Price")
        plt.legend()
        plt.grid(True)
        plt.tight_layout()

        maxFilePath = os.path.join(save_dir, f"{etf}_max_to_date.png")
        plt.savefig(maxFilePath)
        plt.close()
        print(f"Saved Max to Date graph for {etf} to {maxFilePath}")


        plt.figure(figsize=(10, 5))
        plt.plot(ytdData.index, ytdData["close"], label=f"{etf} Year to Date (Daily Close)")
        plt.title(f"{etf} Year to Date Performance")
        plt.xlabel("Date")
        plt.ylabel("Daily Closing Price")
        plt.legend()
        plt.grid(True)
        plt.tight_layout()

        ytdFilePath = os.path.join(save_dir, f"{etf}_year_to_date.png")
        plt.savefig(ytdFilePath)
        plt.close()
        print(f"Svaed Year to Date Graph for {etf} to {ytdFilePath}")'''

def plotlyGraphing(maxToDateGraphs, yearToDateGraphs):

    maxDataHtml = []
    ytdDateHtml = []

    for etf in maxToDateGraphs["ETFs"].unique():

        maxData = maxToDateGraphs[maxToDateGraphs["ETFs"] == etf]
        ytdData = yearToDateGraphs[yearToDateGraphs["ETFs"] == etf]

        fig = px.line(maxData, x=maxData.index, y="Close", color = 'ETFs', markers=True, title=f"{etf} Max-To-Date Daily Closing Prices")
        fig.update_layout(title_text=f"{etf} Max-To-Date Daily Closing Prices", title_x=0.5)
        htmlString = pio.to_html(fig, include_plotlyjs=True, full_html=False)
        maxDataHtml.append(htmlString)
        print(f"MAX Graph for {etf} Saved")




        figu = px.line(ytdData, x=ytdData.index, y="close", color = 'ETFs', markers=True, title=f"{etf} Year-To-Date Daily Closing Prices")
        figu.update_layout(title_text=f"{etf} Year-To-Date Daily Closing Prices", title_x=0.5)
        htmlString = pio.to_html(figu, include_plotlyjs=True, full_html=False)
        ytdDateHtml.append(htmlString)
        print(f"YTD Graph for {etf} Saved")
    
    return maxDataHtml, ytdDateHtml



if __name__ == "__main__":
    tickersToBeEvaluated = trackingErrorEvaluation(tickersToBeEvaluated)
    tickersToBeEvaluated = retrievingStatsPolygon(tickersToBeEvaluated, apiKeyPolygon) 
    tickersToBeEvaluated = retrievingStatsYahooFinance(tickersToBeEvaluated)
    topFiveEtfs = stockAndETFMetricEvaluation(tickersToBeEvaluated).head(5)
    print(topFiveEtfs)

    tickersToBeEvaluated = tickersToBeEvaluated.round(3)



    graphingYTDETFs = yearToDateData(topFiveEtfs, apiKeyPolygon)
    graphingETFs = yahooMaxToDateGraph(topFiveEtfs)

    graphingETFs.to_pickle("graphingETFs.pkl")
    graphingYTDETFs.to_pickle("graphingYTDETFs.pkl")

    print(graphingETFs)
    print(graphingYTDETFs)






'''

def retrievingStatsAlpha(url, key, etfDataframe): #12/17/24 update: alpha vantage is limited to 25 api calls a day which is the reason for the errors or lack of data. Will try to use polygon io the next day

    for etf in etfDataframe["ETFs"]:
        parameters = {"function": "TIME_SERIES_DAILY",
                  "symbol": etf,
                  "apikey": key,
                  "outputsize": "full"}

        response = requests.get(url, params=parameters)

        if response.status_code == 200:
            data = response.json()
            timeSeries = data.get("Time Series (Daily)", {})

            if timeSeries:
                sortedDates = sorted(timeSeries.keys())

                firstDate = timeSeries.get(sortedDates[0], {})
                lastDate = timeSeries.get(sortedDates[-1], {})

                if "4. close" in firstDate and "4. close" in lastDate:
                    firstClose = float(firstDate["4. close"])
                    lastClose = float(lastDate["4. close"])


                    periodToDateCalc = ((lastClose - firstClose) / firstClose) * 100

                    # Ensure the column is of type float64
                    etfDataframe["Maximum to Date"] = etfDataframe["Maximum to Date"].astype(float)
                    etfDataframe.loc[etfDataframe["ETFs"] == etf, "Maximum to Date"] = periodToDateCalc
                    print(f"{etf} info successfully gotten")
                else:
                    print(f"Missing close data for {etf}. Skipping")
            else:
                print(f"No time series data for {etf}. Skipping")
        else:
            print(f"Failed to get any data for {etf}. HTTP Status: {response.status_code}")

        time.sleep(20)

    return etfDataframe

print(retrievingStatsAlpha(baseUrl, apiKeyAlpha, tickersToBeEvaluated))












    

stockAndETFMetricEvaluation()
       
    




baseUrl = "https://www.alphavantage.co/query"
apiKey = "BMP20L7C8WW53EOW"

#setting up everything in the URL needed to send a request to the HTTP server to get information from ALPHA Vantage
baseParameters = {"function": "TIME_SERIES_DAILY",
                  "symbol": "VOO",
                  "apikey": apiKey,
                  "outputsize": "full"}

#This is where we actually request the information from the following URL and the parameters
response = requests.get(baseUrl, params=baseParameters)

#check status of the response. Response is only successful if the status code = 200
if response.status_code == 200:
    #parse the JSON response into a python dictionary
    data = response.json()

    #convert the python dictionary of the JSON response into a pandas DataFrame (basically a table) so it's easier to manipulate/use
    dailyData = data["Time Series (Daily)"]
    df = pd.DataFrame.from_dict(dailyData, orient="index")
    df.columns = ["Open", "High", "Low", "Close", "Volume"]
    df.index = pd.to_datetime(df.index) #convert index to a pandas datatime object which will make it easier to work with
    df = df.astype(float) #convert data to numbers
    df["Close"].plot(title='VOO Over Time', ylabel ='Price (USD)', figsize=(8,6))
    print(df.head())
else:
    print(f"Error: {response.status_code} - {response.text}")

df.to_csv("testerData.csv", index=True)

plt.show()'''