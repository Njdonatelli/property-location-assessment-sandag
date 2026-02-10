import pandas as pd
import re

# File paths
INPUT_FILE = '260207_properties_mapped/260207_Crime-Map_Geocoded.csv'
OUTPUT_FILE = '260207_properties_mapped/260207_Crime-Map_Geocoded_Categorized.csv'

def categorize_crime_risk(description):
    """
    Categorize a crime based on personal risk from a random stranger.
    
    Risk = None: Crimes that can ONLY be committed by family/close associates
                 (domestic violence, family-related child abuse, elder abuse, etc.)
    
    Risk = High: Violent crimes or serious property crimes that random strangers can commit
                 (assault, robbery, rape, murder, carjacking, burglary, home invasion, etc.)
    
    Risk = Low:  Other crimes with lower direct personal impact
    """
    if pd.isna(description):
        return 'Low'
    
    description_upper = str(description).upper().strip()
    
    # NONE RISK PATTERNS - Family/Relationship-based crimes only
    # These cannot be committed by a random stranger
    none_risk_patterns = [
        r'NEGLECT',
        r'ELDER\s+ABUSE|ELDER\s+NEGLECT',
        r'DEPENDENT\s+ADULT',
        r'WILLFUL\s+CRUELTY\s+TO\s+CHILD',  # Child abuse by family
        r'CHILD\s+ABUSE',  # Family-based abuse
        r'INFLICT.*INJ.*UPON.*CHILD',  # Family member inflicting injury
        r'COHABITANT',
        r'SPOUSE|EX\s+SPOUSE|DATE|DOMESTIC',
        r'ANNOYING.*PHONE|PHONE.*CALL|OBSCENE.*CALL',
        r'LASCIVIOUS|LEWD.*WITH.*CHILD',  # Lewd acts typically family abuse
    ]
    
    # HIGH RISK PATTERNS - Violent crimes & serious crimes by strangers
    high_risk_patterns = [
        r'MURDER|HOMICIDE|MANSLAUGHTER',
        r'ATTEMPTED\s+MURDER',
        r'RAPE|SEXUAL\s+ASSAULT(?!\s+WITH\s+CHILD)',  # Sexual assault not family-based
        r'CARJACKING',
        r'ROBBERY|MUGGING',
        r'KIDNAPPING|ABDUCTION|UNLAWFUL\s+IMPRISONMENT',
        r'ASSAULT\s+W.*DEADLY|ADW|DEADLY\s+WEAPON',
        r'ASSAULT(?!.*EXECUTIVE|.*OFFICER).*(?!.*SPOUSE|.*EX|.*DATE)',  # Assault not on officers/spouse
        r'HOME\s+INVASION',
        r'BURGLARY|BREAKING.*ENTERING|BREAK.*ENTER',
        r'STALKING|HARASSMENT(?!.*PHONE)|THREATENING|THREATS|THREATEN',
        r'ARSON(?!.*PROP)',  # Arson of inhabited structures
        r'CARJACKING',
        r'HIT\s+AND\s+RUN|HIT\s+RUN',
        r'RECKLESS\s+EVADING|EVADING POLICE',
        r'BATTERY\s+ON\s+PERSON|SIMPLE\s+BATTERY|AGGRAVATED\s+ASSAULT',
    ]
    
    # Check None Risk patterns first (most specific)
    for pattern in none_risk_patterns:
        if re.search(pattern, description_upper):
            return 'None'
    
    # Check High Risk patterns
    for pattern in high_risk_patterns:
        if re.search(pattern, description_upper):
            return 'High'
    
    # Low Risk - everything else
    return 'Low'

def main():
    print(f"Reading CSV file: {INPUT_FILE}")
    try:
        df = pd.read_csv(INPUT_FILE)
    except FileNotFoundError as e:
        print(f"Error: File not found - {e}")
        return
    
    print(f"Total rows: {len(df)}")
    print(f"Columns: {list(df.columns)}")
    
    # Apply risk categorization
    print("\nCategorizing crime risk levels...")
    df['Risk'] = df['Description'].apply(categorize_crime_risk)
    
    # Reorder columns to insert Risk as column H (index 7)
    cols = list(df.columns)
    risk_col = cols.pop()  # Remove Risk from end
    cols.insert(7, risk_col)  # Insert at position 7 (column H)
    df = df[cols]
    
    # Save to output file
    print(f"\nSaving to: {OUTPUT_FILE}")
    df.to_csv(OUTPUT_FILE, index=False)
    
    # Print summary statistics
    print("\n" + "="*60)
    print("PERSONAL RISK DISTRIBUTION")
    print("="*60)
    risk_counts = df['Risk'].value_counts().sort_values(ascending=False)
    for risk_level, count in risk_counts.items():
        percentage = (count / len(df)) * 100
        print(f"{risk_level:10s}: {count:5d} ({percentage:6.2f}%)")
    
    print(f"\nTotal rows: {len(df)}")
    print(f"\nRisk Legend:")
    print("  High  - Violent crimes or serious property crimes by strangers")
    print("  Low   - Other crimes with lower direct personal impact")
    print("  None  - Crimes only by family/close associates (domestic violence, child/elder abuse, etc.)")
    print(f"\nOutput file created: {OUTPUT_FILE}")

if __name__ == '__main__':
    main()
