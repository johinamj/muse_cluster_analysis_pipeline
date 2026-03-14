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
# Load data
# ------------------------------------------------

df = pd.read_csv(
    os.path.join(files_dir, "Final_Members.txt"),
    delim_whitespace=True
)

# Load indices from Step 5
with open(os.path.join(files_dir, "element_indices.json")) as f:
    indices = json.load(f)


C_index = indices["C"]
Mg_index = indices["Mg"]
Si_index = indices["Si"]
Ti_index = indices["Ti"]
Cr_index = indices["Cr"]
Ni_index = indices["Ni"]
Fe_index = indices["Fe"]

# ------------------------------------------------
# Load mean abundances from Step 6
# ------------------------------------------------

mean_table = pd.read_csv(os.path.join(files_dir, "Mean_Abundances.csv"))

mean_dict = dict(zip(mean_table["Element"], mean_table["Mean"]))

ref_vals = [
    mean_dict["C"],
    mean_dict["Mg"],
    mean_dict["Si"],
    mean_dict["Cr"],
    mean_dict["Ti"],
    mean_dict["Ni"],
   
]

# ------------------------------------------------
# GradCorr error model
# ------------------------------------------------

gradcorr_coefficients = {
    'stellarlabel': ['[Ca/Fe]', '[Ti/Fe]', '[Fe/H]', '[C/Fe]', '[Mg/Fe]', '[Ni/Fe]', '[Si/Fe]', '[Cr/Fe]'],
    'AX': [-0.9834, -0.991, -0.9746, -0.9891, -0.9862, -0.9925, -0.9886, -0.9835],
    'BX': [0.868, 0.856, 0.5823, 0.5737, 0.4486, 0.8681, 0.7546, 0.7855]
}

SNR = df["SNRATIO"]

for i in range(len(gradcorr_coefficients['stellarlabel'])):

    label = gradcorr_coefficients['stellarlabel'][i]
    AX = gradcorr_coefficients['AX'][i]
    BX = gradcorr_coefficients['BX'][i]

    df[label + "_err"] = np.power(10, AX * np.log10(SNR) + BX)

# ------------------------------------------------
# FIGURE 1 — Abundance vs Fe/H
# ------------------------------------------------

fig = plt.figure(figsize=(18,12))

elements = [
    ("C", C_index, "c_fe"),
    ("Mg", Mg_index, "mg_fe"),
    ("Si", Si_index, "si_fe"),
    ("Cr", Cr_index, "cr_fe"),
    ("Ti", Ti_index, "ti_fe"),
    ("Ni", Ni_index, "ni_fe")
]

for i,(label,idx,col) in enumerate(elements):

    ax = plt.subplot(2,3,i+1)

    for j in idx:

        ax.errorbar(
            df.loc[j, f"fe_h_ddpayne_{run}"],
            df.loc[j, f"{col}_ddpayne_{run}"],
            xerr=df.loc[j, "[Fe/H]_err"],
            yerr=df.loc[j, f"[{label}/Fe]_err"],
            fmt="o",
            color="blue",
            ecolor="grey",
            alpha=0.6
        )

    ax.axhline(0,color='black',linestyle='dotted')
    ax.axhline(ref_vals[i],color='green',linestyle='dashed')

    ax.set_xlabel("[Fe/H]",fontsize=14,fontweight="bold")
    ax.set_ylabel(f"[{label}/Fe]",fontsize=14,fontweight="bold")

    ax.set_xlim(-0.8,0.2)
    ax.set_ylim(-0.6,0.9)

plt.tight_layout()

plot_path = os.path.join(plots_dir,"abundance_vs_feh.png")

plt.savefig(plot_path,dpi=300)

print("Saved:",plot_path)

plt.show()

# ------------------------------------------------
# FIGURE 2 — Abundance vs Teff
# ------------------------------------------------

fig = plt.figure(figsize=(25,20))

def plot_panel(ax, index_list, ydata, yerr, ylabel):

    for i in index_list:

        ax.errorbar(
            df.loc[i, f"teff_ddpayne_{run}"],
            ydata[i],
            xerr=df.loc[i, f"teff_err_ddpayne_{run}"],
            yerr=yerr[i],
            fmt='o',
            color='blue',
            ecolor='grey',
            alpha=0.6
        )

    ax.set_xlabel("Teff",fontsize=16,fontweight="bold")
    ax.set_ylabel(ylabel,fontsize=16,fontweight="bold")

    ax.set_xlim(3000,9000)
    ax.set_ylim(-0.4,0.8)

    ax.axhline(0,color='black',linestyle='dotted')

# Top row
ax1 = plt.subplot(3,3,1)
plot_panel(ax1,C_index,df[f"c_fe_ddpayne_{run}"],df["[C/Fe]_err"],"[C/Fe]")

ax2 = plt.subplot(3,3,2)
plot_panel(ax2,Mg_index,df[f"mg_fe_ddpayne_{run}"],df["[Mg/Fe]_err"],"[Mg/Fe]")

ax3 = plt.subplot(3,3,3)
plot_panel(ax3,Si_index,df[f"si_fe_ddpayne_{run}"],df["[Si/Fe]_err"],"[Si/Fe]")

# Middle row
ax4 = plt.subplot(3,3,4)
plot_panel(ax4,Cr_index,df[f"cr_fe_ddpayne_{run}"],df["[Cr/Fe]_err"],"[Cr/Fe]")

ax5 = plt.subplot(3,3,5)
plot_panel(ax5,Ti_index,df[f"ti_fe_ddpayne_{run}"],df["[Ti/Fe]_err"],"[Ti/Fe]")

ax6 = plt.subplot(3,3,6)
plot_panel(ax6,Ni_index,df[f"ni_fe_ddpayne_{run}"],df["[Ni/Fe]_err"],"[Ni/Fe]")

# Bottom panel — Fe/H
ax7 = plt.subplot(3,3,8)

for i in Fe_index:

    ax7.errorbar(
        df.loc[i, f"teff_ddpayne_{run}"],
        df.loc[i, f"fe_h_ddpayne_{run}"],
        xerr=df.loc[i, f"teff_err_ddpayne_{run}"],
        yerr=df.loc[i, "[Fe/H]_err"],
        fmt='o',
        color='blue',
        ecolor='grey',
        alpha=0.6
    )

ax1.axhline(mean_dict["C"],  color='green', linestyle='dashed', linewidth=2)
ax2.axhline(mean_dict["Mg"], color='green', linestyle='dashed', linewidth=2)
ax3.axhline(mean_dict["Si"], color='green', linestyle='dashed', linewidth=2)
ax4.axhline(mean_dict["Cr"], color='green', linestyle='dashed', linewidth=2)
ax5.axhline(mean_dict["Ti"], color='green', linestyle='dashed', linewidth=2)
ax6.axhline(mean_dict["Ni"], color='green', linestyle='dashed', linewidth=2)
ax7.axhline(mean_dict["Fe"], color='green', linestyle='dashed', linewidth=2) 
   
ax7.set_xlabel("Teff",fontsize=16,fontweight="bold")
ax7.set_ylabel("[Fe/H]",fontsize=16,fontweight="bold")

ax7.set_xlim(3000,9000)
ax7.set_ylim(-0.8,0.4)

ax7.axhline(0,color='black',linestyle='dotted')

plt.tight_layout()

plot_path = os.path.join(plots_dir,"abundance_vs_teff.png")

plt.savefig(plot_path,dpi=300)

print("Saved:",plot_path)

plt.show()