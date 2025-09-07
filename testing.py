import pandas as pd
import plotly.express as px

# Fake sample data
data = {
    "Date": pd.date_range(start="2024-01-01", periods=10, freq="D"),
    "Close": [100, 102, 104, 101, 105, 107, 106, 108, 110, 111],
    "ETFs": ["TEST_ETF"] * 10
}

df = pd.DataFrame(data)
df.set_index("Date", inplace=True)

fig = px.line(
    df,
    x=df.index,
    y="Close",
    color="ETFs",
    markers=True,
    title="SPY Daily Closing Prices"
)

fig.update_layout(title_text='SPY Daily Closing Prices', title_x=0.5)

fig.show()
