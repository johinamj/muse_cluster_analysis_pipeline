#!/usr/bin/env python
# coding: utf-8

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import json
import os
import sys

run = sys.argv[1]
# ------------------------------------------------
# Paths
# ------------------------------------------------

base_dir = os.path.dirname(os.path.abspath(__file__))

files_dir = os.path.join(base_dir, "Files")
plots_dir = os.path.join(base_dir, "Plots")

os.makedirs(plots_dir, exist_ok=True)

# ------------------------------------------------
# Load cluster data
# ------------------------------------------------

ab = pd.read_csv(
    os.path.join(files_dir, "Final_Members.txt"),
    delim_whitespace=True
)

# ------------------------------------------------
# Load indices from Step 5
# ------------------------------------------------

with open(os.path.join(files_dir, "element_indices.json")) as f:
    indices = json.load(f)

Mg_index = indices["Mg"]
Cr_index = indices["Cr"]
Ti_index = indices["Ti"]
Ni_index = indices["Ni"]
Si_index = indices["Si"]

# ------------------------------------------------
# Load literature data (stored in Files/)
# ------------------------------------------------


df  = pd.read_csv(os.path.join(files_dir,'Data.txt'), delim_whitespace=True)
df1 = pd.read_csv(os.path.join(files_dir,'New_New_LMC_barstars_Fe.dat'), delim_whitespace=True)
df2 = pd.read_csv(os.path.join(files_dir,'New_New_LMC_diskstars_Fe.dat'), delim_whitespace=True)
df3 = pd.read_csv(os.path.join(files_dir,'Results_NiFe.dat'), delim_whitespace=True)
df4 = pd.read_csv(os.path.join(files_dir,'lit_bar_Si.csv'), delim_whitespace=True)
df5 = pd.read_csv(os.path.join(files_dir,'lit_disk_Si.csv'), delim_whitespace=True)
df6 = pd.read_csv(os.path.join(files_dir,'carbon.txt'), delim_whitespace=True)

# ------------------------------------------------
# Plotting (YOUR ORIGINAL CODE)
# ------------------------------------------------
fig, ((ax1,ax2),(ax3,ax4),(ax5,ax6)) = plt.subplots(3, 2, figsize=(14,7))

fig.delaxes(ax5)   # removes the C/Fe panel

#az1 = df.plot(kind = 'line', x='FeH', y='MgFe', legend = False, color = 'black', ax=ax1)
df1.plot(kind = 'scatter', x='[FeI/H]', y='Mg1', color = 'orange', ax=ax1)
df2.plot(kind = 'scatter', x='[FeI/H]', y='Mg1', color = 'skyblue', ax=ax1)

for i in Mg_index:
    ax1.scatter(ab[f'fe_h_ddpayne_{run}'][i], ab[f'mg_fe_ddpayne_{run}'][i], color='green', alpha=0.7)

ax1.set_xlabel ("[Fe/H]",fontsize=14)
ax1.set_ylabel("[Mg/Fe]",fontsize=14)


df1.plot(kind = 'scatter', x = '[FeI/H]', y = 'Cr1', color = 'orange', ax=ax2)
df2.plot(kind = 'scatter', x = '[FeI/H]', y = 'Cr1', color = 'skyblue', ax=ax2)

for i in Cr_index:
    ax2.scatter(ab[f'fe_h_ddpayne_{run}'][i], ab[f'cr_fe_ddpayne_{run}'][i], color='green', alpha=0.7)

ax2.set_xlabel("[Fe/H]",fontsize=14)
ax2.set_ylabel("[Cr/Fe]",fontsize=14)


df1.plot(kind = 'scatter', x = '[FeI/H]', y = 'Ti1', color = 'orange', ax=ax3)
df2.plot(kind = 'scatter', x = '[FeI/H]', y = 'Ti1', color = 'skyblue', ax=ax3)

for i in Ti_index:
    ax3.scatter(ab[f'fe_h_ddpayne_{run}'][i], ab[f'ti_fe_ddpayne_{run}'][i], color='green', alpha=0.7)

ax3.set_xlabel("[Fe/H]",fontsize=14)
ax3.set_ylabel("[Ti/Fe]",fontsize=14)


df1.plot(kind = 'scatter', x = '[FeI/H]', y = 'Ni1', color = 'orange', ax=ax4)
df2.plot(kind = 'scatter', x = '[FeI/H]', y = 'Ni1', color = 'skyblue', ax=ax4)

for i in Ni_index:
    ax4.scatter(ab[f'fe_h_ddpayne_{run}'][i], ab[f'ni_fe_ddpayne_{run}'][i], color='green', alpha=0.7)

ax4.set_xlabel("[Fe/H]",fontsize=14)
ax4.set_ylabel("[Ni/Fe]",fontsize=14)


df4.plot(kind = 'scatter', x='[FeI/H]', y='Si1', color = 'orange', ax=ax6)
df5.plot(kind = 'scatter', x='[FeI/H]', y='Si1', color = 'skyblue', ax=ax6)

for i in Si_index:
    ax6.scatter(ab[f'fe_h_ddpayne_{run}'][i], ab[f'si_fe_ddpayne_{run}'][i], color='green', alpha=0.7)

ax6.set_xlabel ("[Fe/H]",fontsize=14)
ax6.set_ylabel("[Si/Fe]",fontsize=14)


for ax in fig.get_axes():
    ax.set_xlim(left=-1,right=0.2)
    ax.set_ylim(bottom=-1.5,top=1.5)

fig.tight_layout()

# move Si panel AFTER tight_layout so it stays centered
ax6.set_position([0.28, 0.08, 0.48, 0.25])

for i in Si_index:
    ax6.scatter(ab[f'fe_h_ddpayne_{run}'][i], ab[f'si_fe_ddpayne_{run}'][i], color='green', alpha=0.7)

ax6.set_xlabel ("[Fe/H]",fontsize=14)
ax6.set_ylabel("[Si/Fe]",fontsize=14)


for ax in fig.get_axes():
    ax.set_xlim(left=-1,right=0.2)
    ax.set_ylim(bottom=-1.5,top=1.5)
    ax.set_yticks([-1, 0, 1])



# ------------------------------------------------
# Save figure
# ------------------------------------------------



plot_path = os.path.join(plots_dir, "literature_comparison.png")

plt.savefig(plot_path, dpi=300, bbox_inches='tight')

print("Saved:", plot_path)

plt.show()