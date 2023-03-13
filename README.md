# Lubbock Home Values 2023

## Where should I buy in Lubbock?

I built this in early 2023 when I was looking for a home. I'm not originally from Lubbock, so I didn't know which parts of town would keep growing or were the most desirable. I work for a home builder, so I saw plenty of trends for our own communities, but I wanted to look at the whole city using public data.

It was right after COVID. Prices had jumped, rates were up, and nobody really knew where the market was headed. I pulled Zillow's home values, tried forecasting them with an ARIMA model, and put it all on a map by zip code and by neighborhood so I could use my own judgment.

![Maps of Lubbock by zip code and by neighborhood: home value in December 2022, and growth since December 2019](Lubbock%20Heat%20Map.png)

![Maps of the ARIMA forecast by zip code and by neighborhood: one year and five years from December 2022](Forecast%20Map.png)

Looking back at the growth is what changed my mind. Seeing how much some areas had grown made me rethink where I wanted to buy.

The forecast was my best guess. I was still learning what drives home prices, so it only looked at past prices. When I went back and tested it in 2026, it came in low for 2019 through 2022 because it couldn't see the COVID jump coming. The analysis still changed where I bought, and I've been really happy with where I landed.

I made the original maps in Tableau. These are remade in Python from the same 2023 download. Each zip code is the average of its neighborhoods in the data, and gray areas had no data.

## Run it

```
pip install pandas geopandas matplotlib statsmodels
python "Map Data.py"
python "Forecast Map.py"
python "Time Series.py"
```

`Clean Data.py` and `Process Map Data.py` are how I prepared the neighborhood data. They need the raw Zillow spreadsheet and Lubbock subdivision map files, which aren't included here.

## Data

- Home values: Zillow Home Value Index from [Zillow Research](https://www.zillow.com/research/data/)
- Neighborhood boundaries: City of Lubbock GIS
- Zip code boundaries: U.S. Census Bureau
