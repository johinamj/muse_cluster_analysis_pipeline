#!/usr/bin/env python
# coding: utf-8

# APplying gradcorr condition

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
import matplotlib.patches as patches
import os
from astropy.stats import sigma_clip
import sys

run = sys.argv[1]
# ------------------------------------------------
# Paths
# ------------------------------------------------

base_dir = os.path.dirname(os.path.abspath(__file__))
files_dir = os.path.join(base_dir, "Files")
plots_dir = os.path.join(base_dir, "Plots")

os.makedirs(files_dir, exist_ok=True)
os.makedirs(plots_dir, exist_ok=True)

# Read input file
df_data1 = pd.read_csv(os.path.join(files_dir, 'Final_Members.txt'), sep=" ")

print("Loaded Final_Members.txt")
print("Number of stars before sample filtering:", len(df_data1))


# ask user to apply graddcorr condition greater than 0.5
apply_gradcorr = input("Apply gradcorr condition greater than 0.5? (y/n): ").strip().lower()

if apply_gradcorr == "y":

    C1_Fe1_Flag_11 = df_data1.loc[
        (df_data1[f'c_fe_gradcorr_ddpayne_{run}'] >= 0.5) &
        (df_data1[f'fe_h_gradcorr_ddpayne_{run}'] >= 0.5)
    ]

    Mg1_Fe1_Flag_11 = df_data1.loc[
        (df_data1[f'mg_fe_gradcorr_ddpayne_{run}'] >= 0.5) &
        (df_data1[f'fe_h_gradcorr_ddpayne_{run}'] >= 0.5)
    ]

    Si1_Fe1_Flag_11 = df_data1.loc[
        (df_data1[f'si_fe_gradcorr_ddpayne_{run}'] >= 0.5) &
        (df_data1[f'fe_h_gradcorr_ddpayne_{run}'] >= 0.5)
    ]

    Ti1_Fe1_Flag_11 = df_data1.loc[
        (df_data1[f'ti_fe_gradcorr_ddpayne_{run}'] >= 0.5) &
        (df_data1[f'fe_h_gradcorr_ddpayne_{run}'] >= 0.5)
    ]

    Ni1_Fe1_Flag_11 = df_data1.loc[
        (df_data1[f'ni_fe_gradcorr_ddpayne_{run}'] >= 0.5) &
        (df_data1[f'fe_h_gradcorr_ddpayne_{run}'] >= 0.5)
    ]

    Cr1_Fe1_Flag_11 = df_data1.loc[
        (df_data1[f'cr_fe_gradcorr_ddpayne_{run}'] >= 0.5) &
        (df_data1[f'fe_h_gradcorr_ddpayne_{run}'] >= 0.5)
    ]

    # Given indices for each element
    indices_C = C1_Fe1_Flag_11.index.values
    indices_Mg = Mg1_Fe1_Flag_11.index.values
    indices_Si = Si1_Fe1_Flag_11.index.values
    indices_Ti = Ti1_Fe1_Flag_11.index.values
    indices_Ni = Ni1_Fe1_Flag_11.index.values
    indices_Cr = Cr1_Fe1_Flag_11.index.values

    # Combine arrays
    combined_indices = np.concatenate((indices_C, indices_Mg, indices_Si, indices_Ti, indices_Ni, indices_Cr))

    # Get unique indices
    unique_indices = np.unique(combined_indices)

    # Find the total number of unique indices
    total_unique_indices = len(unique_indices)

    print(f"Total number of stars after applying gradcorr cond greater than 0.5: {total_unique_indices}")

else:
    unique_indices = df_data1.index.values
    indices_C = df_data1.index.values
    indices_Mg = df_data1.index.values
    indices_Si = df_data1.index.values
    indices_Ti = df_data1.index.values
    indices_Ni = df_data1.index.values
    indices_Cr = df_data1.index.values
    total_unique_indices = len(unique_indices)
    print(f"Gradcorr condition not applied. Total number of stars: {total_unique_indices}")


## Print the unique indices with commas
# print(f"Stars are: {', '.join(map(str, unique_indices))}")


# Handle SNR column name
snr_col = 'SNRATIO_x' if 'SNRATIO_x' in df_data1.columns else 'SNRATIO'

# Filter the dataframe based on the star indices
df_filtered = df_data1[df_data1.index.isin(unique_indices)].dropna(subset=[snr_col, f'fe_h_ddpayne_{run}'])

# Sort the dataframe by fe_h_ddpayne_4710 in ascending order
df_sorted = df_filtered.sort_values(f'fe_h_ddpayne_{run}')

# Extract SNRATIO and fe_h_ddpayne_4710 values
snratio = df_sorted[snr_col]
feh = df_sorted[f'fe_h_ddpayne_{run}']

# Plot SNRATIO with fe_h_ddpayne_4710
plt.figure(figsize=(8, 4))
plt.scatter(feh, snratio, alpha=0.5)
plt.plot(feh, snratio)
plt.xlabel('[Fe/H]')
plt.ylabel('SNRATIO')

plt.axhline(y=19, color='black', linestyle='-')
plt.axhline(y=10, color='black', linestyle='-')
plt.axhline(y=5, color='black', linestyle='-')

print(f"SN vs FEH plot for {len(unique_indices)} stars")

plot1_path = os.path.join(plots_dir, f"SN_FEH_{len(unique_indices)}.png")
plt.savefig(plot1_path)
plt.show()


# Next, ask user to reove stars outside the traing range.. given yes. then :
remove_training = input("Remove stars outside the training range? (y/n): ").strip().lower()

# Function to remove indices where element values are not within the specified range
def remove_out_of_range_indices(element, indices, lower, upper):
    column_header = f"{element}_ddpayne_{run}"
    indices_to_remove = []
    column_values = df_data1[column_header]
    for index in indices:
        value = column_values[index]
        if not (lower <= value <= upper):
            print(f"Star ID {index} for {element} does not fall within the range. Value: {value}")
            indices_to_remove.append(index)
    return [idx for idx in indices if idx not in indices_to_remove]

if remove_training == "y":
    # Remove indices for 'c_fe' element not within the range
    indices_C_2 = remove_out_of_range_indices('c_fe', indices_C, -0.683, 0.663)

    # Remove indices for 'mg_fe' element not within the range
    indices_Mg_2 = remove_out_of_range_indices('mg_fe', indices_Mg, -0.128, 0.512)

    # Remove indices for 'si_fe' element not within the range
    indices_Si_2 = remove_out_of_range_indices('si_fe', indices_Si, -0.065, 0.838)

    # Remove indices for 'ti_fe' element not within the range
    indices_Ti_2 = remove_out_of_range_indices('ti_fe', indices_Ti, -1.079, 0.843)

    # Remove indices for 'cr_fe' element not within the range
    indices_Cr_2 = remove_out_of_range_indices('cr_fe', indices_Cr, -1.096, 0.808)

    # Remove indices for 'ni_fe' element not within the range
    indices_Ni_2 = remove_out_of_range_indices('ni_fe', indices_Ni, -0.856, 0.174)

else:
    indices_C_2 = indices_C
    indices_Mg_2 = indices_Mg
    indices_Si_2 = indices_Si
    indices_Ti_2 = indices_Ti
    indices_Cr_2 = indices_Cr
    indices_Ni_2 = indices_Ni


# Combine arrays
combined_indices_2 = np.concatenate((indices_C_2, indices_Mg_2, indices_Si_2, indices_Ti_2, indices_Ni_2, indices_Cr_2))

# Get unique indices
unique_indices_2 = np.unique(combined_indices_2)

# Find the total number of unique indices
total_unique_indices_2 = len(unique_indices_2)

print(f"Total number of stars now is : {total_unique_indices_2}")

# Exclude stars with snratio less than 10
unique_indices_3 = [i for i in unique_indices_2 if df_data1.loc[i, snr_col] >= 10]

# these are the indices with snr greater than 10

# Exclude stars with SNRATIO less than 10
filtered_indices = []
for i in unique_indices_2:
    if df_data1.loc[i, snr_col] >= 10:
        filtered_indices.append(i)
    else:
        print(f"Filtered out: Index: {i}, SNRATIO: {df_data1.loc[i, snr_col]}")

# Filter rows based on condition
filtered_rows = df_data1[df_data1[snr_col] <= 10]

# Print the rows along with the 'SN' values
for index, row in filtered_rows.iterrows():
    print(f" SNRATIO_x: {row[snr_col]}")

# Filter the dataframe based on the star indices
df_snr = df_data1[df_data1.index.isin(unique_indices_3)].dropna(subset=[snr_col, f'fe_h_ddpayne_{run}'])

# Sort the dataframe by fe_h_ddpayne_4710 in ascending order
df_sorted3 = df_snr.sort_values(f'fe_h_ddpayne_{run}')

# Extract SNRATIO and fe_h_ddpayne_4710 values
snratio = df_sorted3[snr_col]
feh = df_sorted3[f'fe_h_ddpayne_{run}']

# Plot SNRATIO with fe_h_ddpayne_4710
plt.figure(figsize=(8, 4))
plt.scatter(feh, snratio, alpha=0.5)
plt.plot(feh, snratio)
plt.xlabel('[Fe/H]')
plt.ylabel('SNRATIO')

plt.axhline(y=19, color='black', linestyle='-')
plt.axhline(y=10, color='black', linestyle='-')
plt.axhline(y=5, color='black', linestyle='-')

print(f"SN vs FEH plot for {len(unique_indices_3)} stars")
plt.xlim(-1.47, 0.5)

plot2_path = os.path.join(plots_dir, f"SN_FEH_{len(unique_indices_3)}_snr.png")
plt.savefig(plot2_path)
plt.show()


# Ask, apply sigma clipping.. whcih sigma clipping1 or 2
apply_sigma = input("Apply sigma clipping? (y/n): ").strip().lower()

if apply_sigma == "y":
    sigma_value = float(input("Enter sigma clipping value (1 or 2): ").strip())
else:
    sigma_value = 2

feh = df_snr[f'fe_h_ddpayne_{run}']
feh_clipped = sigma_clip(feh, sigma=sigma_value, masked=False)  # 1 or 2 based on the anser

unique_indices4 = df_data1.loc[df_data1[f'fe_h_ddpayne_{run}'].isin(feh_clipped)].index
len(unique_indices4)

# Filter the dataframe based on the star indices
df_sigma = df_data1[df_data1.index.isin(unique_indices4)].dropna(subset=[snr_col, f'fe_h_ddpayne_{run}'])

# Sort the dataframe by fe_h_ddpayne_4710 in ascending order
df_sorted4 = df_sigma.sort_values(f'fe_h_ddpayne_{run}')

# Extract SNRATIO and fe_h_ddpayne_4710 values
snratio = df_sorted4[snr_col]
feh = df_sorted4[f'fe_h_ddpayne_{run}']

# Plot SNRATIO with fe_h_ddpayne_4710
plt.figure(figsize=(8, 4))
plt.scatter(feh, snratio, alpha=0.5)
plt.plot(feh, snratio)
plt.xlabel('[Fe/H]')
plt.ylabel('SNRATIO')

plt.axhline(y=19, color='black', linestyle='-')
plt.axhline(y=10, color='black', linestyle='-')
plt.axhline(y=5, color='black', linestyle='-')

print(f"SN vs FEH plot for {len(unique_indices4)} stars")

plot3_path = os.path.join(plots_dir, f"SN_FEH_{len(unique_indices4)}_sigma.png")
plt.savefig(plot3_path)
plt.show()


# Assuming you have the arrays indices_C_2, indices_Ni_2, indices_Si_2, indices_Ti_2, indices_Cr_2, and unique_indices4

# Find the intersection of indices_C_2 and unique_indices4
final_indices_C = np.intersect1d(indices_C_2, unique_indices4)

# Find the intersection of indices_Ni_2 and unique_indices4
final_indices_Ni = np.intersect1d(indices_Ni_2, unique_indices4)

# Find the intersection of indices_Si_2 and unique_indices4
final_indices_Si = np.intersect1d(indices_Si_2, unique_indices4)

# Find the intersection of indices_Ti_2 and unique_indices4
final_indices_Ti = np.intersect1d(indices_Ti_2, unique_indices4)

# Find the intersection of indices_Cr_2 and unique_indices4
final_indices_Cr = np.intersect1d(indices_Cr_2, unique_indices4)

# Find the intersection of indices_Mg_2 and unique_indices4
final_indices_Mg = np.intersect1d(indices_Mg_2, unique_indices4)

# Print the final indices for each element

# Print the final indices for Mg
print(f"Mg_index= [ {', '.join(map(str, final_indices_Mg))} ]")

# Print the final indices for C
print(f"C_index=[ {', '.join(map(str, final_indices_C))} ]")

# Print the final indices for Ni
print(f"Ni_index= [ {', '.join(map(str, final_indices_Ni))} ]")

# Print the final indices for Si
print(f"Si_index= [ {', '.join(map(str, final_indices_Si))} ]")

# Print the final indices for Ti
print(f"Ti_index= [ {', '.join(map(str, final_indices_Ti))} ]")

# Print the final indices for Cr
print(f"Cr_index=[ {', '.join(map(str, final_indices_Cr))} ]")


# Assuming unique_indices4 is your Int64Index object
# Convert to a NumPy array
unique_indices4_array = np.array(unique_indices4)

# Convert array to string with commas
unique_indices4_str = np.array2string(unique_indices4_array, separator=', ')

# Print the result
print(f"Fe_index= {unique_indices4_str}")


indices_dict = {
    "Fe": unique_indices4.tolist(),
    "C": final_indices_C.tolist(),
    "Mg": final_indices_Mg.tolist(),
    "Si": final_indices_Si.tolist(),
    "Ti": final_indices_Ti.tolist(),
    "Cr": final_indices_Cr.tolist(),
    "Ni": final_indices_Ni.tolist()
}

import json
import os

base_dir = os.path.dirname(os.path.abspath(__file__))
files_dir = os.path.join(base_dir, "Files")

output_path = os.path.join(files_dir, "element_indices.json")

with open(output_path, "w") as f:
    json.dump(indices_dict, f, indent=4)

print("\nElement indices saved to:", output_path)