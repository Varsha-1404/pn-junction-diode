import csv
import math
import os
import numpy as np
import matplotlib.pyplot as plt


q_e = 1.60217663e-19
k_B = 1.380649e-23
T_room = 300.0
Vt_ideal = (k_B * T_room) / q_e


def load_diode_csv(path):
    vs = []
    cs = []
    with open(path, "r", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        next(reader)
        for row in reader:
            if len(row) >= 2 and row[0].strip() != "" and row[1].strip() != "":
                vs.append(float(row[0]))
                cs.append(float(row[1]))
    return np.array(vs), np.array(cs)


def fit_real_shockley(V, I):
    mask = (I > 1e-6) & (I < 2e-3)
    if np.sum(mask) < 5:
        mask = I > 1e-6
    Vf = V[mask]
    lnI = np.log(I[mask])
    slope, intercept = np.polyfit(Vf, lnI, 1)
    n_fit = 1.0 / (slope * Vt_ideal)
    Is_fit = math.exp(intercept)
    return n_fit, Is_fit


def main():
    diodes = [
        ("1N34A (Ge)", "data/1N34A_DO35.csv"),
        ("1N4148 (Si signal)", "data/1N4148.csv"),
        ("1N4007 (Si rectifier)", "data/1N4007.csv"),
    ]

    os.makedirs("results", exist_ok=True)
    os.makedirs("figures", exist_ok=True)
    fig, axes = plt.subplots(1, 3, figsize=(12.2, 4.3), sharey=True)

    with open("results/experiment_comparison.csv", "w") as out:
        out.write("diode,n_points,fitted_ideality_n,fitted_Is_A,max_I_mA\n")

        for idx in range(len(diodes)):
            label, path = diodes[idx]
            V, I = load_diode_csv(path)
            n_fit, Is_fit = fit_real_shockley(V, I)

            v_anchor = float(V[0])
            i_anchor = float(I[0])
            Is_ideal = i_anchor / (math.exp(v_anchor / Vt_ideal) - 1.0)

            V_line = np.linspace(float(np.min(V)), float(np.max(V)), 200)
            I_ideal = Is_ideal * (np.exp(np.clip(V_line / Vt_ideal, -50, 50)) - 1.0)
            I_fit = Is_fit * (np.exp(np.clip(V_line / (n_fit * Vt_ideal), -50, 50)) - 1.0)

            ax = axes[idx]
            ax.semilogy(V, I * 1000.0, "o", color="#1f77b4", markersize=4.5, label="Measured lab data")
            ax.semilogy(V_line, I_ideal * 1000.0, "--", color="#7f7f7f", linewidth=1.8, label="Ideal Shockley (n = 1.0)")
            ax.semilogy(V_line, I_fit * 1000.0, "-", color="#d62728", linewidth=2.0, label=f"Fitted Shockley (n = {n_fit:.2f})")
            ax.set_title(label)
            ax.set_xlabel("Voltage V (V)")
            ax.set_ylim(5e-4, 60.0)
            ax.legend(loc="lower right", fontsize=7.5)
            ax.grid(True, which="both", alpha=0.3)
            if idx == 0:
                ax.set_ylabel("Current I (mA, log scale)")

            out.write(f"{label},{len(V)},{n_fit:.3f},{Is_fit:.3e},{float(np.max(I) * 1000.0):.3f}\n")
            print(f"{label}: n = {n_fit:.3f}, Is = {Is_fit:.3e} A, points = {len(V)}")
            assert n_fit > 1.0

    fig.suptitle("Ideal Shockley Theory vs Bench-Measured Diodes (dvhx/spice-diode-model-js)", fontsize=11)
    fig.tight_layout()
    fig.savefig("figures/theory_vs_experiment.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
