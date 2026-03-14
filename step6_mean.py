import pandas as pd
import json
import os
import sys

run = sys.argv[1]
base_dir = os.path.dirname(os.path.abspath(__file__))
files_dir = os.path.join(base_dir, "Files")

# Load data
ab = pd.read_csv(os.path.join(files_dir,"Final_Members.txt"), delim_whitespace=True)

# Load indices from Step 5
with open(os.path.join(files_dir,"element_indices.json")) as f:
    indices = json.load(f)



elements = ["Fe","C","Mg","Si","Ti","Cr","Ni"]

print("\nElement   Nstars   Mean   Std")

# store results for saving
results = []

for element in elements:

    index_list = indices[element]

    if element == "Fe":
        values = ab.loc[index_list, f"fe_h_ddpayne_{run}"]
    else:
        values = ab.loc[index_list, f"{element.lower()}_fe_ddpayne_{run}"]

    mean = values.mean()
    std = values.std()

    print(f"{element:6} {len(index_list):6} {mean:8.3f} {std:8.3f}")

    # store row
    results.append({
        "Element": element,
        "Nstars": len(index_list),
        "Mean": mean,
        "Std": std
    })

# ------------------------------------------------
# Save table
# ------------------------------------------------

df_results = pd.DataFrame(results)

output_file = os.path.join(files_dir,"Mean_Abundances.csv")

df_results.to_csv(output_file, index=False)

print("\nMean abundance table saved to:", output_file)