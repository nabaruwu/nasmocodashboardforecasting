"""Pembacaan, validasi, dan preprocessing dataset penjualan Nasmoco."""
from io import BytesIO
import pandas as pd

def load_prepare(file_bytes):
    raw=pd.read_excel(BytesIO(file_bytes),sheet_name='RETAIL 2026')
    required=['Cabang','Nomor SPK','Tanggal SPK','Periode RS Nis','Latitude','Longitude']
    missing=[c for c in required if c not in raw.columns]
    if missing: raise ValueError('Kolom wajib tidak ditemukan: '+', '.join(missing))
    original=raw.copy()
    for c in ['Tanggal SPK','Periode RS Nis']: raw[c]=pd.to_datetime(raw[c],errors='coerce')
    duplicates=raw[raw.duplicated(keep=False)].copy()
    df=raw.drop_duplicates().copy().dropna(subset=['Cabang','Nomor SPK','Tanggal SPK'])
    df['Periode_SPK']=df['Tanggal SPK'].dt.to_period('M')
    df_rs=df.dropna(subset=['Periode RS Nis']).copy()
    df_rs['Periode_Bulan']=df_rs['Periode RS Nis'].dt.to_period('M')
    original['Periode RS Nis']=pd.to_datetime(original['Periode RS Nis'],errors='coerce')
    original['Periode_Bulan']=original['Periode RS Nis'].dt.to_period('M')
    before=original.dropna(subset=['Cabang','Nomor SPK','Periode RS Nis']).groupby('Periode_Bulan').agg(Baris_Sebelum=('Nomor SPK','size'),SPK_Unik_Sebelum=('Nomor SPK','nunique')).reset_index()
    after=df_rs.groupby('Periode_Bulan').agg(Baris_Sesudah=('Nomor SPK','size'),SPK_Unik_Sesudah=('Nomor SPK','nunique')).reset_index()
    monthly=before.merge(after,on='Periode_Bulan',how='outer').fillna(0)
    monthly['Duplikat_Dihapus']=monthly['Baris_Sebelum']-monthly['Baris_Sesudah']
    summary=pd.DataFrame({'Keterangan':['Data Awal','Setelah Hapus Duplikat','Setelah Preprocessing'],'Jumlah Data':[len(original),len(original.drop_duplicates()),len(df)]})
    prep=pd.DataFrame({'Keterangan':['Jumlah Data','Jumlah Dealer','Periode Awal','Periode Akhir'],'Hasil':[len(df),df.Cabang.nunique(),str(df_rs.Periode_Bulan.min()),str(df_rs.Periode_Bulan.max())]})
    return df,df_rs,duplicates,summary,monthly,prep

