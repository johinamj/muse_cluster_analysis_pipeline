#!/usr/bin/env python
# coding: utf-8

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import json
import os

from astropy.coordinates import SkyCoord
import astropy.units as u

# ------------------------------------------------
# Paths
# ------------------------------------------------

base_dir = os.path.dirname(os.path.abspath(__file__))
files_dir = os.path.join(base_dir, "Files")
plots_dir = os.path.join(base_dir, "Plots")

os.makedirs(plots_dir, exist_ok=True)

import sys

run = sys.argv[1]
# ------------------------------------------------
# Load spectroscopic sample
# ------------------------------------------------

data = pd.read_csv(
    os.path.join(files_dir,"Final_Members.txt"),
    delim_whitespace=True
)

# ------------------------------------------------
# Load indices from Step 5
# ------------------------------------------------

with open(os.path.join(files_dir,"element_indices.json")) as f:
    indices = json.load(f)

Fe_index = indices["Fe"]

final_sample = data.iloc[Fe_index].copy()

print("Number of spectroscopic stars:", final_sample.shape[0])

# ------------------------------------------------
# Ask if photometric catalog is available
# ------------------------------------------------

phot_available = input("Is photometric catalogue available? (y/n): ").lower()

if phot_available != "y":
    print("Skipping CMD step.")
    exit()

catalog_name = input("Enter photometric catalogue filename (example: ngc1866_phot.dat): ")

data2 = pd.read_csv(os.path.join(files_dir, catalog_name)
)

print("Crossmatching final sample with photometric catalogue")

# ------------------------------------------------
# Sky coordinate matching
# ------------------------------------------------

coords1 = SkyCoord(
    ra=final_sample['RA'].values*u.degree,
    dec=final_sample['DEC'].values*u.degree
)

coords2 = SkyCoord(
    ra=data2['RAdeg'].values*u.degree,
    dec=data2['DEdeg'].values*u.degree
)

idx, d2d, _ = coords1.match_to_catalog_sky(coords2)

match_mask = d2d < 1*u.arcsec

matched_final = final_sample[match_mask].reset_index(drop=True)
matched_data2 = data2.iloc[idx[match_mask]].reset_index(drop=True)

common_stars = pd.concat([matched_final, matched_data2], axis=1)

print("Number of matches:", len(common_stars))



# ------------------------------------------------
# Compute colors
# ------------------------------------------------

color_index  = common_stars['F438W'] - common_stars['F814W']
color_index2 = data2['F438W'] - data2['F814W']

magnitude_814W = common_stars['F814W']
M2 = data2['F814W']

# ------------------------------------------------
# Create figure
# ------------------------------------------------

plt.figure(figsize=(14,6))

gs = plt.GridSpec(1,2,width_ratios=[2,2.3])

# ------------------------------------------------
# CMD panel
# ------------------------------------------------

plt.subplot(gs[0])

plt.scatter(color_index2, M2,
            s=2,
            alpha=0.03,
            color='red')

sc = plt.scatter(color_index,
                 magnitude_814W,
                 s=40,
                 marker="*",
                 c=common_stars[f'fe_h_ddpayne_{run}'],
                 cmap='viridis',
                 vmin=-0.8,
                 vmax=-0.1)

plt.xlabel('F438W - F814W')
plt.ylabel('F814W')

plt.ylim(12,29)
plt.xlim(-1,4)

plt.gca().invert_yaxis()
plt.grid(False)

# ------------------------------------------------
# HR diagram panel
# ------------------------------------------------

plt.subplot(gs[1])

plt.scatter(common_stars[f'teff_ddpayne_{run}'],
            common_stars[f'logg_ddpayne_{run}'],
            c=common_stars[f'fe_h_ddpayne_{run}'],
            cmap='viridis',
            vmin=-0.8,
            vmax=-0.1,
            marker="*",
            s=60)

plt.colorbar(label='[Fe/H]')

plt.xlim(7000,4000)
plt.ylim(4.5,1)

plt.xlabel(r'T$_{\mathrm{eff}}$ (K)')
plt.ylabel('log g')

plt.grid(False)

# ------------------------------------------------
# Layout
# ------------------------------------------------

plt.tight_layout()

plot_path = os.path.join(plots_dir,"cmd_with_teff.png")

plt.savefig(plot_path,dpi=300)

print("Saved:",plot_path)

plt.show()