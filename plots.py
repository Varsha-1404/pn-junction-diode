import os
import numpy as np
import matplotlib.pyplot as plt


def plot_iv_curves(V, iv_materials, iv_temps):
    os.makedirs("figures", exist_ok=True)
    fig, axes = plt.subplots(1, 2, figsize=(9.8, 4.4), sharey=True)

    colors_m = ["#ff7f0e", "#1f77b4", "#2ca02c"]
    names = list(iv_materials.keys())
    for i in range(len(names)):
        name = names[i]
        axes[0].plot(V, iv_materials[name] * 1000.0, color=colors_m[i], linewidth=2.0, label=name)
    axes[0].set_title("Diode I-V by Material (T = 300 K)")
    axes[0].set_xlabel("Voltage V (V)")
    axes[0].set_ylabel("Current I (mA)")
    axes[0].set_xlim(-0.2, 1.35)
    axes[0].set_ylim(-1.0, 30.0)
    axes[0].legend(loc="upper left", fontsize=8)
    axes[0].grid(True, alpha=0.3)

    colors_t = ["#1f77b4", "#2ca02c", "#ff7f0e", "#d62728"]
    temps = list(iv_temps.keys())
    for i in range(len(temps)):
        T = temps[i]
        axes[1].plot(V, iv_temps[T] * 1000.0, color=colors_t[i], linewidth=2.0, label=f"T = {T} K")
    axes[1].set_title("Silicon Diode I-V vs Temperature")
    axes[1].set_xlabel("Voltage V (V)")
    axes[1].set_xlim(0.2, 1.0)
    axes[1].set_ylim(-1.0, 30.0)
    axes[1].legend(loc="upper left", fontsize=8)
    axes[1].grid(True, alpha=0.3)

    fig.tight_layout()
    fig.savefig("figures/diode_iv_curves.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def plot_junction_profile(x_um, rho, E, pot, bias_widths):
    os.makedirs("figures", exist_ok=True)
    fig, axes = plt.subplots(3, 1, figsize=(8.5, 7.2), sharex=True)

    axes[0].plot(x_um, rho, color="#9467bd", linewidth=2.0)
    axes[0].set_ylabel("Charge (C/cm^3)")
    axes[0].set_title("Abrupt Silicon p-n Junction Profile at Equilibrium (Na = Nd = 1e16 cm^-3)")
    axes[0].grid(True, alpha=0.3)

    axes[1].plot(x_um, E / 1000.0, color="#d62728", linewidth=2.0)
    axes[1].set_ylabel("E-field (kV/cm)")
    axes[1].grid(True, alpha=0.3)

    axes[2].plot(x_um, pot, color="#1f77b4", linewidth=2.0)
    axes[2].set_ylabel("Potential (V)")
    axes[2].set_xlabel("Position x (micrometer)")
    axes[2].grid(True, alpha=0.3)

    lines = ["Depletion width W:"]
    for key in bias_widths:
        lines.append(f"{key} = {bias_widths[key]:.3f} um")
    axes[2].text(0.02, 0.92, "\n".join(lines), transform=axes[2].transAxes, fontsize=8.5, va="top", bbox=dict(facecolor="white", alpha=0.9, edgecolor="lightgray"))

    fig.tight_layout()
    fig.savefig("figures/junction_profile.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def plot_rectifier(t, V_in, V_half, V_full):
    os.makedirs("figures", exist_ok=True)
    t_ms = t * 1000.0
    fig, axes = plt.subplots(2, 1, figsize=(9.0, 5.5), sharex=True, sharey=True)

    axes[0].plot(t_ms, V_in, color="gray", linestyle="--", linewidth=1.3, label="AC input (5 V peak, 50 Hz)")
    axes[0].plot(t_ms, V_half, color="#1f77b4", linewidth=2.0, label="Half-wave output (1 diode drop)")
    axes[0].set_ylabel("Voltage (V)")
    axes[0].set_title("Half-Wave Rectifier")
    axes[0].legend(loc="upper right", fontsize=8)
    axes[0].grid(True, alpha=0.3)

    axes[1].plot(t_ms, V_in, color="gray", linestyle="--", linewidth=1.3, label="AC input (5 V peak, 50 Hz)")
    axes[1].plot(t_ms, V_full, color="#d62728", linewidth=2.0, label="Full-wave output (2 diode drops)")
    axes[1].set_ylabel("Voltage (V)")
    axes[1].set_xlabel("Time (ms)")
    axes[1].set_title("Full-Wave Bridge Rectifier")
    axes[1].legend(loc="upper right", fontsize=8)
    axes[1].grid(True, alpha=0.3)

    fig.tight_layout()
    fig.savefig("figures/rectifier_ac.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def make_all_plots(V, iv_materials, iv_temps, x_um, rho, E, pot, bias_widths, t, V_in, V_half, V_full):
    plot_iv_curves(V, iv_materials, iv_temps)
    plot_junction_profile(x_um, rho, E, pot, bias_widths)
    plot_rectifier(t, V_in, V_half, V_full)
