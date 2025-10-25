import os

# --- THIS MUST MATCH YOUR FILE NAME ---
csv_filename = 'Materialmatrix.xlsx'
# -------------------------------------

if not os.path.exists(csv_filename):
    print(f"Error: File not found: '{csv_filename}'")
    print("Please make sure this script is in the same folder.")
else:
    print(f"--- Starting diagnosis for: {csv_filename} ---")
    
    # List of encodings to try
    encodings_to_test = ['utf-8-sig', 'latin-1', 'cp1252', 'macroman']
    
    successful_encoding = None

    for enc in encodings_to_test:
        print(f"\nTrying encoding: '{enc}' ...")
        try:
            with open(csv_filename, mode='r', encoding=enc) as file:
                # Try to read the entire file to be sure
                file_content = file.read()
            
            print(f"--- SUCCESS! ---")
            print(f"'{enc}' read the file without errors.")
            successful_encoding = enc
            break # We found one that works!

        except Exception as e:
            print(f"   Failed: {type(e).__name__}: {e}")
    
    print("\n--- Diagnosis Complete ---")
    if successful_encoding:
        print(f"\nThe correct encoding to use is: {successful_encoding}")
        print("Please tell me this name, and we will update the main script.")
    else:
        print("All common encodings failed. This is a very unusual file.")
        print("Please double-check the file in VS Code again.")