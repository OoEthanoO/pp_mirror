#!/usr/bin/env python3
"""
Pedro Pathing File X-Coordinate and Angle Mirror Tool

This program takes a Pedro pathing file (JSON format) and mirrors:
1. Every x value around the line x=72 using the following formula:
   - If x < 72: new_x = abs(72 - x) + 72
   - If x > 72: new_x = 72 - abs(72 - x)  
   - If x = 72: new_x = 72

2. Every angle (startDeg, endDeg, degrees) around the 90°-270° axis:
   - Formula: mirrored_angle = 180° - original_angle
   - Examples: 45° becomes 135°, 225° becomes 315°
"""

import json
import sys
import argparse
from pathlib import Path


def mirror_x_value(x):
    """
    Mirror an x coordinate around x=72.
    
    Args:
        x (float): The original x coordinate
        
    Returns:
        float: The mirrored x coordinate
    """
    if x < 72:
        return abs(72 - x) + 72
    elif x > 72:
        return 72 - abs(72 - x)
    else:
        return 72


def mirror_angle(angle):
    """
    Mirror an angle around the 90°-270° axis.
    
    The mirroring is done around the vertical axis (90°-270° line).
    Formula: mirrored_angle = 180° - original_angle
    
    Args:
        angle (float): The original angle in degrees
        
    Returns:
        float: The mirrored angle in degrees (0-360 range)
    """
    mirrored = 180 - angle
    
    # Normalize to 0-360 degree range
    while mirrored < 0:
        mirrored += 360
    while mirrored >= 360:
        mirrored -= 360
        
    return mirrored


def mirror_point(point):
    """
    Mirror the x coordinate and angle values of a point while keeping y unchanged.
    
    Args:
        point (dict): A point dictionary with 'x', 'y', and optionally angle keys
        
    Returns:
        dict: The point with mirrored x coordinate and angles
    """
    mirrored_point = point.copy()
    
    # Mirror x coordinate
    if 'x' in mirrored_point:
        mirrored_point['x'] = mirror_x_value(mirrored_point['x'])
    
    # Mirror angle values
    angle_keys = ['startDeg', 'endDeg', 'degrees']
    for key in angle_keys:
        if key in mirrored_point:
            mirrored_point[key] = mirror_angle(mirrored_point[key])
    
    return mirrored_point


def mirror_pedro_path(path_data):
    """
    Mirror all x coordinates and angles in a Pedro pathing file data structure.
    
    Args:
        path_data (dict): The parsed Pedro pathing file data
        
    Returns:
        dict: The path data with all x coordinates and angles mirrored
    """
    mirrored_data = path_data.copy()
    
    # Mirror the start point
    if 'startPoint' in mirrored_data:
        mirrored_data['startPoint'] = mirror_point(mirrored_data['startPoint'])
    
    # Mirror all lines
    if 'lines' in mirrored_data:
        mirrored_lines = []
        for line in mirrored_data['lines']:
            mirrored_line = line.copy()
            
            # Mirror the end point (includes angle values)
            if 'endPoint' in mirrored_line:
                mirrored_line['endPoint'] = mirror_point(mirrored_line['endPoint'])
            
            # Mirror all control points
            if 'controlPoints' in mirrored_line:
                mirrored_control_points = []
                for control_point in mirrored_line['controlPoints']:
                    mirrored_control_points.append(mirror_point(control_point))
                mirrored_line['controlPoints'] = mirrored_control_points
            
            # Mirror any angle values at the line level
            angle_keys = ['startDeg', 'endDeg', 'degrees']
            for key in angle_keys:
                if key in mirrored_line:
                    mirrored_line[key] = mirror_angle(mirrored_line[key])
            
            mirrored_lines.append(mirrored_line)
        
        mirrored_data['lines'] = mirrored_lines
    
    return mirrored_data


def swap_blue_red(text):
    """
    Swap all instances of "blue" and "red" in the given text.
    
    Args:
        text (str): The text to process
        
    Returns:
        str: The text with "blue" and "red" swapped
    """
    # Use a temporary placeholder to avoid conflicts during replacement
    temp_placeholder = "___TEMP_BLUE___"
    
    # Replace blue with temp, red with blue, temp with red
    result = text.replace("blue", temp_placeholder)
    result = result.replace("red", "blue")
    result = result.replace(temp_placeholder, "red")
    
    return result


def main():
    """Main function to handle command line arguments and file processing."""
    parser = argparse.ArgumentParser(
        description='Mirror x coordinates and angles in Pedro pathing files'
    )
    parser.add_argument(
        'input_file',
        help='Input Pedro pathing file (.pp)'
    )
    parser.add_argument(
        '-o', '--output',
        help='Output file path (default: swaps "blue" and "red" in input filename)'
    )
    parser.add_argument(
        '--pretty',
        action='store_true',
        help='Pretty print the JSON output with indentation'
    )
    
    args = parser.parse_args()
    
    # Validate input file
    input_path = Path(args.input_file)
    if not input_path.exists():
        print(f"Error: Input file '{args.input_file}' does not exist.", file=sys.stderr)
        sys.exit(1)
    
    # Determine output file path
    if args.output:
        output_path = Path(args.output)
    else:
        # Swap "blue" and "red" in the filename
        original_name = input_path.stem
        swapped_name = swap_blue_red(original_name)
        output_path = input_path.with_stem(swapped_name)
    
    try:
        # Read and parse the input file
        with open(input_path, 'r') as f:
            path_data = json.load(f)
        
        # Mirror the x coordinates
        mirrored_data = mirror_pedro_path(path_data)
        
        # Write the output file
        with open(output_path, 'w') as f:
            if args.pretty:
                json.dump(mirrored_data, f, indent=2)
            else:
                json.dump(mirrored_data, f)
        
        print(f"Successfully mirrored '{input_path}' to '{output_path}'")
        print(f"All x coordinates and angles have been mirrored")
        print(f"X coordinates mirrored around x=72")
        print(f"Angles mirrored around the 90°-270° axis")
        
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON in input file: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
