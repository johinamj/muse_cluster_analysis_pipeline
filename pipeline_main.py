import subprocess
import pandas as pd
import os
import matplotlib.pyplot as plt
import subprocess
import sys


# ------------------------------------------------
# Global pipeline parameters
# ------------------------------------------------

cluster_name = input("Enter cluster name (example: NGC1866): ").strip()

run = input("Enter Payne run number (example: 4710): ").strip()

print("\nCluster:", cluster_name)
print("Payne run:", run)
print()


# ------------------------------------------------
# Function for FeH vs SNR plot
# ------------------------------------------------

def plot_feh_vs_snr(df, run):

    feh_col = f"fe_h_ddpayne_{run}"
    snr_col = "SNRATIO"

    if feh_col not in df.columns:
        print(f"Column {feh_col} not found.")
        return

    if snr_col not in df.columns:
        print("Column SNRATIO_x not found.")
        return

    df_filtered = df.dropna(subset=[snr_col, feh_col])
    df_sorted = df_filtered.sort_values(feh_col)

    feh = df_sorted[feh_col]
    snr = df_sorted[snr_col]

    plt.figure(figsize=(8,4))

    plt.scatter(feh, snr, alpha=0.5)
    plt.plot(feh, snr)

    plt.xlabel("[Fe/H]")
    plt.ylabel("SNRATIO")

    plt.axhline(y=20, color="black")
    plt.axhline(y=10, color="black")
    plt.axhline(y=5, color="black")

    plt.title(f"SNR vs FeH (run {run})")

    os.makedirs("Plots", exist_ok=True)

    nrows = len(df_filtered)

    plot_path = f"Plots/feh_vs_snr_{run}_{nrows}.png"

    plt.savefig(plot_path)

    print("Plot saved to:", plot_path)

    plt.show()



def apply_initial_filters(input_file):

    df = pd.read_csv(input_file, sep=r"\s+", engine="python")

    initial_count = len(df)

    print("\n--- Step 2: Initial Filtering ---")
    print(f"Number of stars BEFORE filtering: {initial_count}")

    # Convert columns safely
    df["SNRATIO"] = pd.to_numeric(df["SNRATIO"], errors="coerce")
    df["MULTISTAR"] = df["MULTISTAR"].astype(str).str.lower().isin(["true","1"])

    # Apply conditions
    df_filtered = df[(df["MULTISTAR"] == False) & (df["SNRATIO"] > 10)]

    final_count = len(df_filtered)

    print(f"Number of stars AFTER filtering: {final_count}")
    print(f"Stars reduced from {initial_count} → {final_count}")

   # Save cleaned sample automatically as 2.csv

    output_name = "2.csv"

    os.makedirs("Files", exist_ok=True)

    output_path = os.path.join("Files", output_name)

    df_filtered.to_csv(output_path, index=False)

    print(f"\nFile saved as {output_name} in Files/")

    return output_path





# ------------------------------------------------
# Step 1: FITS → TEXT
# ------------------------------------------------



run_step1 = input("Step 1: Convert FITS to TEXT? (y/n): ").strip().lower()

if run_step1 == "y":

    subprocess.run([sys.executable, "step1_fits_to_text.py"])

    print("\nStep 1 completed.\n")

else:
    print("Skipping Step 1.\n")

# ------------------------------------------------
# Step 2: Initial Filtering
# ------------------------------------------------

run_step2 = input("Step 2: Apply multistar and SNR filtering? (y/n): ").strip().lower()

if run_step2 == "y":

    input_file = input("Enter catalog filename inside Files/: ").strip()

    file_path = os.path.join("Files", input_file)

    if os.path.exists(file_path):

        apply_initial_filters(file_path)

    else:
        print("File not found:", file_path)

else:
    print("Skipping Step 2.\n")


print("\nPipeline step 2 complete.\n")


# ------------------------------------------------
# Step 3–4: RV Analysis
# ------------------------------------------------

run_step3 = input("Step 3–4: Run RV analysis? (y/n): ").strip().lower()

if run_step3 == "y":

    #subprocess.run([sys.executable, "step3_4_rv.py"])
    subprocess.run([sys.executable, "step3_4_rv.py", run])

    print("\nStep 3–4 completed.\n")

else:
    print("Skipping Step 3–4.\n")
    
# ------------------------------------------------
# Step 5: Final Sample Filtering
# ------------------------------------------------

run_step5 = input("Step 5: Apply final sample filtering? (y/n): ").strip().lower()

if run_step5 == "y":

    subprocess.run([sys.executable, "step5_samplefiltering.py",run])

    print("\nStep 5 completed.\n")

else:
    print("Skipping Step 5.\n")  
    
    
    
# ------------------------------------------------
# Step 6: Compute mean abundances
# ------------------------------------------------

run_step6 = input("Step 6: Compute mean abundances? (y/n): ").strip().lower()

if run_step6 == "y":

    subprocess.run([sys.executable, "step6_mean.py",run])

    print("\nStep 6 completed.\n")

else:
    print("Skipping Step 6.\n")
    
    
# ------------------------------------------------
# Step 7: Abundance Plots
# ------------------------------------------------

run_step7 = input("Step 7: Generate abundance plots? (y/n): ").strip().lower()

if run_step7 == "y":

    subprocess.run([sys.executable, "step7_abundance_plots.py",run])

    print("\nStep 7 completed.\n")

else:
    print("Skipping Step 7.\n")   
    
    
# ------------------------------------------------
# Step 8: Correlation with literature
# ------------------------------------------------

run_step8 = input("Step 8: Compare abundances with literature? (y/n): ").strip().lower()

if run_step8 == "y":

    subprocess.run([sys.executable, "step6_corrwithlit.py"])

    print("\nStep 8 completed.\n")

else:
    print("Skipping Step 8.\n")
    
    
    
# ------------------------------------------------
# Step 9: Comparison with LMC literature stars
# ------------------------------------------------

run_step9 = input("Step 9: Compare cluster abundances with LMC literature stars? (y/n): ").strip().lower()

if run_step9 == "y":

    subprocess.run([sys.executable, "step9_lmc_literature_comparison.py",run])

    print("\nStep 9 completed.\n")

else:
    print("Skipping Step 9.\n")
    
# ------------------------------------------------
# Step 10: CMD + HR diagram with photometric crossmatch
# ------------------------------------------------

run_step10 = input(
    "Step 10: Crossmatch with photometric catalogue and plot CMD/HR diagram? (y/n): "
).strip().lower()

if run_step10 == "y":

    subprocess.run([sys.executable, "step10_cmd.py",run])

    print("\nStep 10 completed.\n")

else:
    print("Skipping Step 10.\n")
    
# ------------------------------------------------
# Step 11 — Spatial distribution of cluster stars
# ------------------------------------------------

run_step11 = input(
    "\nStep 11: Plot the spatial distribution of cluster stars? (y/n): "
).lower()

if run_step11 == "y":

    print("\nRunning Step 11...\n")

    subprocess.run(
        ["python", "step11_cluster.py"],
        check=True
    )

    print("\nStep 11 completed.")

else:
    print("Skipping Step 11.")
    
    
