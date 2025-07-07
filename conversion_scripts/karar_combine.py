#!/usr/bin/env python
"""
Written using Claude Sonnet 4 - Nick Jarboe June, 2025

KArAr File Combiner (Pandas Version)

This script combines multiple KArAr files into a single consolidated file using pandas.
Each file contains tab-delimited tables separated by ">>>>>>>>>>" markers.
Tables with the same name are merged together with headers included only once.
"""

import os
import sys
import pandas as pd
from pathlib import Path
from io import StringIO


def parse_karar_file(filepath):
    """
    Parse a single KArAr file and extract all tables as pandas DataFrames.
    
    Args:
        filepath (str): Path to the KArAr file
        
    Returns:
        dict: Dictionary where keys are table names and values are DataFrames
    """
    tables = {}
    
    try:
        with open(filepath, 'r', encoding='utf-8') as file:
            content = file.read()
    except UnicodeDecodeError:
        with open(filepath, 'r', encoding='latin-1') as file:
            content = file.read()
    
    # Split by table separator
    sections = content.split('>>>>>>>>>>')
    
    for section in sections:
        lines = [line.strip() for line in section.strip().split('\n') if line.strip()]
        
        if not lines:
            continue
            
        # Find the table definition line
        table_def_line = None
        table_def_index = -1
        
        for i, line in enumerate(lines):
            if line.startswith('tab delimited\t'):
                table_def_line = line
                table_def_index = i
                break
        
        if table_def_line is None:
            continue
            
        # Extract table name
        parts = table_def_line.split('\t')
        if len(parts) < 2:
            continue
            
        table_name = parts[1]
        
        # Get data rows (skip the table definition line)
        data_lines = lines[table_def_index + 1:]
        
        if not data_lines:
            continue
        
        try:
            # Create DataFrame from tab-delimited data
            data_string = '\n'.join(data_lines)
            df = pd.read_csv(StringIO(data_string), sep='\t', dtype=str, keep_default_na=False)
            
            # Apply transformations
            df = apply_transformations(df, table_name)
            
            tables[table_name] = df
            
        except Exception as e:
            print(f"Warning: Could not parse table '{table_name}' in {filepath}: {e}")
            continue
    
    return tables


def apply_transformations(df, table_name):
    """
    Apply data transformations to a DataFrame.
    
    Args:
        df (pd.DataFrame): Input DataFrame
        table_name (str): Name of the table
        
    Returns:
        pd.DataFrame: Transformed DataFrame
    """
    df = df.copy()
    
    # Capitalize first letter of lithology values
    if 'lithology' in df.columns:
        df['lithology'] = df['lithology'].str.capitalize()
    
    # Convert negative longitude to positive
    if 'lon' in df.columns:
        # Convert to numeric, handling non-numeric values
        lon_numeric = pd.to_numeric(df['lon'], errors='coerce')
        # Apply transformation: negative values become 360 + lon
        df['lon'] = lon_numeric.where(lon_numeric >= 0, 360 + lon_numeric).fillna(df['lon'])
        # Convert back to string to maintain original format
        df['lon'] = df['lon'].astype(str)
    
    return df


def combine_karar_files(input_files, output_file):
    """
    Combine multiple KArAr files into a single output file using pandas.
    
    Args:
        input_files (list): List of input file paths
        output_file (str): Path for the output combined file
    """
    all_tables = {}
    table_order = []  # Track the order tables first appear
    
    print(f"Processing {len(input_files)} files...")
    
    # Process each input file
    for i, filepath in enumerate(input_files, 1):
        print(f"Processing file {i}/{len(input_files)}: {os.path.basename(filepath)}")
        
        try:
            file_tables = parse_karar_file(filepath)
            
            # Combine tables and track order
            for table_name, df in file_tables.items():
                if table_name not in all_tables:
                    all_tables[table_name] = df
                    table_order.append(table_name)  # Remember first appearance order
                else:
                    # Concatenate DataFrames
                    all_tables[table_name] = pd.concat([all_tables[table_name], df], 
                                                     ignore_index=True, sort=False)
                
        except Exception as e:
            print(f"Error processing {filepath}: {e}")
            continue
    
    # Clean up tables
    for table_name in all_tables:
        df = all_tables[table_name]
        
        # Remove duplicates from contribution table
        if table_name == "contribution":
            original_count = len(df)
            df = df.drop_duplicates().reset_index(drop=True)
            duplicates_removed = original_count - len(df)
            
            if duplicates_removed > 0:
                print(f"\nRemoved {duplicates_removed} duplicate rows from contribution table")
            
            # Fix contribution table structure if needed
            df = fix_contribution_table(df)
            
        all_tables[table_name] = df
    
    # Write combined file
    print(f"\nWriting combined file: {output_file}")
    
    with open(output_file, 'w', encoding='utf-8') as outfile:
        # Use the original order of tables as they first appeared
        for i, table_name in enumerate(table_order):
            if i > 0:
                outfile.write('>>>>>>>>>>\n')
            
            # Write table header with "tab delimited" prefix
            outfile.write(f'tab delimited\t{table_name}\n')
            
            # Write DataFrame as tab-delimited
            df = all_tables[table_name]
            df.to_csv(outfile, sep='\t', index=False, na_rep='')
            
            print(f"  - {table_name}: {len(df)} rows (including header)")
            
            # Report transformations
            if table_name == "samples":
                report_transformations(df)
    
    print(f"\nCombined file created successfully!")
    print(f"Total tables: {len(all_tables)}")
    total_rows = sum(len(df) for df in all_tables.values())
    print(f"Total rows: {total_rows}")


def fix_contribution_table(df):
    """
    Fix malformed contribution table structure.
    
    Args:
        df (pd.DataFrame): Contribution table DataFrame
        
    Returns:
        pd.DataFrame: Fixed DataFrame
    """
    if df.empty:
        return df
    
    # Check if we have the expected columns
    expected_cols = ['reference', 'lab_names', 'description']
    
    if not all(col in df.columns for col in expected_cols):
        print("Fixing contribution table structure...")
        
        # If we have a single row with ArArCALC description, restructure it
        if len(df) == 1 and any('ArArCALC' in str(val) for val in df.iloc[0]):
            # Create properly structured contribution table
            new_df = pd.DataFrame({
                'reference': [''],
                'lab_names': ['OSU Argon Geochronology Lab (Oregon State University, USA)'],
                'description': [df.iloc[0, -1] if len(df.columns) > 0 else '']
            })
            return new_df
    
    return df


def report_transformations(df):
    """
    Report transformations applied to the samples table.
    
    Args:
        df (pd.DataFrame): Samples DataFrame
    """
    transformations = []
    
    if 'lithology' in df.columns:
        capitalized_count = df['lithology'].str.istitle().sum()
        if capitalized_count > 0:
            transformations.append(f"Capitalized {capitalized_count} lithology values")
    
    if 'lon' in df.columns:
        # Count converted longitudes (those > 180)
        lon_numeric = pd.to_numeric(df['lon'], errors='coerce')
        converted_count = (lon_numeric > 180).sum()
        if converted_count > 0:
            transformations.append(f"Converted {converted_count} negative longitude values")
    
    if transformations:
        for transformation in transformations:
            print(f"    * {transformation}")


def main():
    """Main function to handle command line arguments and execute the combination."""
    
    if len(sys.argv) < 2:
        print("Usage: python karar_combiner.py <output_file> [input_directory_or_files...]")
        print("\nExamples:")
        print("  python karar_combiner.py combined.txt ./data_directory/")
        print("  python karar_combiner.py combined.txt file1.txt file2.txt file3.txt")
        print("  python karar_combiner.py combined.txt  # (uses current directory)")
        sys.exit(1)
    
    output_file = sys.argv[1]
    
    # If no additional arguments, use current directory
    if len(sys.argv) == 2:
        input_args = ['.']
    else:
        input_args = sys.argv[2:]
    
    # Collect input files
    input_files = []
    
    for arg in input_args:
        path = Path(arg)
        
        if path.is_file():
            input_files.append(str(path))
        elif path.is_dir():
            print(f"Scanning directory: {path}")
            
            # Look for KArAr files with multiple possible extensions
            patterns = ['*.KArAr.txt', '*.karar.txt', '*.txt']
            found_files = []
            
            for pattern in patterns:
                files = list(path.glob(pattern))
                if files:
                    # Filter to likely KArAr files
                    karar_files = []
                    for f in files:
                        # Check if file contains KArAr indicators
                        if is_karar_file(f):
                            karar_files.append(f)
                    
                    if karar_files:
                        found_files.extend(karar_files)
                        break  # Use first pattern that finds KArAr files
            
            if found_files:
                input_files.extend([str(f) for f in found_files])
                print(f"  Found {len(found_files)} KArAr files")
            else:
                print(f"  No KArAr files found in {path}")
        else:
            print(f"Warning: {arg} is not a valid file or directory")
    
    if not input_files:
        print("Error: No valid KArAr files found")
        print("\nKArAr files should contain tables separated by '>>>>>>>>>' markers")
        sys.exit(1)
    
    # Remove duplicates and sort
    input_files = sorted(list(set(input_files)))
    
    print(f"\nFound {len(input_files)} KArAr files to process:")
    for f in input_files:
        print(f"  - {f}")
    print()
    
    # Combine the files
    combine_karar_files(input_files, output_file)


def is_karar_file(filepath):
    """
    Check if a file appears to be a KArAr file by looking for key indicators.
    
    Args:
        filepath (Path): Path to the file to check
        
    Returns:
        bool: True if file appears to be a KArAr file
    """
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            # Read first few KB to check for KArAr indicators
            content = f.read(4096)
            
            # Look for KArAr file indicators
            indicators = [
                'tab delimited',
                '>>>>>>>>>>',
                'ArArCALC',
                'contribution',
                'specimens',
                'measurements',
                '40Ar/39Ar'
            ]
            
            indicator_count = sum(1 for indicator in indicators if indicator in content)
            
            # File is likely KArAr if it has multiple indicators
            return indicator_count >= 3
            
    except Exception:
        return False


def combine_provided_files():
    """
    Function to combine the specific files provided in the prompt.
    """
    input_files = [
        "21G12272.KArAr.txt",
        "21G12328.KArAr.txt", 
        "21G12371.KArAr.txt",
        "21G12452.KArAr.txt"
    ]
    
    output_file = "combined_karar.txt"
    
    # Check which files exist
    existing_files = [f for f in input_files if os.path.exists(f)]
    
    if not existing_files:
        print("Note: The specific files mentioned in the prompt were not found.")
        print("Expected files:")
        for f in input_files:
            print(f"  - {f}")
        print("\nTo use this script with your files:")
        print("1. Save the file contents to the expected filenames, or")
        print("2. Use the command line interface: python karar_combiner.py <output> <input_files...>")
        return
    
    print("Found the following files from the prompt:")
    for f in existing_files:
        print(f"  - {f}")
    print()
    
    combine_karar_files(existing_files, output_file)


if __name__ == "__main__":
    # Check if pandas is available
    try:
        import pandas as pd
    except ImportError:
        print("Error: pandas is required for this script.")
        print("Install it with: pip install pandas")
        sys.exit(1)
    
    if len(sys.argv) == 1:
        # If no command line arguments, try to combine the provided files
        combine_provided_files()
    else:
        # Use command line interface
        main()
