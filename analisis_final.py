# %% [markdown]
# # Progres 3 (Final): RegARIMA vs Double Exponential Smoothing
# Peramalan kebutuhan konsumsi beras bulanan Kabupaten Bojonegoro, 2021-2023.
# Siva Ifin Azzahra (24083010121)
# %%
import warnings; warnings.filterwarnings('ignore')
from pathlib import Path
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from statsmodels.tsa.statespace.sarimax import SARIMAX
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from statsmodels.tsa.stattools import adfuller, kpss
from statsmodels.stats.diagnostic import acorr_ljungbox
from sklearn.ensemble import RandomForestRegressor

ROOT = Path('.') if Path('data').exists() else Path('..')
df = pd.read_csv(ROOT/'data/Data_Neraca_Beras_Bojonegoro_2021_2023.csv', thousands=',')
df.index = pd.to_datetime(dict(year=df.Tahun, month=df.Bulan_No, day=1))
y = df['Konsumsi_Beras_Ton'].astype(float).asfreq('MS')
train, test = y[:'2023-06'], y['2023-07':]
assert len(y) == 36 and y.notna().all() and len(test) == 6
# %% [markdown]
# ## Stasioneritas (hanya data latih)
# %%
for nama, s in [('level', train), ('beda pertama', train.diff().dropna())]:
    print(f'{nama}: ADF p={adfuller(s)[1]:.4f} | KPSS p={kpss(s, nlags="auto")[1]:.4f}')
# %% [markdown]
# ## Regresor intervensi dan pemilihan orde (AIC, data latih)
# %%
S = (y.index >= '2023-01-01').astype(float)
X = pd.DataFrame({'step': S, 'ramp': np.cumsum(S)}, index=y.index)
def pilih(kolom):
    hasil = []
    for p in range(3):
        for q in range(3):
            m = SARIMAX(train, exog=X.loc[train.index, kolom], order=(p,1,q), trend='c').fit(disp=False, maxiter=500)
            hasil.append((m.aic, (p,1,q), m))
    return min(hasil, key=lambda h: h[0])
pred, info = {}, {}
for nama, kolom in [('RegARIMA-A (step)', ['step']), ('RegARIMA-B (step+tren)', ['step','ramp'])]:
    aic, order, m = pilih(kolom)
    pred[nama] = m.get_forecast(6, exog=X.loc[test.index, kolom]).predicted_mean
    print(nama, order, f'AIC={aic:.1f}'); print(m.params.round(3))
    print('Ljung-Box p =', acorr_ljungbox(m.resid.iloc[1:], lags=[8]).lb_pvalue.iloc[0].round(3))
# %% [markdown]
# ## Pembanding: DES pada data asli dan pada data yang disesuaikan patahannya
# DES-sesuai memakai tanggal patahan yang sama dengan RegARIMA, sehingga lebih adil.
# %%
def holt(s): return ExponentialSmoothing(s, trend='add').fit()
m = holt(train); pred['DES'] = m.forecast(6)
print('DES alpha, beta:', round(m.params['smoothing_level'],3), round(m.params['smoothing_trend'],3))
lompat = train['2023-01-01'] - train['2022-12-01']
m2 = holt(train - lompat*S[:30]); pred['DES-sesuai'] = m2.forecast(6) + lompat
print('DES-sesuai alpha, beta:', round(m2.params['smoothing_level'],3), round(m2.params['smoothing_trend'],3))
# %% [markdown]
# ## Pembanding tambahan: Random Forest (lag selisih, rekursif)
# %%
d = train.diff()
F = pd.DataFrame({'l1': d.shift(1), 'l2': d.shift(2), 'step': S[:30]}, index=train.index)
ok = F.dropna().index
rf = RandomForestRegressor(n_estimators=500, random_state=42).fit(F.loc[ok], d[ok])
hist, last, out = list(d.dropna()), train.iloc[-1], []
for _ in range(6):
    step_pred = rf.predict(pd.DataFrame([[hist[-1], hist[-2], 1.0]], columns=F.columns))[0]
    hist.append(step_pred); last += step_pred; out.append(last)
pred['Random Forest'] = pd.Series(out, index=test.index)
pred['Naif'] = pd.Series(train.iloc[-1], index=test.index)
# %% [markdown]
# ## Evaluasi data uji
# %%
skala = train.diff().abs().mean()
tabel = pd.DataFrame({k: {'MAE': (test-v).abs().mean(), 'RMSE': np.sqrt(((test-v)**2).mean()),
                          'MASE': (test-v).abs().mean()/skala} for k, v in pred.items()}).T.sort_values('MAE')
print(tabel.round(3)); tabel.round(3).to_csv(ROOT/'hasil/tabel_evaluasi.csv')
pd.DataFrame({'Aktual': test, **pred}).round(2).to_csv(ROOT/'hasil/prediksi_data_uji.csv')
# %% [markdown]
# ## Grafik untuk poster
# %%
plt.rcParams.update({'font.family':'Carlito','font.size':13,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'path'})
N, M, A = '#1f3f66', '#a8322b', '#8a8a8a'
def simpan(f, n): f.tight_layout(); f.savefig(ROOT/f'figures/{n}.svg', transparent=True); f.savefig(ROOT/f'figures/{n}.png', dpi=200); plt.show()
f, ax = plt.subplots(figsize=(9,3.0))
ax.plot(y, 'o-', color=N, ms=4); ax.axvspan(test.index[0], test.index[-1], color='#ddd', alpha=.6)
ax.annotate('Jan 2023: +616 ton', (pd.Timestamp('2023-01-01'), 11700), (pd.Timestamp('2021-05-01'), 11750), color=M, arrowprops={'arrowstyle':'->','color':M})
ax.text(test.index[1], 11500, 'data uji'); ax.set_ylabel('Konsumsi beras (ton)'); simpan(f, 'data_aktual')
f, ax = plt.subplots(figsize=(9,3.8))
ax.plot(test, 'o-', color='black', lw=3, label='Aktual')
for k, c, s in [('RegARIMA-B (step+tren)',N,'o--'), ('DES',M,'s-'), ('DES-sesuai','#d08a1e','^-'), ('Random Forest','#3c8d6e','d-'), ('Naif',A,':')]:
    ax.plot(pred[k], s, color=c, label=k, mfc='none' if 'B' in k else c, ms=10 if 'B' in k else 6)
ax.set_xticks(test.index, ['Jul','Agu','Sep','Okt','Nov','Des']); ax.set_ylabel('Ton (2023)'); ax.legend(frameon=False, ncol=2, fontsize=11); simpan(f, 'aktual_vs_prediksi')
