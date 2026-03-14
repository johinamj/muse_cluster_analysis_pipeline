#!/usr/bin/env python
# coding: utf-8

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import json
import os

# ------------------------------------------------
# Paths
# ------------------------------------------------

base_dir = os.path.dirname(os.path.abspath(__file__))
files_dir = os.path.join(base_dir, "Files")
plots_dir = os.path.join(base_dir, "Plots")

os.makedirs(plots_dir, exist_ok=True)

# ------------------------------------------------
# Load spectroscopic members
# ------------------------------------------------

df_members = pd.read_csv(
    os.path.join(files_dir,"Final_Members.txt"),
    delim_whitespace=True
)

# ------------------------------------------------
# Load indices from Step 5
# ------------------------------------------------

with open(os.path.join(files_dir,"element_indices.json")) as f:
    indices = json.load(f)

Fe_index = indices["Fe"]

# select cluster stars
df_selected = df_members.iloc[Fe_index]

ra_sel = df_selected["RA"]
dec_sel = df_selected["DEC"]

print("Number of cluster stars:", len(df_selected))

# ------------------------------------------------
# Ask photometric catalogue
# ------------------------------------------------

phot_file = input(
    "Enter HST catalogue filename (example: ngc1866_phot.dat): "
).strip()

df_catalog = pd.read_csv(
    os.path.join(files_dir, phot_file)
)

ra_all = df_catalog["RAdeg"]
dec_all = df_catalog["DEdeg"]

## ------------------------------------------------
# Ask MUSE catalogue
# ------------------------------------------------

muse_file = input(
    "Enter MUSE catalogue filename (example: ngc1866_ddpayne_apogee_4710_c_ni_cr.txt): "
).strip()

muse_df = pd.read_csv(
    os.path.join(files_dir, muse_file),
    sep=r"\s+",
    engine="python"
)

# ------------------------------------------------
# Remove misparsed stars
# ------------------------------------------------

# convert RA/DEC safely to numeric
muse_df["RA"] = pd.to_numeric(muse_df["RA"], errors="coerce")
muse_df["DEC"] = pd.to_numeric(muse_df["DEC"], errors="coerce")

# remove rows where RA/DEC could not be parsed
muse_clean = muse_df.dropna(subset=["RA","DEC"])

# ------------------------------------------------
# Sigma clipping (remove extreme outliers)
# ------------------------------------------------

ra_mean = muse_clean["RA"].mean()
dec_mean = muse_clean["DEC"].mean()

ra_std = muse_clean["RA"].std()
dec_std = muse_clean["DEC"].std()

muse_clean = muse_clean[
    (abs(muse_clean["RA"] - ra_mean) < 5*ra_std) &
    (abs(muse_clean["DEC"] - dec_mean) < 5*dec_std)
]

ra_muse = muse_clean["RA"]
dec_muse = muse_clean["DEC"]

# ------------------------------------------------
# Compute MUSE rectangle
# ------------------------------------------------

min_ra = ra_muse.min()
max_ra = ra_muse.max()

min_dec = dec_muse.min()
max_dec = dec_muse.max()

width = max_ra - min_ra
height = max_dec - min_dec

print("MUSE RA range:", min_ra, max_ra)
print("MUSE DEC range:", min_dec, max_dec)

# Plot
# ------------------------------------------------

plt.figure(figsize=(6,5))

# Photometric catalog stars
plt.scatter(
    ra_all,
    dec_all,
    color="blue",
    marker=".",
    s=2,
    alpha=0.3,
    label="HST stars"
)

# Stars analysed in this work
plt.scatter(
    ra_sel,
    dec_sel,
    color="red",
    s=30,
    label="This work"
)

# ------------------------------------------------
# MUSE rectangle
# ------------------------------------------------

rectangle = plt.Rectangle(
    (min_ra, min_dec),
    width,
    height,
    fill=False,
    edgecolor="black",
    linewidth=1,
    linestyle="dashed",
    label="MUSE field"
)

plt.gca().add_patch(rectangle)

plt.xlabel("RA (deg)")
plt.ylabel("Dec (deg)")

plt.gca().invert_xaxis()

plt.legend()

plt.tight_layout()

plot_path = os.path.join(plots_dir,"cluster.png")

plt.savefig(plot_path,dpi=300)

print("Saved:",plot_path)

plt.show()