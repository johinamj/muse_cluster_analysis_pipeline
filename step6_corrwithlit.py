import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os

# ------------------------------------------------
# Paths
# ------------------------------------------------
import sys

run = sys.argv[1]
base_dir = os.path.dirname(os.path.abspath(__file__))
files_dir = os.path.join(base_dir, "Files")
plots_dir = os.path.join(base_dir, "Plots")

os.makedirs(plots_dir, exist_ok=True)

# ------------------------------------------------
# Load this work abundances
# ------------------------------------------------

df_thiswork = pd.read_csv(os.path.join(files_dir,"Mean_Abundances.csv"))

print("\nMean abundances from this work:")
print(df_thiswork)

# ------------------------------------------------
# Ask if literature values exist
# ------------------------------------------------

lit_choice = input("\nDo literature values exist? (y/n): ").strip().lower()

if lit_choice != "y":
    print("Skipping literature comparison.")
    exit()

# ------------------------------------------------
# Ask literature values
# ------------------------------------------------

lit_values = []
lit_errors = []

print("\nEnter literature abundance values.")
print("Type NA if a value is not available.\n")

for element in df_thiswork["Element"]:

    val = input(f"{element} literature value: ")
    
    if val.lower() == "na":
        lit_values.append(np.nan)
        lit_errors.append(np.nan)
        continue

    err = input(f"{element} literature error: ")

    lit_values.append(float(val))
    lit_errors.append(float(err))

# ------------------------------------------------
# Combine dataframe
# ------------------------------------------------

df = pd.DataFrame({
    "Element": df_thiswork["Element"],
    "ThisWork": df_thiswork["Mean"],
    "ThisWork_err": df_thiswork["Std"],
    "Literature": lit_values,
    "Literature_err": lit_errors
})

# Remove elements with missing literature values
df_clean = df.dropna()

print("\nElements used in correlation:")
print(df_clean)

# ------------------------------------------------
# Correlation coefficient
# ------------------------------------------------

corr = df_clean["ThisWork"].corr(df_clean["Literature"])

print("\nCorrelation coefficient:", round(corr,3))

# ------------------------------------------------
# Plot
# ------------------------------------------------

plt.figure(figsize=(6,6))

plt.errorbar(
    df_clean["Literature"],
    df_clean["ThisWork"],
    xerr=df_clean["Literature_err"],
    yerr=df_clean["ThisWork_err"],
    fmt='o',
    capsize=4,
    alpha=0.8,color='red'
)

# Label points
for i, txt in enumerate(df_clean["Element"]):

    plt.text(
        df_clean["Literature"].iloc[i] + 0.01,
        df_clean["ThisWork"].iloc[i] + 0.01,
        txt
    )

# 1:1 line
x = np.linspace(-0.6,0.2,100)
plt.plot(x,x,'-')

plt.xlabel("Literature abundance ")
plt.ylabel("This work abundance ")
#plt.title("Abundance comparison with literature")

plot_path = os.path.join(plots_dir,"abundance_correlation_literature.png")

plt.savefig(plot_path,dpi=300)

print("\nPlot saved to:",plot_path)

plt.show()