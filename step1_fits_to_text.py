from astropy.io import fits
import pandas as pd
import os

print("\nSTEP 1: FITS to TEXT conversion\n")

# Ask user for FITS file
file_path = input("Enter full path to the FITS file: ").strip()

# Get the folder where this script lives (Code/)
script_dir = os.path.dirname(os.path.abspath(__file__))

# Define pipeline folders
files_dir = os.path.join(script_dir, "Files")

# Create Files folder if it doesn't exist
os.makedirs(files_dir, exist_ok=True)

# Ask user for output filename
output_name = input("Enter output text filename (example: xxx.txt): ").strip()

# Build full output path
output_txt = os.path.join(files_dir, output_name)

# Open FITS
with fits.open(file_path) as hdul:

    print("\nHDU List Info:")
    hdul.info()

    # Table usually in extension 1
    data = hdul[1].data

    df = pd.DataFrame(data)

# Save to text file
df.to_csv(output_txt, sep=" ", index=False)

print("\nConversion complete.")
print("Saved to:", output_txt)
print("Number of rows:", len(df))
#print("Columns:", list(df.columns))