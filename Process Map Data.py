import geopandas as gpd

print('Loading shapefile data from shape-data folder...')

# Load shapefile data from shape-data folder
raw_shapefile_df = gpd.read_file('shape-data/Subdivision.shp')

# Show the first 5 rows of the data
print(raw_shapefile_df.head(5))

print('Converting the shapefile data...')

# Convert the CRS to WGS84
shapefile_df = raw_shapefile_df.to_crs('EPSG:4326')

print('Cleaning the shapefile data...')

# Rename columns to be more descriptive
shapefile_df.rename(columns={'NAME': 'community'}, inplace=True)

# Calculate the centroid for each polygon
# This refers to the "center of mass" for each shape
shapefile_df['centroid'] = shapefile_df.centroid

# Create a lat and long column for each centroid
shapefile_df['lat'] = shapefile_df['centroid'].apply(lambda x: x.y)
shapefile_df['long'] = shapefile_df['centroid'].apply(lambda x: x.x)

# Order the rows by community name
shapefile_df = shapefile_df.sort_values(by='community')

# Filter to only include the columns we need
centroid_df = shapefile_df[['community', 'lat', 'long']]

print('Saving the coordinates to a CSV file...')

# Save the coordinates to a CSV file
centroid_df.to_csv('Community Coordinates.csv', index=False)

print('All done! Here is a sample of the coordinates data:')
print(centroid_df.head(5))
