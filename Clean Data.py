# CLEAN DATA
# Clean the raw Zillow data from the Excel file

# Import the necessary libraries
import pandas as pd
import openpyxl as opx # <--- needed to read Excel files

print('Loading raw data from Excel file...')

# Load raw data from Excel file
raw_zillow_df = pd.read_excel('Zillow Home Value Index ZHVI - Raw Data.xlsx')

print('Cleaning the raw data...')

# Filter to only include rows for Lubbock, TX
raw_zillow_df = raw_zillow_df[(raw_zillow_df['City'] == 'Lubbock') & (raw_zillow_df['State'] == 'TX')]

# Determine the columns that contain dates so that they can be rotated to rows
date_rows = (raw_zillow_df.filter(regex='[0-9]{4}-[0-9]{2}-[0-9]{2}').columns).tolist()

# Rotate the dataframe so that all of our date columns are now rows
# This will make it easier to work with the data, especially when we want to filter by date
zillow_df = raw_zillow_df.melt(id_vars=['RegionName', 'State', 'City', 'SizeRank'], value_vars=date_rows, var_name='Date', value_name='Value')

# Rename columns to be more descriptive
zillow_df.rename(columns={'RegionName': 'Community'}, inplace=True)

# Rearrange the columns to be more logical
zillow_df = zillow_df[['State', 'City', 'Community', 'SizeRank', 'Date', 'Value']]

# Remove the rows that have a null value for the Value column
zillow_df = zillow_df[zillow_df['Value'].notnull()]

# Load the community coordinates data from the CSV file
centroid_df = pd.read_csv('Community Coordinates.csv')

# Rename community column to match the Zillow data
centroid_df.rename(columns={'community': 'Community'}, inplace=True)

# Add the lat and long columns to the Zillow data but only for the communities that we have coordinates for
zillow_df = pd.merge(zillow_df, centroid_df, on='Community', how='left')

print('Saving cleaned data to CSV file...')

# Save the cleaned data to a CSV file
zillow_df.to_csv('ZHVI Data.csv', index=False)

print('All done! Here is a sample of the cleaned data:')

print(zillow_df.head(5))
