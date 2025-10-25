import pandas as pd
import json
import os

def parse_excel_matrix(excel_file_path):
    """
    Parses the hierarchical Materialmatrix Excel file using pandas.
    It reads the first sheet of the .xlsx file.
    """

    print("--- Reading Excel file... ---")
    # Use read_excel, which requires the 'openpyxl' library
    # 'header=None' means the first row is data, not headers
    # 'sheet_name=0' means read the very first sheet
    df = pd.read_excel(excel_file_path, header=None, sheet_name=0)

    print("--- File read successfully. Building tree... ---")

    root = {'name': 'MaterialMatrix', 'children': []}
    path = [root]

    for index, row in df.iterrows():
        node_name = None
        level = -1

        for i, cell in enumerate(row):
            if pd.notna(cell) and str(cell).strip():
                node_name = str(cell).strip()
                level = i
                break 

        if node_name is None:
            continue

        new_node = {'name': node_name, 'children': []}
        current_depth = level + 1
        path = path[:current_depth]
        parent = path[-1]
        parent['children'].append(new_node)
        path.append(new_node)

    return root['children']

if __name__ == "__main__":

    # --- IMPORTANT ---
    # Make sure your original file is named this:
    excel_filename = 'Materialmatrix.xlsx' 
    # Even though it ends in .csv, pandas will use the content
    # If you renamed it back to .xlsx, change this line

    json_filename = 'material_tree.json'

    if not os.path.exists(excel_filename):
        print(f"Error: The file '{excel_filename}' was not found.")
    else:
        try:
            material_tree = parse_excel_matrix(excel_filename)

            with open(json_filename, 'w', encoding='utf-8') as json_file:
                json.dump(material_tree, json_file, indent=2, ensure_ascii=False)

            print(f"\n--- SUCCESS! ---")
            print(f"Successfully parsed '{excel_filename}'")
            print(f"New 'material_tree.json' has been saved.")

            # --- Test & Verification ---
            print(f"\n--- Parsing Test ---")
            if material_tree:
                print(f"Found {len(material_tree)} top-level categories.")
                if material_tree[0].get('name') == 'Beläge':
                    print("Test PASSED: First category is 'Beläge'.")
                else:
                    print(f"Test FAILED: First category is '{material_tree[0].get('name')}'")
            else:
                print("Warning: The parser ran but did not find any data.")

        except Exception as e:
            print(f"\n--- An unexpected error occurred ---")
            print(f"Error details: {e}")