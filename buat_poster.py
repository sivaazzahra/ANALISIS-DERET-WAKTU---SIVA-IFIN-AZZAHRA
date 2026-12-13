"""Membangun poster A1 (PDF + PNG). Jalankan setelah analisis_final.py."""
from pathlib import Path
import pandas as pd, qrcode
from playwright.sync_api import sync_playwright
P = Path(__file__).resolve().parent; R = P.parent
URL = 'https://github.com/sivaazzahra/ANALISIS-DERET-WAKTU---SIVA-IFIN-AZZAHRA'
qrcode.make(URL, border=1).save(P/'qr.png')
t = pd.read_csv(R/'hasil/tabel_evaluasi.csv', index_col=0)
ket = {'RegARIMA-B (step+tren)':('RegARIMA-B','step + tren, ARIMA(0,1,0)'), 'Random Forest':('Random Forest','pembanding tambahan'),
 'RegARIMA-A (step)':('RegARIMA-A','step saja'), 'DES-sesuai':('DES disesuaikan','patahan dikeluarkan dulu'),
 'Naif':('Naif','nilai terakhir'), 'DES':('DES (Holt)','data asli')}
f = lambda v: f'{v:.2f}'.replace('.', ',')
rows = ''.join(f'<tr class="{"win" if "B" in k else "des" if k=="DES" else ""}"><td><b>{ket[k][0]}</b><small>{ket[k][1]}</small></td><td>{f(r.MAE)}</td><td>{f(r.RMSE)}</td><td>{f(r.MASE)}</td></tr>' for k,r in t.iterrows())
sec = lambda n,j: f'<h2><i>{n}</i>{j}</h2>'
html = f'''<!doctype html><meta charset="utf-8"><style>
@page{{size:594mm 841mm;margin:0}} *{{box-sizing:border-box;margin:0;padding:0}}
body{{width:594mm;height:841mm;font:20pt/1.3 Carlito,sans-serif;color:#1d232b;background:#fbfaf6;display:flex;flex-direction:column}}
header{{background:#1f3f66;color:#fff;padding:12mm 22mm;display:flex;gap:12mm;align-items:center}}
header img{{width:44mm;height:44mm;border-radius:50%}} header div{{flex:1}}
h1{{font:700 50pt/1.12 Lora,serif}} header p{{font-size:25pt;margin-top:4mm}} .sub{{color:#f0d58c;font-style:italic}}
.lead{{background:#f1e3bb;padding:6mm 22mm;font:26pt/1.3 Lora,serif}} .lead b{{color:#a8322b}}
section{{padding:6mm 22mm 0}}
h2{{font:700 30pt Lora,serif;color:#1f3f66;border-bottom:1.2mm solid #1f3f66;padding-bottom:2mm;margin-bottom:4mm}} h2 i{{color:#d09a2c;font-style:normal;font-size:38pt;margin-right:5mm}}
h3{{font:700 25pt Lora,serif;color:#1f3f66;margin-bottom:2mm}}
.g{{display:grid;gap:12mm}} .c3{{grid-template-columns:1fr 1fr 1fr}} .c2{{grid-template-columns:1.35fr 1fr}}
img.fig{{width:100%;display:block}} .cap{{font-size:18pt;color:#555;margin-top:2mm}}
ul{{padding-left:8mm}} li{{margin-bottom:3mm}}
.eq{{font:italic 24pt Lora,serif;text-align:center;border-top:.4mm solid #bbb;border-bottom:.4mm solid #bbb;padding:4mm;margin-top:3mm}}
table{{width:100%;border-collapse:collapse;border-top:1mm solid #222;border-bottom:1mm solid #222}}
th,td{{padding:2mm;text-align:right;border-bottom:.3mm solid #ccc}} th:first-child,td:first-child{{text-align:left}}
td small{{display:block;font-size:17pt;color:#666}} .win{{background:#dde8f5;color:#1f3f66;font-weight:700}} .des{{color:#a8322b}}
footer{{margin-top:auto;background:#1f3f66;color:#fff;padding:6mm 22mm;font-size:19pt}}
.ref{{font-size:18pt;line-height:1.3}} .ref p{{margin-bottom:2mm;padding-left:7mm;text-indent:-7mm}} .qr{{width:42mm;float:right;margin:0 0 2mm 4mm}}
</style>
<header><img src="logo_upn.png"><div><h1>Perbandingan RegARIMA dan Double Exponential Smoothing untuk Peramalan Konsumsi Beras Bulanan Kabupaten Bojonegoro</h1>
<p class="sub">Apa yang terjadi pada ramalan ketika data tiba-tiba melonjak?</p><p><b>Siva Ifin Azzahra</b> (24083010121) · Sains Data, UPN “Veteran” Jawa Timur · Analisis Deret Waktu (A)</p></div><img src="logo_sd.png"></header>
<div class="lead">Pada enam bulan data uji, RegARIMA dengan intervensi level dan tren meleset rata-rata <b>0,57 ton</b> per bulan. DES meleset <b>65,47 ton</b>, atau <b>9,75 ton</b> jika patahannya disesuaikan lebih dulu.</div>
<section>{sec('01','Latar Belakang')}<div class="g c3">
<div><h3>Motivasi</h3>Ramalan kebutuhan beras membantu pemerintah daerah merencanakan stok dan pasokan.</div>
<div><h3>Masalah</h3>Kebutuhan konsumsi melonjak 616 ton pada Januari 2023. Model dapat keliru membaca lonjakan ini sebagai tren.</div>
<div><h3>Tujuan</h3>Membandingkan ketepatan RegARIMA dan DES pada periode uji yang sama dengan MAE, RMSE, dan MASE.</div></div></section>
<section>{sec('02','Data dan Karakteristik')}<div class="g c2"><div><img class="fig" src="../figures/data_aktual.svg"><p class="cap">Gambar 1. Konsumsi beras, Januari 2021 – Desember 2023. Sumber: BPS Kabupaten Bojonegoro.</p></div>
<ul><li>36 data bulanan, satuan ton, tanpa nilai hilang.</li><li>Naik dari 11.303 menjadi 12.030 ton (+6,43%).</li><li>Kenaikan bulanan berubah dari ±1,6 ton menjadi ±5,5 ton setelah patahan.</li>
<li>Data latih belum stasioner: ADF p = 0,93 dan KPSS p = 0,029.</li><li>Setelah beda pertama: ADF p &lt; 0,001 dan KPSS p ≥ 0,10, sehingga d = 1.</li></ul></div></section>
<section>{sec('03','Metode dan Rancangan Uji')}<div class="g c2"><ul>
<li><b>Pemisahan kronologis:</b> latih Jan 2021 – Jun 2023 (30 bulan), uji Jul – Des 2023 (6 bulan).</li>
<li><b>RegARIMA:</b> S<sub>t</sub> menangkap lompatan level, R<sub>t</sub> menangkap perubahan kemiringan. Orde dipilih dengan AIC.</li>
<li><b>DES (Holt):</b> diuji pada data asli dan pada data yang lompatannya sudah dikeluarkan.</li></ul>
<div><ul><li><b>Pembanding:</b> model naif dan Random Forest (lag selisih, rekursif).</li><li>Semua model meramal 6 bulan sekaligus dari Juni 2023.</li></ul>
<div class="eq">Y<sub>t</sub> = c + β₁S<sub>t</sub> + β₂R<sub>t</sub> + Z<sub>t</sub>,  (1 − B)Z<sub>t</sub> = ε<sub>t</sub></div></div></div></section>
<section>{sec('04','Hasil dan Pembahasan')}<div class="g c2"><div><img class="fig" src="../figures/aktual_vs_prediksi.svg"><p class="cap">Gambar 2. Nilai aktual dan ramalan pada data uji.</p></div>
<div><table><tr><th>Model</th><th>MAE</th><th>RMSE</th><th>MASE</th></tr>{rows}</table><p class="cap">Tabel 1. MAE dan RMSE dalam ton; makin kecil makin baik. Penyebut MASE: naif satu langkah pada data latih (termasuk lompatan).</p></div></div>
<div class="g c3" style="margin-top:6mm"><div><h3>Mengapa DES meleset?</h3>DES pada data asli menyerap lompatan ke dalam tren, sehingga ramalannya naik terlalu curam.</div>
<div><h3>Jika informasinya setara</h3>Galat DES turun dari 65,47 ke 9,75 ton. Pengetahuan tentang patahan menjelaskan sebagian besar selisih.</div>
<div><h3>Mengapa RegARIMA-B unggul?</h3>Model ini menangkap level (+610 ton) dan tambahan tren (+3,43 ton per bulan). Ljung–Box p = 0,998.</div></div></section>
<section><div class="g c3"><div>{sec('05','Kesimpulan')}Pada data dan periode uji ini, RegARIMA step + tren paling tepat.<br><br><b>Keterbatasan:</b> satu deret, satu periode uji 6 bulan, hanya 6 data latih setelah patahan, tanggal patahan ditetapkan setelah melihat data, dan deret yang sangat mulus.</div>
<div>{sec('06','Selanjutnya')}<ul><li>Validasi bergulir pada banyak titik awal dan horizon.</li><li>Menelusuri penyebab lompatan dan cara penyusunan angka konsumsi.</li><li>Menguji pada kabupaten lain dengan data lebih panjang.</li></ul></div>
<div>{sec('07','Pustaka dan Kode')}<div class="ref"><img class="qr" src="qr.png"><p>BPS Kabupaten Bojonegoro. Data neraca beras 2021–2023.</p><p>Hyndman, R. J., &amp; Athanasopoulos, G. (2021). <i>Forecasting: Principles and Practice</i> (3rd ed.). OTexts.</p><p>Hyndman, R. J., &amp; Koehler, A. B. (2006). Another look at measures of forecast accuracy. <i>Int. J. Forecasting, 22</i>(4), 679–688.</p><p>Huang, C., &amp; Petukhina, A. (2022). <i>Applied Time Series Analysis and Forecasting with Python</i>. Springer.</p><p>Kode: pindai QR (GitHub).</p></div></div></div></section>
<footer>Analisis Deret Waktu (A) · Program Studi Sains Data · UPN “Veteran” Jawa Timur</footer>'''
(P/'poster.html').write_text(html, encoding='utf-8')
with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_page(viewport={'width':2245,'height':3179})
    g.goto((P/'poster.html').as_uri(), wait_until='networkidle')
    print('tinggi isi:', g.evaluate("[...document.querySelectorAll('section')].pop().getBoundingClientRect().bottom"), 'footer:', g.evaluate("document.querySelector('footer').getBoundingClientRect().bottom"))
    g.pdf(path=str(P/'Poster_Final_A1.pdf'), prefer_css_page_size=True, print_background=True)
    g.screenshot(path=str(P/'Poster_Final_A1.png')); b.close()
