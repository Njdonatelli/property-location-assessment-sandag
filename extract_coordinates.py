import pandas as pd
import re

# Read the CSV file
df = pd.read_csv('260209_SANDAG_CIBRS_Group_A_Public_Crime_Data_Tracts.csv')

# Function to extract coordinates from POINT format
def extract_coordinates(point_str):
    """
    Extract longitude and latitude from POINT format string
    Example: "POINT (-117.11185052933482 33.117972326748024)"
    Returns: (latitude, longitude)
    """
    if pd.isna(point_str) or point_str == '':
        return None, None
    
    # Extract numbers from POINT string
    match = re.search(r'POINT\s*\(([^\)]+)\)', str(point_str))
    if match:
        coords = match.group(1).split()
        if len(coords) == 2:
            longitude = float(coords[0])
            latitude = float(coords[1])
            return latitude, longitude
    
    return None, None

# Function to extract coordinates with fallback to ZIP centroid
def extract_coordinates_with_fallback(row):
    """
    Extract coordinates from 'location' column, falling back to 'ZIP_Centroid' if location is null
    Returns: (latitude, longitude, source)
    """
    # Try location first
    lat, lon = extract_coordinates(row.get('location'))
    if lat is not None and lon is not None:
        return pd.Series([lat, lon, 'location'])
    
    # Fallback to ZIP_Centroid if available
    if 'ZIP_Centroid' in row.index:
        lat, lon = extract_coordinates(row['ZIP_Centroid'])
        if lat is not None and lon is not None:
            return pd.Series([lat, lon, 'ZIP_Centroid'])
    
    return pd.Series([None, None, None])

# Extract coordinates from 'location' column with ZIP_Centroid fallback
if 'location' in df.columns:
    print("Extracting coordinates from 'location' column with ZIP_Centroid fallback...")
    df[['Latitude', 'Longitude', 'Coordinate_Source']] = df.apply(
        extract_coordinates_with_fallback, axis=1
    )
    
    # Display summary
    print(f"\nTotal rows: {len(df)}")
    print(f"Rows with coordinates: {df['Latitude'].notna().sum()}")
    print(f"Rows without coordinates: {df['Latitude'].isna().sum()}")
    
    if 'Coordinate_Source' in df.columns:
        print(f"\nCoordinate sources:")
        print(df['Coordinate_Source'].value_counts())
    
    # Show sample data
    print("\nSample extracted coordinates:")
    print(df[['location', 'ZIP_Centroid', 'Latitude', 'Longitude', 'Coordinate_Source']].head(10))
    
    # Save the updated CSV
    output_file = '260209_SANDAG_CIBRS_Group_A_Public_Crime_Data_Tracts_with_coords.csv'
    df.to_csv(output_file, index=False)
    print(f"\nData saved to: {output_file}")
    
else:
    print("Error: 'location' column not found in the CSV file.")
    print(f"Available columns: {df.columns.tolist()}")
