import geopandas as gpd
import matplotlib.pyplot as plt
import pandas as pd
from shapely.geometry import box
from statsmodels.tsa.arima.model import ARIMA

print('Loading data...')

data_df = pd.read_csv('ZHVI Data.csv', parse_dates=['Date'])
results = []

for community in data_df['Community'].unique():
    values = data_df[data_df['Community'] == community].set_index('Date')['Value'].asfreq('ME')
    forecast = ARIMA(values, order=(1, 1, 1)).fit().forecast(60)
    results.append({
        'Community': community,
        '1 Year': (forecast.iloc[11] / values.iloc[-1] - 1) * 100,
        '5 Years': (forecast.iloc[59] / values.iloc[-1] - 1) * 100,
    })

community_df = pd.DataFrame(results).set_index('Community')

shapes_df = gpd.read_file('Lubbock Neighborhoods.geojson').to_crs('EPSG:32614')
map_df = gpd.read_file('Lubbock Zip Shapes.geojson').to_crs('EPSG:32614')

overlap_df = gpd.overlay(shapes_df, map_df, how='intersection')
overlap_df['Area'] = overlap_df.area
overlap_df = overlap_df.sort_values('Area').drop_duplicates('Community', keep='last')

zip_df = overlap_df.merge(community_df, left_on='Community', right_index=True).groupby('ZCTA5')[['1 Year', '5 Years']].mean()
print(zip_df.round(1).to_string())

map_df = map_df.merge(zip_df, left_on='ZCTA5', right_index=True, how='left')
map_df = map_df.clip(box(213000, 3704000, 245000, 3728000))
shapes_df = shapes_df.merge(community_df, left_on='Community', right_index=True)
left, bottom, right, top = map_df.total_bounds

maps = [
    ('1 Year', 'ARIMA forecast, 1 year from December 2022', '{:+.1f}%'),
    ('5 Years', 'ARIMA forecast, 5 years from December 2022', '{:+.1f}%'),
]

fig, axes = plt.subplots(2, 2, figsize=(19, 15))

for ax, (column, title, label) in zip(axes[0], maps):
    map_df.plot(column=column, cmap='YlOrRd', edgecolor='white', linewidth=1.5, ax=ax, missing_kwds={'color': '#dddddd'})
    dark = map_df[column].min() + (map_df[column].max() - map_df[column].min()) * 0.6

    for _, row in map_df.iterrows():
        point = row.geometry.representative_point()
        text = row['ZCTA5']
        color = 'black'
        if pd.notna(row[column]):
            text += '\n' + label.format(row[column])
            color = 'white' if row[column] > dark else 'black'
        ax.text(point.x, point.y, text, ha='center', va='center', fontsize=8.5, color=color)

    ax.set_title(title + '\nBy zip code', fontsize=14)
    ax.axis('off')

for ax, (column, title, label) in zip(axes[1], maps):
    map_df.plot(color='#e6e6e6', edgecolor='white', linewidth=1.5, ax=ax)
    shapes_df.plot(column=column, cmap='YlOrRd', edgecolor='white', linewidth=0.6, ax=ax, legend=True, legend_kwds={'shrink': 0.5, 'format': lambda value, _, label=label: label.format(value)})
    map_df.boundary.plot(ax=ax, color='#555555', linewidth=0.7)
    ax.set_xlim(left, right)
    ax.set_ylim(bottom, top)
    ax.set_title(title + '\nBy neighborhood', fontsize=14)
    ax.axis('off')

plt.tight_layout()
plt.savefig('Forecast Map.png', dpi=130, bbox_inches='tight')
plt.show()

print('Script complete!')
