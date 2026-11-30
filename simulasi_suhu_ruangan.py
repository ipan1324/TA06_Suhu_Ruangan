"""
TA-06 Pemodelan dan Simulasi - Modul 6: Dynamic System Modelling
Studi kasus : Dinamika suhu ruangan berpendingin udara (AC)
Model       : ODE orde satu (neraca energi, lumped)

    C dT/dt = UA (T_out - T) + Q_int - u(t) Q_max

Metode numerik: Euler maju.
Jalankan    : python simulasi_suhu_ruangan.py
Keluaran    : grafik PNG di folder output/ dan ringkasan angka di terminal.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")           # aman dijalankan tanpa layar
import matplotlib.pyplot as plt

# ------------------------------------------------------------------ parameter
C      = 2.0e5     # kapasitas panas efektif ruangan  [J/K]
UA     = 50.0      # konduktansi termal selubung      [W/K]
Q_MAX  = 1500.0    # daya pendinginan maksimum AC     [W]
T_OUT  = 32.0      # suhu luar                        [C]
Q_INT  = 300.0     # beban panas internal             [W]
T0     = 32.0      # suhu awal                        [C]
U0     = 0.2       # daya AC titik kerja (T_ss = 32 C)[-]
DT     = 10.0      # langkah waktu                    [s]
T_END  = 21600.0   # lama simulasi (6 jam)            [s]
TAU    = C / UA    # konstanta waktu                  [s]

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
os.makedirs(OUT_DIR, exist_ok=True)

t = np.arange(0.0, T_END + DT, DT)


# ------------------------------------------------------------------ model
def t_steady(u, t_out=T_OUT, q_int=Q_INT):
    """Suhu steady state analitik untuk input konstan."""
    return t_out + (q_int - u * Q_MAX) / UA


def simulate(u, t_out=T_OUT, q_int=Q_INT, T_init=T0):
    """Integrasi Euler. u, t_out, q_int boleh skalar atau array (panjang = len(t))."""
    u = np.broadcast_to(u, t.shape)
    t_out = np.broadcast_to(t_out, t.shape)
    q_int = np.broadcast_to(q_int, t.shape)
    T = np.zeros_like(t)
    T[0] = T_init
    for i in range(1, len(t)):
        dTdt = (UA * (t_out[i-1] - T[i-1]) + q_int[i-1] - u[i-1] * Q_MAX) / C
        T[i] = T[i-1] + dTdt * DT
    return T


# ------------------------------------------------------------------ sinyal kontrol
T_ON = 600.0                                   # waktu sinyal diberikan [s]
u_step = np.where(t >= T_ON, 0.5, U0)          # step 0.2 -> 0.5
u_imp = np.full_like(t, U0)                    # impulse (pulsa 60 s, u = 1.0)
u_imp[(t >= T_ON) & (t < T_ON + 60)] = 1.0
u_ramp = np.clip(U0 + 1.0e-4 * (t - T_ON), U0, 0.5)   # ramp 0.2 -> 0.5 selama 3000 s
u_ramp[t < T_ON] = U0
P_SIN = 3600.0                                 # periode sinusoida [s]
u_sin = U0 + 0.1 * np.sin(2*np.pi*t/P_SIN)     # 0.2 +/- 0.1


def plot_io(fig_name, title, T, u, extra=None):
    fig, ax = plt.subplots(2, 1, figsize=(9, 6), sharex=True,
                           gridspec_kw={"height_ratios": [2, 1]})
    ax[0].plot(t/60, T, color="blue", label="Suhu ruangan T(t)")
    if extra:
        for y, lab in extra:
            ax[0].axhline(y, color="orange", ls="--", label=lab)
    ax[0].set_ylabel("Suhu T (°C)"); ax[0].set_title(title)
    ax[0].grid(True); ax[0].legend()
    ax[1].plot(t/60, u*100, color="red", ls="--")
    ax[1].set_ylabel("Daya AC u(t) (%)"); ax[1].set_xlabel("Waktu (menit)")
    ax[1].grid(True)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, fig_name), dpi=150)
    plt.close(fig)


def main():
    print(f"Konstanta waktu tau = C/UA = {TAU:.0f} s = {TAU/60:.1f} menit\n")

    # ---- 1. Steady state ------------------------------------------------
    fig, ax = plt.subplots(figsize=(9, 5))
    print("== 1. STEADY STATE ==")
    for uu, col in [(0.0, "tab:red"), (0.2, "tab:green"), (0.5, "tab:blue"), (0.4, "tab:purple")]:
        T = simulate(uu)
        Tss = t_steady(uu)
        ax.plot(t/60, T, color=col, label=f"u = {uu:.1f}  (T_ss = {Tss:.1f} °C)")
        ax.axhline(Tss, color=col, ls=":", lw=1)
        print(f"u = {uu:.1f}: T_ss analitik = {Tss:6.2f} C | T numerik (t=6 jam) = {T[-1]:6.2f} C")
    ax.set_xlabel("Waktu (menit)"); ax.set_ylabel("Suhu T (°C)")
    ax.set_title("Simulasi Steady State Suhu Ruangan (input konstan)")
    ax.grid(True); ax.legend(); fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "1_steady_state.png"), dpi=150); plt.close(fig)

    # ---- 2. Step --------------------------------------------------------
    T_step = simulate(u_step)
    tss = t_steady(0.5)
    plot_io("2_respon_step.png", "Respons Step: AC 20% → 50% pada t = 10 menit",
            T_step, u_step, [(tss, f"Steady state baru ({tss:.0f} °C)")])
    # pembanding solusi analitik: T = Tss + (T0 - Tss) exp(-(t-ton)/tau)
    T_ana = np.where(t >= T_ON, tss + (T0 - tss) * np.exp(-(t - T_ON) / TAU), T0)
    err = np.max(np.abs(T_step - T_ana))
    print("\n== 2. STEP ==")
    print(f"T(akhir) = {T_step[-1]:.3f} C | galat maks Euler vs analitik = {err:.4f} C")
    idx = int((T_ON + TAU) / DT)
    print(f"Pada t = ton + tau ({T_ON+TAU:.0f} s): numerik {T_step[idx]:.2f} C, "
          f"analitik {T_ana[idx]:.2f} C (63,2% menuju T_ss)")

    # ---- 3. Impulse -----------------------------------------------------
    T_imp = simulate(u_imp)
    plot_io("3_respon_impulse.png", "Respons Impuls: AC 100% selama 60 detik pada t = 10 menit",
            T_imp, u_imp, [(T0, "Suhu awal 32 °C")])
    print("\n== 3. IMPULSE ==")
    print(f"Suhu minimum = {T_imp.min():.3f} C pada t = {t[T_imp.argmin()]:.0f} s "
          f"(teori penurunan ~ {0.8*Q_MAX*60/C:.2f} K)")
    print(f"Suhu t=6 jam = {T_imp[-1]:.3f} C (kembali ke 32 C)")

    # ---- 4. Ramp --------------------------------------------------------
    T_ramp = simulate(u_ramp)
    plot_io("4_respon_ramp.png", "Respons Ramp: daya AC naik 20% → 50% (3000 detik)",
            T_ramp, u_ramp, [(tss, f"Steady state akhir ({tss:.0f} °C)")])
    print("\n== 4. RAMP ==")
    i_end = int((T_ON + 3000) / DT)
    print(f"T saat ramp selesai (t = {T_ON+3000:.0f} s) = {T_ramp[i_end]:.2f} C, "
          f"T akhir = {T_ramp[-1]:.2f} C")

    # ---- 5. Sinusoida ---------------------------------------------------
    T_sin = simulate(u_sin)
    plot_io("5_respon_sinusoida.png", "Respons Sinusoida: u(t) = 20% + 10% sin(2πt/3600)",
            T_sin, u_sin, [(T0, "Suhu rata-rata 32 °C")])
    w = 2*np.pi / P_SIN
    amp_teori = (0.1 * Q_MAX / UA) / np.sqrt(1 + (w*TAU)**2)
    lag_teori = np.degrees(np.arctan(w*TAU))
    mask = t > 3*TAU                                   # abaikan transien
    amp_num = (T_sin[mask].max() - T_sin[mask].min()) / 2
    # pergeseran fase dari waktu puncak (u dan -T berlawanan tanda)
    print("\n== 5. SINUSOIDA ==")
    print(f"w*tau = {w*TAU:.2f}")
    print(f"Amplitudo suhu: numerik {amp_num:.3f} K | teori {amp_teori:.3f} K")
    print(f"Pergeseran fase teori = {lag_teori:.1f} derajat")

    # ---- 6. Gangguan ----------------------------------------------------
    t_out_dist = np.where(t >= T_ON, 35.0, T_OUT)
    q_int_dist = np.where(t >= T_ON, 600.0, Q_INT)
    T_d1 = simulate(U0, t_out=t_out_dist)
    T_d2 = simulate(U0, q_int=q_int_dist)
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(t/60, T_d1, label="Gangguan T_out: 32 → 35 °C")
    ax.plot(t/60, T_d2, label="Gangguan Q_int: 300 → 600 W")
    ax.axhline(t_steady(U0, 35.0), color="tab:blue", ls=":", lw=1)
    ax.axhline(t_steady(U0, T_OUT, 600.0), color="tab:orange", ls=":", lw=1)
    ax.set_xlabel("Waktu (menit)"); ax.set_ylabel("Suhu T (°C)")
    ax.set_title("Respons terhadap Gangguan (AC tetap 20%)")
    ax.grid(True); ax.legend(); fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "6_respon_gangguan.png"), dpi=150); plt.close(fig)
    print("\n== 6. GANGGUAN ==")
    print(f"T_out 35 C  -> T_ss = {t_steady(U0, 35.0):.1f} C (numerik {T_d1[-1]:.2f})")
    print(f"Q_int 600 W -> T_ss = {t_steady(U0, T_OUT, 600.0):.1f} C (numerik {T_d2[-1]:.2f})")

    # ---- Tabel hitung manual (5 langkah Euler, u = 0.5) ------------------
    print("\n== TABEL EULER MANUAL (u = 0.5, T0 = 32 C, dt = 10 s) ==")
    print(" t(s) |   T(C)    | dT/dt (C/s) |  T(t+1) (C)")
    Tm = 32.0
    for k in range(6):
        d = (UA * (T_OUT - Tm) + Q_INT - 0.5 * Q_MAX) / C
        print(f"{k*10:5d} | {Tm:9.5f} | {d:11.6f} | {Tm + d*DT:10.5f}")
        Tm += d * DT


if __name__ == "__main__":
    main()
