#!/usr/bin/env python
# coding: utf-8

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import norm

# ------------------------------------------------
# STEP 1 — Load file from Step 2
# ------------------------------------------------

import os

import os
import sys

run = sys.argv[1]

base_dir = os.path.dirname(os.path.abspath(__file__))


file_path = os.path.join(base_dir, "Files", "2.csv")

df = pd.read_csv(file_path)

print("Loaded Step-2 output file:", file_path)
print("Number of stars in sample:", len(df))

# ------------------------------------------------
# STEP 2 — Ask run number
# ------------------------------------------------


rv_col = f'rv_ddpayne_{run}'
rv_err_col = f'rv_err_ddpayne_{run}'
logg_col = f'logg_ddpayne_{run}'
logg_gradcorr_col = f'logg_gradcorr_ddpayne_{run}'

# ------------------------------------------------
# STEP 3 — Plot RV distribution (optional)
# ------------------------------------------------

plot_choice = input("Plot RV distribution of initial sample? (y/n): ")

if plot_choice.lower() == 'y':

    mask = (~df[rv_col].isna()) & (~df[rv_err_col].isna())
    df_clean = df[mask]

    nstars = len(df_clean)

    plt.figure(figsize=(6,4))
    plt.hist(df_clean[rv_col], bins=10, alpha=0.7)

    plt.ylabel("Number of stars")
    plt.xlabel("RV (km/s)")
    plt.title("Initial Radial Velocity Distribution")

    filename = f"Plots/rv_hist_initial_stars.png"
    plt.savefig(filename)

    plt.show()

    print("RV histogram saved as:", filename)

# ------------------------------------------------
# STEP 4 — Logg separation plot
# ------------------------------------------------

plot_choice = input("Plot RV distribution separated by logg_gradcorr condition (>0.5)? (y/n): ")

if plot_choice.lower() == 'y':

    low_logg = df[df[logg_gradcorr_col] < 0.5]
    normal_logg = df[df[logg_gradcorr_col] >= 0.5]

    plt.figure(figsize=(6,4))

    plt.hist(normal_logg[rv_col], bins=10, alpha=0.7, label="logg ≥ 0.5")
    plt.hist(low_logg[rv_col], bins=10, alpha=0.7, label="logg < 0.5")

    plt.xlabel("RV (km/s)")
    plt.ylabel("Number of stars")
    plt.title("RV Distribution by logg_gradcorr")

    plt.legend()

    filename = "Plots/rv_hist_logg_split.png"
    plt.savefig(filename)

    plt.show()

    print("Logg separated RV histogram saved as:", filename)

# ------------------------------------------------
# STEP 5 — Print statistics
# ------------------------------------------------

print("\nStatistics")

print("Total stars:", len(df))

print("Stars with logg < 0.5:",
      df[df[logg_gradcorr_col] < 0.5].shape[0])

print("Stars with logg ≥ 0.5:",
      df[df[logg_gradcorr_col] >= 0.5].shape[0])

print("Stars with logg <0.5 AND valid RV:",
      df[(df[logg_gradcorr_col] < 0.5) & (~df[rv_col].isna())].shape[0])

# ------------------------------------------------
# STEP 6 — Apply logg filter 
# ------------------------------------------------

apply_logg = input("Apply logg_gradcorr > 0.5 filter? (y/n): ")

if apply_logg.lower() == 'y':

    df_1 = df[df[logg_gradcorr_col] > 0.5]

    output_file = "NGC1866_logg_filtered.csv"

    df_1.to_csv(output_file, index=False)

    print("Filtered sample saved:", output_file)

else:

    df_1 = df

# ------------------------------------------------
# STEP 7 — Plot RV distribution after logg filter
# ------------------------------------------------

plot_choice = input("Plot RV distribution after logg filter? (y/n): ")

if plot_choice.lower() == 'y':

    mask = (~df_1[rv_col].isna()) & (~df_1[rv_err_col].isna())
    df_clean = df_1[mask]

    nstars = len(df_clean)

    plt.figure(figsize=(6,4))
    plt.hist(df_clean[rv_col], bins=10)

    plt.ylabel("Number of stars")
    plt.xlabel("RV (km/s)")
    plt.title("RV Distribution after applying logg filter")

    filename = f"Plots/rv_hist_after_loggcut.png"
    plt.savefig(filename)

    plt.show()

    print("Post-logg RV histogram saved as:", filename)

# ------------------------------------------------
# STEP 8 - Prepare RV arrays
# ------------------------------------------------

rvs = df_1[rv_col].to_numpy()
rv_err = df_1[rv_err_col].to_numpy()

mask = (~np.isnan(rvs)) & (~np.isnan(rv_err))
rvs = rvs[mask]
rv_err = rv_err[mask]

mask_err = rv_err < 50

rvs = rvs[mask_err]
rv_err = rv_err[mask_err]

print("Stars used in RV analysis:", len(rvs))

# ------------------------------------------------
# STEP 9 - Ask RV plotting range
# ------------------------------------------------

rv_min = float(input("Enter RV minimum from histogram(250): "))
rv_max = float(input("Enter RV maximum from histogram(350): "))

x = np.linspace(rv_min, rv_max, 2000)

# ------------------------------------------------
# STEP 10 - Gaussian RV distribution
# ------------------------------------------------

dist_total = np.zeros_like(x)

for rv, err in zip(rvs, rv_err):

    g = np.exp(-(x-rv)**2/(2*err**2))

    dist_total += g

imax = np.argmax(dist_total)

rv_peak = x[imax]

half_max = dist_total[imax]/2

indices = np.where(dist_total >= half_max)[0]

rv_min_fwhm = x[indices[0]]
rv_max_fwhm = x[indices[-1]]

# ------------------------------------------------
# STEP 11 — Plot summed Gaussian RV distribution
# ------------------------------------------------

plt.figure(figsize=(6,4))

plt.plot(x, dist_total, 'r')

plt.axvline(rv_peak, linestyle='--', color='black')

plt.axvspan(rv_min_fwhm, rv_max_fwhm,
            color='lightblue', alpha=0.6)

plt.xlabel("RV (km/s)")
plt.ylabel("N")



plt.savefig("Plots/RV_distribution.png")
plt.show()

print("\nMean RV:", rv_peak)
print("Min RV:", rv_min_fwhm)
print("Max RV:", rv_max_fwhm)

# ------------------------------------------------
# STEP 12 — Final membership selection
# ------------------------------------------------

member_min = float(input("Enter minimum RV for members: "))
member_max = float(input("Enter maximum RV for members: "))

df_members = df_1[(df_1[rv_col] >= member_min) &
                  (df_1[rv_col] <= member_max)]

nstars = len(df_members)

filename = f"Files/Final_Members.txt"

df_members.to_csv(filename,
                  index=False,
                  sep=" ")

print("\nSample members saved to:", filename)

print("Number of  members after rv analysis:", nstars)