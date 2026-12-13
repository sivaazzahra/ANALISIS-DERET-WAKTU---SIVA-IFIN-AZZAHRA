# RegARIMA vs Double Exponential Smoothing: Konsumsi Beras Bojonegoro

Proyek akhir Analisis Deret Waktu (A). Siva Ifin Azzahra, 24083010121, Sains Data, UPN "Veteran" Jawa Timur.

**Poster:** [poster/Poster_Final_A1.pdf](poster/Poster_Final_A1.pdf)

![Poster](poster/Poster_Final_A1.png)

## Data
36 bulan (Jan 2021 - Des 2023), satuan ton, sumber BPS Kabupaten Bojonegoro.
Latih: Jan 2021 - Jun 2023. Uji: Jul - Des 2023.

## Hasil pada data uji
| Model | MAE | RMSE | MASE |
|---|---|---|---|
| RegARIMA-B (step + tren) | 0,57 | 0,63 | 0,02 |
| Random Forest | 7,88 | 8,75 | 0,33 |
| RegARIMA-A (step) | 9,42 | 10,43 | 0,39 |
| DES disesuaikan | 9,75 | 10,80 | 0,41 |
| Naif | 19,17 | 21,27 | 0,80 |
| DES (Holt) | 65,47 | 72,75 | 2,74 |

## Menjalankan
    pip install -r requirements.txt
    python analisis_final.py
    playwright install chromium
    python poster/buat_poster.py

Font poster: Lora dan Carlito (tanpa keduanya, tata letak dapat bergeser).

## Isi
- `data/` dataset
- `analisis_final.py`, `notebook/` kode analisis
- `figures/`, `hasil/` grafik dan tabel
- `poster/` poster final
- `arsip/` Progres 1 dan 2

## Keterbatasan
Satu deret, satu periode uji 6 bulan, dan hanya 6 data latih setelah patahan.
