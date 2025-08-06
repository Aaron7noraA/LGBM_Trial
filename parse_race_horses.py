import re
import csv
from typing import List, Dict, Tuple

def parse_race_horses_file(filename: str) -> List[Dict]:
    """
    Parse the RaceHorses_QP22_F3.txt file to extract split mode, CU information, size, and depth.
    
    Args:
        filename (str): Path to the input file
        
    Returns:
        List[Dict]: List of dictionaries containing parsed information
    """
    parsed_data = []
    
    # Try different encodings - the file is UTF-16-LE
    encodings = ['utf-16-le', 'utf-16', 'utf-8', 'latin-1']
    lines = None
    
    for encoding in encodings:
        try:
            with open(filename, 'r', encoding=encoding) as file:
                lines = file.readlines()
            print(f"Successfully read file with {encoding} encoding")
            break
        except UnicodeDecodeError:
            continue
    
    if lines is None:
        raise Exception("Could not read file with any of the attempted encodings")
    
    print(f"Total lines in file: {len(lines)}")
    
    i = 0
    split_mode_count = 0
    while i < len(lines):
        line = lines[i].strip()
        
        # Check for Split Mode pattern - exact format with equals signs
        split_mode_match = re.search(r'========== Split Mode: (\d+) ==========', line)
        
        if split_mode_match:
            split_mode_count += 1
            split_mode = int(split_mode_match.group(1))
            print(f"Found Split Mode {split_mode} at line {i+1}")
            
            # Look for CU information in the next few lines
            cu_info = None
            size_info = None
            depth_info = None
            
            # Check next 3 lines for CU, size, and depth information
            for j in range(1, 4):
                if i + j < len(lines):
                    next_line = lines[i + j].strip()
                    
                    # Parse CU at coordinates - exact format
                    cu_match = re.search(r'CU at \((\d+), (\d+)\) size (\d+)x(\d+)', next_line)
                    if cu_match:
                        cu_x = int(cu_match.group(1))
                        cu_y = int(cu_match.group(2))
                        width = int(cu_match.group(3))
                        height = int(cu_match.group(4))
                        cu_info = (cu_x, cu_y)
                        size_info = (width, height)
                        print(f"  Found CU at ({cu_x}, {cu_y}) size {width}x{height}")
                    
                    # Parse depth - exact format
                    depth_match = re.search(r'Depth: (\d+)', next_line)
                    if depth_match:
                        depth_info = int(depth_match.group(1))
                        print(f"  Found Depth: {depth_info}")
            
            # Create entry if we found all required information
            if cu_info and size_info and depth_info is not None:
                entry = {
                    'split_mode': split_mode,
                    'cu_at': cu_info,
                    'size': size_info,
                    'depth': depth_info
                }
                parsed_data.append(entry)
                print(f"  Added entry #{len(parsed_data)}")
            else:
                print(f"  Missing info: cu_info={cu_info}, size_info={size_info}, depth_info={depth_info}")
            
            i += 1
        else:
            i += 1
    
    print(f"Total Split Mode patterns found: {split_mode_count}")
    return parsed_data

def save_to_csv(data: List[Dict], output_filename: str) -> None:
    """
    Save the parsed data to a CSV file with four columns.
    
    Args:
        data (List[Dict]): Parsed data
        output_filename (str): Output CSV filename
    """
    with open(output_filename, 'w', newline='', encoding='utf-8') as csvfile:
        # Define the CSV writer with headers
        fieldnames = ['Split_Mode', 'CU_at_x', 'CU_at_y', 'Size_width', 'Size_height', 'Depth']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        # Write the header
        writer.writeheader()
        
        # Write the data
        for entry in data:
            writer.writerow({
                'Split_Mode': entry['split_mode'],
                'CU_at_x': entry['cu_at'][0],
                'CU_at_y': entry['cu_at'][1],
                'Size_width': entry['size'][0],
                'Size_height': entry['size'][1],
                'Depth': entry['depth']
            })
    
    print(f"Data saved to {output_filename}")

def main():
    """Main function to run the parser."""
    
    for QP in [22, 27, 32, 37]:
        input_file = f"RaceHorses_QP{QP}_F3.txt"
        output_file = f"CsvResult/RaceHorses_QP{QP}_F3.csv"
        try:
            print("Parsing RaceHorses_QP22_F3.txt...")
            parsed_data = parse_race_horses_file(input_file)
            
            if parsed_data:
                print(f"Found {len(parsed_data)} entries")
                save_to_csv(parsed_data, output_file)
            else:
                print("No data was parsed from the file.")
                
        except FileNotFoundError:
            print(f"Error: File '{input_file}' not found.")
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    main() 