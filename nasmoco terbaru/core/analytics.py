"""Agregasi analisis bisnis dan ekspor hasil forecasting."""
from io import BytesIO
import pandas as pd

def make_excel(result):
    buf=BytesIO()
    with pd.ExcelWriter(buf,engine='openpyxl') as writer:
        result['hasil'].to_excel(writer,sheet_name='Hasil Prediksi',index=False)
        result['rekap'].to_excel(writer,sheet_name='Rekapitulasi',index=False)
        result['evaluasi'].to_excel(writer,sheet_name='Evaluasi Validasi',index=False)
        result['peta'].to_excel(writer,sheet_name='Status Dealer',index=False)
        pd.DataFrame([result['best_params']]).to_excel(writer,sheet_name='Best Parameter',index=False)
    return buf.getvalue()


def monthly_sales_summary(df_rs):
    """Ringkasan realisasi SPK unik per bulan dan moving average 3 bulan."""
    monthly = (df_rs.groupby('Periode_Bulan')['Nomor SPK']
               .nunique().reset_index(name='Penjualan'))
    monthly['Periode'] = monthly['Periode_Bulan'].astype(str)
    monthly['Rata_Rata_Bergerak_3B'] = monthly['Penjualan'].rolling(3, min_periods=1).mean()
    return monthly

def dealer_sales_summary(df_rs, period=None):
    """Ranking dealer dan kontribusi penjualan pada seluruh periode atau periode pilihan."""
    data = df_rs if period is None else df_rs[df_rs['Periode_Bulan'] == period]
    dealer = (data.groupby('Cabang')['Nomor SPK'].nunique()
              .sort_values(ascending=False).rename('Penjualan').reset_index())
    total = dealer['Penjualan'].sum()
    dealer['Kontribusi (%)'] = dealer['Penjualan'].div(total).mul(100) if total else 0
    dealer['Kontribusi Kumulatif (%)'] = dealer['Kontribusi (%)'].cumsum()
    dealer.insert(0, 'Peringkat', range(1, len(dealer) + 1))
    return dealer
