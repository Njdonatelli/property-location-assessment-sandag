import pandas as pd
import re

# File paths
INPUT_FILE = '260207_properties_mapped/260207_Crime-Map_Geocoded.csv'
OUTPUT_FILE = '260207_properties_mapped/260207_Crime-Map_Geocoded_Categorized.csv'

# Define regex patterns for each threat scenario
AT_HOME_PATTERNS = [
    r'ARSON',
    r'BURGLARY',
    r'HOME\s+INVASION',
    r'ROBBERY',
    r'THREATENING|THREATS|THREATEN',
    r'CHILD\s+ABUSE|CHILD\s+CRUELTY|WILLFUL\s+CRUELTY\s+TO\s+CHILD|LEWD.*CHILD|LASCIVIOUS.*CHILD',
    r'CHILD\s+ENDANGERMENT',
    r'ELDER\s+ABUSE',
    r'DOMESTIC.*VIOLENCE|BATTERY.*SPOUSE',
    r'RAPE|SEXUAL.*ASSAULT|SEX.*ABUSE|SEX.*OFFENSE',
    r'KIDNAPPING|ABDUCTION|UNLAWFUL\s+IMPRISONMENT',
    r'MURDER|HOMICIDE|MANSLAUGHTER|ATTEMPTED\s+MURDER',
    r'ASSAULT\s+W.*DEADLY|ADW|DEADLY\s+WEAPON',
    r'BREAKING.*ENTERING|BREAK.*ENTER',
    r'PEEPING|VOYEURISM',
    r'FIRE.*STRUCTURE|STRUCTURE.*FIRE|FIRE\s+OF.*STRUCTURE',
    r'ASSAULT|BATTERY',
    r'INFLICT.*INJ.*CHILD',
]

WHILE_DRIVING_PATTERNS = [
    r'CARJACKING',
    r'HIT\s+AND\s+RUN|HIT\s+RUN',
    r'DUI|DRIVING\s+UNDER|UNDER\s+INFLUENCE',
    r'ROAD\s+RAGE|AGGRESSIVE\s+DRIVING',
    r'RECKLESS\s+DRIVING|RECKLESS\s+EVADING',
    r'VEHICULAR\s+ASSAULT|VEHICLE.*ASSAULT',
    r'AUTO\s+THEFT|CAR\s+THEFT|VEHICLE\s+THEFT',
    r'STOLEN\s+VEHICLE',
]

WHILE_WALKING_PATTERNS = [
    r'ASSAULT\s+W.*DEADLY|ADW|DEADLY\s+WEAPON',
    r'ROBBERY|MUGGING',
    r'ASSAULT.*PERSON|PERSON.*ASSAULT|SIMPLE\s+BATTERY|BATTERY\s+ON\s+PERSON|BATTERY',
    r'AGGRAVATED\s+ASSAULT|FELONY\s+ASSAULT',
    r'SEXUAL\s+ASSAULT|RAPE|MOLESTATION|LEWD.*CHILD',
    r'KIDNAPPING|ABDUCTION|UNLAWFUL\s+IMPRISONMENT|CHILD\s+ABDUCTION',
    r'STALKING|HARASSMENT|THREATENING|THREATS|THREATEN',
    r'THEFT|PURSE.*SNATCH|PICKPOCKET',
    r'ASSAULT',
]

def categorize_crime(description):
    """Categorize a crime based on applicable threat scenarios."""
    if pd.isna(description):
        return ''
    
    description_upper = str(description).upper().strip()
    categories = []
    
    # Check At Home patterns
    for pattern in AT_HOME_PATTERNS:
        if re.search(pattern, description_upper, re.IGNORECASE):
            categories.append('At Home')
            break
    
    # Check While Driving patterns
    for pattern in WHILE_DRIVING_PATTERNS:
        if re.search(pattern, description_upper, re.IGNORECASE):
            categories.append('While Driving')
            break
    
    # Check While Walking patterns
    for pattern in WHILE_WALKING_PATTERNS:
        if re.search(pattern, description_upper, re.IGNORECASE):
            categories.append('While Walking')
            break
    
    # Return comma-separated, alphabetically sorted categories
    if categories:
        return ', '.join(sorted(set(categories)))
    else:
        return 'Other'

def main():
    print(f"Reading CSV file: {INPUT_FILE}")
    try:
        df = pd.read_csv(INPUT_FILE)
    except FileNotFoundError as e:
        print(f"Error: File not found - {e}")
        return
    
    print(f"Total rows: {len(df)}")
    print(f"Columns: {list(df.columns)}")
    
    # Apply categorization
    print("\nCategorizing crimes...")
    df['Crime_Type'] = df['Description'].apply(categorize_crime)
    
    # Reorder columns to insert Crime_Type as column H (index 7)
    cols = list(df.columns)
    crime_type_col = cols.pop()  # Remove Crime_Type from end
    cols.insert(7, crime_type_col)  # Insert at position 7 (column H)
    df = df[cols]
    
    # Save to output file
    print(f"\nSaving to: {OUTPUT_FILE}")
    df.to_csv(OUTPUT_FILE, index=False)
    
    # Print summary statistics
    print("\n" + "="*60)
    print("CRIME TYPE DISTRIBUTION")
    print("="*60)
    crime_type_counts = df['Crime_Type'].value_counts().sort_values(ascending=False)
    for crime_type, count in crime_type_counts.items():
        percentage = (count / len(df)) * 100
        print(f"{crime_type:35s}: {count:5d} ({percentage:5.2f}%)")
    
    print(f"\nTotal unique crime types: {df['Crime_Type'].nunique()}")
    print(f"\nOutput file created successfully: {OUTPUT_FILE}")

if __name__ == '__main__':
    main()
