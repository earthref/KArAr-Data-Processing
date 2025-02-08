#!/usr/bin/env python

import os

def process_magic_file(input_file, output_file):
    try:
        # Read the input file
        with open(input_file, 'r') as f:
            lines = f.readlines()
        
        # Process the file line by line
        modified_lines = []
        in_relevant_section = False
        
        for line in lines:
            # Check if we're entering a new section
            if line.startswith('tab delimited'):
                if 'samples' in line or 'specimens' in line:
                    in_relevant_section = True
                else:
                    in_relevant_section = False
                modified_lines.append(line)
                continue
                
            # Check if we're at a section separator
            if '>>>>>>>>>>' in line:
                in_relevant_section = False
                modified_lines.append(line)
                continue
                
            # If we're in a relevant section and it's not a header line
            if in_relevant_section and not line.startswith('tab delimited'):
                fields = line.strip().split('\t')
                
                # Find the index of the dip column in the header
                if fields[0] in ['sample', 'specimen']:  # Header row
                    dip_index = fields.index('dip')
                    modified_lines.append(line)
                else:  # Data row
                    try:
                        fields[dip_index] = str(float(fields[dip_index]) - 90)
                        modified_lines.append('\t'.join(fields) + '\n')
                    except (ValueError, IndexError):
                        modified_lines.append(line)
            else:
                modified_lines.append(line)
       
        # remove extra whitespace at the end of all lines
        stripped_lines = []
        for line in modified_lines:
            stripped_line = line.rstrip()
            stripped_lines.append(stripped_line)
            
        # Write the modified content to the output file
        with open(output_file, 'w') as f:
            f.writelines(stripped_lines)
            
        return True
        
    except Exception as e:
        print(f"Error processing file {input_file}: {str(e)}")
        return False

def process_directory(directory):
    # Verify the directory exists
    if not os.path.isdir(directory):
        print(f"Error: Directory '{directory}' not found")
        return
    
    # Process all files in the directory
    for filename in os.listdir(directory):
        if filename.endswith('.mod.txt'):  # Skip already processed files
            continue
            
        input_path = os.path.join(directory, filename)
        output_path = input_path + '.mod.txt'
        
        if os.path.isfile(input_path):
            print(f"Processing {filename}...")
            if process_magic_file(input_path, output_path):
                print(f"Successfully created {filename}.mod.txt")
            else:
                print(f"Failed to process {filename}")

if __name__ == "__main__":
    directory = input("Enter the directory path: ")
    process_directory(directory)
