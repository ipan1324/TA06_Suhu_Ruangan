"""Membuat diagram sistem (stock-flow) ruangan berpendingin udara."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

fig, ax = plt.subplots(figsize=(9, 4.8))
ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")

ax.add_patch(FancyBboxPatch((3.3, 1.5), 3.4, 2.8, boxstyle="round,pad=0.05",
                            fc="#dbeafe", ec="#1d4ed8", lw=2))
ax.text(5, 3.6, "RUANGAN", ha="center", fontsize=12, weight="bold")
ax.text(5, 3.0, "Stock: energi panas\n(suhu udara T, kapasitas C)", ha="center", fontsize=10)

def arrow(x1, y1, x2, y2, col):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", lw=2, color=col))

arrow(0.6, 3.2, 3.3, 3.2, "#dc2626")
ax.text(0.5, 3.45, "Panas luar (inflow)", fontsize=10, color="#dc2626")
ax.text(0.5, 2.55, "UA (T_out - T)\nT_out = disturbance", fontsize=9, color="#dc2626")

arrow(5, 5.4, 5, 4.3, "#dc2626")
ax.text(5.2, 4.75, "Q_int = beban internal\n(disturbance)", fontsize=9, color="#dc2626")

arrow(6.7, 2.7, 9.4, 2.7, "#16a34a")
ax.text(6.9, 3.0, "Panas dibuang AC (outflow)", fontsize=10, color="#16a34a")
ax.text(6.9, 2.1, "Q_ac = u(t) Q_max", fontsize=9, color="#16a34a")

ax.add_patch(FancyBboxPatch((7.5, 0.4), 2.2, 0.9, boxstyle="round,pad=0.05",
                            fc="#fef3c7", ec="#d97706", lw=2))
ax.text(8.6, 0.85, "AC (aktuator)\nu(t) = sinyal kontrol", ha="center", va="center", fontsize=9)
arrow(8.6, 1.3, 8.6, 2.6, "#d97706")

ax.add_patch(FancyBboxPatch((0.4, 0.4), 2.6, 0.9, boxstyle="round,pad=0.05",
                            fc="#ede9fe", ec="#7c3aed", lw=2))
ax.text(1.7, 0.85, "Sensor suhu (LT/TT)\nOutput: T(t)", ha="center", va="center", fontsize=9)
arrow(3.9, 1.5, 2.4, 1.3, "#7c3aed")

ax.set_title("Diagram Sistem Dinamik Suhu Ruangan Berpendingin Udara", fontsize=12)
fig.tight_layout()
fig.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)), "output", "0_diagram_sistem.png"), dpi=150)
