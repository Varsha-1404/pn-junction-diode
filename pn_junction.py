import math
import os
import numpy as np


q_e = 1.60217663e-19
k_B = 1.380649e-23
eps_0 = 8.8541878e-14


def shockley_current(V, Is, n, T):
    Vt = (n * k_B * T) / q_e
    arg = np.clip(V / Vt, -100.0, 50.0)
    return Is * (np.exp(arg) - 1.0)


def saturation_current_at_temp(Is_300, Eg_eV, T):
    Eg_J = Eg_eV * q_e
    ratio = (T / 300.0) ** 3
    exponent = -(Eg_J / k_B) * ((1.0 / T) - (1.0 / 300.0))
    return Is_300 * ratio * math.exp(exponent)


def find_turn_on_voltage(V, I, target_mA=1.0):
    I_mA = I * 1000.0
    for i in range(len(V)):
        if I_mA[i] >= target_mA:
            return float(V[i])
    return float(V[-1])


def depletion_profile(Na, Nd, ni, eps_r, T, Va, x_um):
    eps = eps_r * eps_0
    Vt = (k_B * T) / q_e
    V_bi = Vt * math.log((Na * Nd) / (ni * ni))
    V_eff = max(V_bi - Va, 0.05)

    W_cm = math.sqrt((2.0 * eps / q_e) * ((Na + Nd) / (Na * Nd)) * V_eff)
    xp_cm = W_cm * (Nd / (Na + Nd))
    xn_cm = W_cm * (Na / (Na + Nd))
    xp_um = xp_cm * 1e4
    xn_um = xn_cm * 1e4

    rho = np.zeros_like(x_um)
    E = np.zeros_like(x_um)
    V = np.zeros_like(x_um)

    for i in range(len(x_um)):
        x_cm = x_um[i] * 1e-4
        if -xp_cm <= x_cm < 0.0:
            rho[i] = -q_e * Na
            E[i] = -(q_e * Na / eps) * (x_cm + xp_cm)
            V[i] = (q_e * Na / (2.0 * eps)) * ((x_cm + xp_cm) ** 2)
        elif 0.0 <= x_cm <= xn_cm:
            rho[i] = q_e * Nd
            E[i] = -(q_e * Nd / eps) * (xn_cm - x_cm)
            V[i] = V_eff - (q_e * Nd / (2.0 * eps)) * ((xn_cm - x_cm) ** 2)
        elif x_cm > xn_cm:
            V[i] = V_eff

    return V_bi, W_cm * 1e4, xp_um, xn_um, rho, E, V


def simulate_rectifier(t, V_in, V_on):
    V_half = np.zeros_like(V_in)
    V_full = np.zeros_like(V_in)
    for i in range(len(t)):
        if V_in[i] > V_on:
            V_half[i] = V_in[i] - V_on
        if abs(V_in[i]) > 2.0 * V_on:
            V_full[i] = abs(V_in[i]) - 2.0 * V_on
    return V_half, V_full


def save_summary(turn_on_mat, turn_on_temp, V_bi, W0, W_fwd, W_rev, xp0, xn0):
    os.makedirs("results", exist_ok=True)
    with open("results/diode_summary.csv", "w") as f:
        f.write("category,label,value\n")
        for name in turn_on_mat:
            f.write(f"turn_on_1mA_V,{name},{turn_on_mat[name]:.4f}\n")
        for T in turn_on_temp:
            f.write(f"Si_turn_on_1mA_V,T={T}K,{turn_on_temp[T]:.4f}\n")
        f.write(f"Si_junction,V_bi_V,{V_bi:.4f}\n")
        f.write(f"Si_junction,xp_0V_um,{xp0:.4f}\n")
        f.write(f"Si_junction,xn_0V_um,{xn0:.4f}\n")
        f.write(f"Si_junction,W_0V_um,{W0:.4f}\n")
        f.write(f"Si_junction,W_fwd_0.3V_um,{W_fwd:.4f}\n")
        f.write(f"Si_junction,W_rev_-3.0V_um,{W_rev:.4f}\n")


def check_physics():
    V = np.linspace(-0.2, 1.5, 1701)
    i_ge = shockley_current(V, 1e-6, 1.0, 300.0)
    i_si = shockley_current(V, 1e-12, 1.0, 300.0)
    i_gaas = shockley_current(V, 1e-18, 1.0, 300.0)

    assert abs(float(shockley_current(np.array([0.0]), 1e-12, 1.0, 300.0)[0])) < 1e-20
    v_ge = find_turn_on_voltage(V, i_ge, 1.0)
    v_si = find_turn_on_voltage(V, i_si, 1.0)
    v_gaas = find_turn_on_voltage(V, i_gaas, 1.0)
    assert v_ge < v_si < v_gaas

    i_si_250 = shockley_current(V, saturation_current_at_temp(1e-12, 1.12, 250.0), 1.0, 250.0)
    i_si_400 = shockley_current(V, saturation_current_at_temp(1e-12, 1.12, 400.0), 1.0, 400.0)
    assert find_turn_on_voltage(V, i_si_400, 1.0) < find_turn_on_voltage(V, i_si_250, 1.0)

    x_um = np.linspace(-1.0, 1.0, 401)
    V_bi, W0, xp0, xn0, _, _, _ = depletion_profile(1e16, 1e16, 1.5e10, 11.7, 300.0, 0.0, x_um)
    _, W_fwd, _, _, _, _, _ = depletion_profile(1e16, 1e16, 1.5e10, 11.7, 300.0, 0.3, x_um)
    _, W_rev, _, _, _, _, _ = depletion_profile(1e16, 1e16, 1.5e10, 11.7, 300.0, -3.0, x_um)

    assert 0.65 < V_bi < 0.75
    assert abs(xp0 - xn0) < 1e-6
    assert W_rev > W0 > W_fwd

    print(
        f"check passed: V_on(Ge/Si/GaAs)={v_ge:.3f}/{v_si:.3f}/{v_gaas:.3f} V, "
        f"V_bi={V_bi:.3f} V, W(fwd/0/rev)={W_fwd:.3f}/{W0:.3f}/{W_rev:.3f} um"
    )


def main():
    from plots import make_all_plots

    check_physics()

    V = np.linspace(-0.2, 1.4, 1601)
    materials = {
        "Ge (Eg=0.67 eV)": 1e-6,
        "Si (Eg=1.12 eV)": 1e-12,
        "GaAs (Eg=1.42 eV)": 1e-18,
    }
    iv_materials = {}
    turn_on_mat = {}
    for name in materials:
        I = shockley_current(V, materials[name], 1.0, 300.0)
        iv_materials[name] = I
        turn_on_mat[name] = find_turn_on_voltage(V, I, 1.0)

    temps = [250, 300, 350, 400]
    iv_temps = {}
    turn_on_temp = {}
    for T in temps:
        Is_T = saturation_current_at_temp(1e-12, 1.12, float(T))
        I_T = shockley_current(V, Is_T, 1.0, float(T))
        iv_temps[T] = I_T
        turn_on_temp[T] = find_turn_on_voltage(V, I_T, 1.0)

    x_um = np.linspace(-1.0, 1.0, 501)
    V_bi, W0, xp0, xn0, rho0, E0, pot0 = depletion_profile(1e16, 1e16, 1.5e10, 11.7, 300.0, 0.0, x_um)
    _, W_fwd, _, _, _, _, _ = depletion_profile(1e16, 1e16, 1.5e10, 11.7, 300.0, 0.3, x_um)
    _, W_rev, _, _, _, _, _ = depletion_profile(1e16, 1e16, 1.5e10, 11.7, 300.0, -3.0, x_um)
    bias_widths = {"Forward (+0.3 V)": W_fwd, "Zero (0 V)": W0, "Reverse (-3.0 V)": W_rev}

    t = np.linspace(0.0, 0.04, 1000)
    V_in = 5.0 * np.sin(2.0 * math.pi * 50.0 * t)
    V_half, V_full = simulate_rectifier(t, V_in, 0.7)

    save_summary(turn_on_mat, turn_on_temp, V_bi, W0, W_fwd, W_rev, xp0, xn0)
    make_all_plots(V, iv_materials, iv_temps, x_um, rho0, E0, pot0, bias_widths, t, V_in, V_half, V_full)

    for name in turn_on_mat:
        print(f"{name}: V_on(1 mA) = {turn_on_mat[name]:.3f} V")
    for T in temps:
        print(f"Si at {T} K: V_on(1 mA) = {turn_on_temp[T]:.3f} V")
    print(f"rectifier peaks: Vin={np.max(V_in):.2f} V, half={np.max(V_half):.2f} V, full={np.max(V_full):.2f} V")


if __name__ == "__main__":
    main()
