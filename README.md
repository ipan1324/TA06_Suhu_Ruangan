# TA-06 – Simulasi Sistem Dinamik: Suhu Ruangan Berpendingin Udara (AC)

Mata Praktikum Pemodelan dan Simulasi – Modul 6 (Dynamic System Modelling)

## Model
ODE orde satu (neraca energi, *lumped*):

    C dT/dt = UA (T_out - T) + Q_int - u(t) Q_max

| Simbol | Arti | Nilai |
|---|---|---|
| C | kapasitas panas efektif | 2,0e5 J/K |
| UA | konduktansi termal | 50 W/K |
| Q_max | daya pendinginan maksimum AC | 1500 W |
| T_out | suhu luar (disturbance) | 32 °C |
| Q_int | beban internal (disturbance) | 300 W |
| u(t) | persen daya AC (sinyal kontrol) | 0 – 1 |

Steady state: `T_ss = T_out + (Q_int - u*Q_max)/UA`

## Cara menjalankan
```bash
pip install -r requirements.txt
python simulasi_suhu_ruangan.py   # simulasi + 6 grafik di folder output/
python gambar_diagram.py          # diagram sistem
```

## Keluaran
- `output/0_diagram_sistem.png` – diagram sistem
- `output/1_steady_state.png` – steady state beberapa nilai u
- `output/2_respon_step.png` – respons step
- `output/3_respon_impulse.png` – respons impuls
- `output/4_respon_ramp.png` – respons ramp
- `output/5_respon_sinusoida.png` – respons sinusoida
- `output/6_respon_gangguan.png` – respons terhadap gangguan
