import pandas as pd
import matplotlib.pyplot as plt
import statsmodels.api as sm
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf
import numpy as np

# Load the cleaned data from the CSV file
df = pd.read_csv('ZHVI Data.csv')

# Convert the Date column to a datetime object and set it as the index
df['Date'] = pd.to_datetime(df['Date'])
df.set_index('Date', inplace=True)

# Show the first 5 rows of the data
print(df.head(5))

# Plot each community's ZHVI over time
for community in df['Community'].unique():
    community_df = df[df['Community'] == community]
    plt.plot(community_df['Value'], label=community)

# Show the plot of all communities
plt.show()

# Determine the top 10 communities which experienced the largest increase in ZHVI
max_increase = 0
max_community = ''
for community in df['Community'].unique():
    community_df = df[df['Community'] == community]
    increase = community_df['Value'].iloc[-1] - community_df['Value'].iloc[0]
    if increase > max_increase:
        max_increase = increase
        max_community = community

print('The community with the largest increase in ZHVI is ' + max_community + ' with an increase of ' + str(max_increase))

# Determine the community which experienced the largest decrease in ZHVI
max_decrease = 0
max_community = ''
for community in df['Community'].unique():
    community_df = df[df['Community'] == community]
    decrease = community_df['Value'].iloc[0] - community_df['Value'].iloc[-1]
    if decrease > max_decrease:
        max_decrease = decrease
        max_community = community
        
print('The community with the largest decrease in ZHVI is ' + max_community + ' with a decrease of ' + str(max_decrease))

# Determine the community which experience the largest variance in ZHVI
max_variance = 0
max_community = ''
for community in df['Community'].unique():
    community_df = df[df['Community'] == community]
    variance = community_df['Value'].var()
    if variance > max_variance:
        max_variance = variance
        max_community = community
        
print('The community with the largest variance in ZHVI is ' + max_community + ' with a variance of ' + str(max_variance))

results = []
for community in df['Community'].unique():
    values = df[df['Community'] == community]['Value'].asfreq('ME')
    train = values[values.index < '2019-01-01']
    test = values[values.index >= '2019-01-01']

    if len(train) < 24:
        print('Skipping ' + community + ', not enough history')
        continue

    model_fit = ARIMA(train, order=(1, 1, 1)).fit()
    forecast = model_fit.forecast(len(test))

    results.append({
        'Community': community,
        'Last Known Value': train.iloc[-1],
        'Forecast Value': forecast.iloc[-1],
        'Actual Value': test.iloc[-1],
    })

results_df = pd.DataFrame(results)
results_df['Forecast Growth %'] = (results_df['Forecast Value'] / results_df['Last Known Value'] - 1) * 100
results_df['Actual Growth %'] = (results_df['Actual Value'] / results_df['Last Known Value'] - 1) * 100
results_df['Error %'] = (results_df['Forecast Value'] / results_df['Actual Value'] - 1) * 100
results_df = results_df.sort_values(by='Actual Growth %', ascending=False)

print(results_df.round(1).to_string(index=False))
print('Median forecast error: ' + str(round(results_df['Error %'].abs().median(), 1)) + '%')

results_df.round(1).to_csv('Forecast Results.csv', index=False)

results_df.sort_values(by='Actual Growth %').plot.barh(x='Community', y=['Forecast Growth %', 'Actual Growth %'], figsize=(10, 12))
plt.xlabel('Growth from December 2018 to December 2022 (%)')
plt.tight_layout()
plt.savefig('Forecast Results.png')
plt.show()
