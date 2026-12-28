"""Nasmoco Retail Sales Forecasting — aplikasi utama dan navigasi halaman."""
import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import folium
from streamlit_folium import st_folium
from datetime import date
from core.data_processing import load_prepare
from core.forecasting import CUTOFFS, FEATURES, TARGET, PARAM_GRID, run_forecast
from core.analytics import make_excel, monthly_sales_summary, dealer_sales_summary
from ui.theme import apply_theme
from ui.tables import style_change_table
from ui.components import change_badge, style_chart

apply_theme()

# SIDEBAR
def open_monthly_performance(month_value):
    st.session_state['monthly_page_month'] = str(month_value)
    st.session_state['navigation'] = 'Performa Dealer Bulanan'

with st.sidebar:
    st.markdown('## NASMOCO');st.caption('SALES FORECASTING SYSTEM');st.markdown('---')
    page=st.radio('NAVIGATION',['Dashboard','Performa Dealer Bulanan','Data & Preprocessing','Analisis Bisnis','Forecasting','Hasil Prediksi','Peta Dealer'],key='navigation')
    st.markdown('---');st.markdown('**DATA SOURCE**')
    uploaded=st.file_uploader('Upload file Excel (.xlsx)',type=['xlsx'],help='Sheet harus bernama RETAIL 2026')
    st.caption('Kolom wajib: Cabang, Nomor SPK, Tanggal SPK, Periode RS Nis, Latitude, Longitude')
    st.markdown('---');st.caption('Internal Sales Analytics · XGBoost Temporal + Spatial')
st.markdown('<div class="hero"><h1>NASMOCO RETAIL SALES FORECASTING</h1><p>Sales performance & end-of-month forecasting · XGBoost Temporal + Spatial</p></div>', unsafe_allow_html=True)
if 'forecast_result' not in st.session_state:st.session_state.forecast_result=None
if 'prepared' not in st.session_state:st.session_state.prepared=None
if uploaded is None:
    st.info('Silakan upload dataset Excel melalui sidebar untuk mulai menggunakan dashboard.')
    a,b,c=st.columns(3)
    a.markdown('**01 · Upload data**\n\nUnggah file Excel dengan sheet `RETAIL 2026`.')
    b.markdown('**02 · Atur forecasting**\n\nPilih periode operasional dan cut-off H-10, H-7, atau H-3.')
    c.markdown('**03 · Analisis hasil**\n\nTinjau hasil prediksi, peta dealer, dan unduh laporan.')
    st.stop()
try:
    signature=(uploaded.name,uploaded.size)
    if st.session_state.get('upload_signature')!=signature:
        st.session_state.prepared=load_prepare(uploaded.getvalue());st.session_state.upload_signature=signature;st.session_state.forecast_result=None
    df,df_rs,duplicates,summary,monthly_compare,prep=st.session_state.prepared
except Exception as exc:st.error(f'File tidak dapat diproses: {exc}');st.stop()

if page=='Dashboard':
    metrics=[
        ('TOTAL RECORD',f'{len(df):,}','Baris setelah preprocessing'),
        ('TOTAL DEALER',f'{df.Cabang.nunique():,}','Cabang teridentifikasi'),
        ('SPK UNIK',f"{df['Nomor SPK'].nunique():,}",'Seluruh SPK pada data bersih'),
        ('BULAN TERDATA',f"{df_rs['Periode_Bulan'].nunique():,}",'Jumlah bulan dengan data realisasi RS'),
    ]
    cols=st.columns(4)
    for col,(label,value,note) in zip(cols,metrics):
        col.markdown(f'<div class="kpi"><div class="kpi-label">{label}</div><div class="kpi-value">{value}</div><div class="kpi-note">{note}</div></div>',unsafe_allow_html=True)
    st.markdown('<div class="section-title">Jelajahi Performa Dealer per Bulan</div>',unsafe_allow_html=True)
    month_options=sorted(df_rs['Periode_Bulan'].dropna().unique())
    if month_options:
        month_cols=st.columns([2,1,3])
        chosen_month=month_cols[0].selectbox('Pilih bulan untuk melihat dashboard dealer',month_options,index=len(month_options)-1,format_func=lambda x:x.strftime('%B %Y'),key='dashboard_month_choice')
        month_cols[1].write('')
        month_cols[1].button('Buka dashboard bulan →',use_container_width=True,on_click=open_monthly_performance,args=(chosen_month,))
        month_cols[2].caption('Buka ranking, kontribusi, pertumbuhan, dan detail performa dealer pada bulan terpilih.')
    st.markdown('<div class="section-title">Ringkasan Kinerja Penjualan</div>',unsafe_allow_html=True)
    trend=monthly_sales_summary(df_rs)
    monthly_total=int(trend.Penjualan.sum())
    avg_month=float(trend.Penjualan.mean()) if len(trend) else 0
    latest=int(trend.Penjualan.iloc[-1]) if len(trend) else 0
    prev=int(trend.Penjualan.iloc[-2]) if len(trend)>1 else 0
    change=((latest-prev)/prev*100) if prev else np.nan
    backlog=df[df['Periode RS Nis'].isna()] if 'Periode RS Nis' in df.columns else pd.DataFrame()
    backlog_count=int(df['Nomor SPK'].nunique()-df_rs['Nomor SPK'].nunique())
    a,b,c=st.columns(3)
    a.metric('Total realisasi RS',f'{monthly_total:,}','Akumulasi seluruh periode')
    b.metric('Rata-rata penjualan / bulan',f'{avg_month:,.1f}','SPK unik per bulan')
    c.metric('Perubahan bulan terakhir',f'{change:+.1f}%' if pd.notna(change) else 'N/A',f'{latest:,} vs {prev:,} SPK' if len(trend)>1 else 'Belum ada pembanding')
    c.markdown(change_badge(change),unsafe_allow_html=True)
    left,right=st.columns([1.35,1])
    with left:
        fig=go.Figure()
        fig.add_trace(go.Bar(x=trend['Periode'],y=trend.Penjualan,name='Realisasi bulanan',marker_color='#a71930'))
        fig.add_trace(go.Scatter(x=trend['Periode'],y=trend.Rata_Rata_Bergerak_3B,name='Rata-rata bergerak 3 bulan',mode='lines+markers',line=dict(color='#17365d',width=3)))
        fig.update_layout(title='Tren Realisasi Penjualan Bulanan',height=390,paper_bgcolor='white',plot_bgcolor='white',font=dict(size=14,color='#111827'),legend=dict(orientation='h',y=-.22),margin=dict(l=20,r=20,t=55,b=65),yaxis_title='Jumlah SPK')
        st.plotly_chart(style_chart(fig),use_container_width=True)
    with right:
        top=df_rs.groupby('Cabang')['Nomor SPK'].nunique().nlargest(10).sort_values().reset_index(name='Penjualan')
        fig=px.bar(top,x='Penjualan',y='Cabang',orientation='h',text='Penjualan',title='10 Dealer dengan Realisasi Tertinggi',color_discrete_sequence=['#a71930'])
        fig.update_traces(textposition='outside')
        fig.update_layout(height=390,paper_bgcolor='white',plot_bgcolor='white',font=dict(size=14,color='#111827'),margin=dict(l=15,r=45,t=55,b=25),yaxis_title='',xaxis_title='SPK unik')
        st.plotly_chart(style_chart(fig),use_container_width=True)
    st.markdown('<div class="section-title">Komposisi dan Kualitas Data</div>',unsafe_allow_html=True)
    c1,c2,c3=st.columns(3)
    unique_spk=int(df['Nomor SPK'].nunique())
    realized_spk=int(df_rs['Nomor SPK'].nunique())
    realization_rate=realized_spk/unique_spk*100 if unique_spk else 0
    c1.metric('Rasio SPK dengan RS',f'{realization_rate:.1f}%','SPK unik yang sudah memiliki realisasi')
    c2.metric('SPK belum tercatat RS',f'{max(0,unique_spk-realized_spk):,}','Selisih SPK unik dan SPK dengan RS')
    c3.metric('Baris duplikat terdeteksi',f'{len(duplicates):,}','Duplikat penuh sebelum pembersihan')
    left,right=st.columns(2)
    with left:
        mix=pd.DataFrame({'Status':['SPK dengan RS','SPK belum RS'],'Jumlah':[realized_spk,max(0,unique_spk-realized_spk)]})
        fig=px.pie(mix,names='Status',values='Jumlah',hole=.58,title='Komposisi SPK berdasarkan Realisasi RS',color='Status',color_discrete_map={'SPK dengan RS':'#b51f37','SPK belum RS':'#e4a13b'})
        fig.update_layout(height=340,paper_bgcolor='white',font=dict(size=14,color='#111827'),legend_title_text='')
        st.plotly_chart(style_chart(fig),use_container_width=True)
    with right:
        monthly_table=trend[['Periode','Penjualan']].tail(12).copy()
        monthly_table['Perubahan MoM (%)']=monthly_table.Penjualan.pct_change()*100
        st.markdown('**Rekap 12 periode terakhir**')
        st.dataframe(style_change_table(monthly_table.round(2), ['Perubahan MoM (%)']),use_container_width=True,hide_index=True)
    st.markdown('<div class="section-title">Status Forecasting</div>',unsafe_allow_html=True)
    if st.session_state.forecast_result:
        r=st.session_state.forecast_result
        st.success(f"Forecast terakhir tersedia untuk periode {r['periode']}. Total prediksi: {r['hasil'].Prediksi_Penjualan.sum():,.0f} unit/SPK.")
        st.metric('Total prediksi EOM',f"{r['hasil'].Prediksi_Penjualan.sum():,.0f}")
    else:
        st.info('Belum ada forecasting. Buka menu Forecasting untuk menjalankan model.')
    st.caption('Catatan: SPK belum RS pada ringkasan dihitung dari selisih jumlah Nomor SPK unik pada data bersih dan data yang memiliki Periode RS Nis. Ini merupakan indikator administratif, bukan otomatis backlog pada periode operasional tertentu.')
elif page=='Performa Dealer Bulanan':
    st.markdown('## Dashboard Performa Dealer Bulanan')
    month_options=sorted(df_rs['Periode_Bulan'].dropna().unique())
    if not month_options:
        st.warning('Belum ada data realisasi bulanan.')
    else:
        default_month=pd.Period(st.session_state.get('monthly_page_month',str(month_options[-1])),freq='M')
        if default_month not in month_options: default_month=month_options[-1]
        selected_month=st.selectbox('Pilih periode',month_options,index=month_options.index(default_month),format_func=lambda x:x.strftime('%B %Y'),key='monthly_page_selector')
        month_df=df_rs[df_rs['Periode_Bulan']==selected_month].copy()
        perf=month_df.groupby('Cabang').agg(Penjualan=('Nomor SPK','nunique')).reset_index().sort_values('Penjualan',ascending=False).reset_index(drop=True)
        total_month=int(perf.Penjualan.sum())
        perf['Kontribusi (%)']=perf.Penjualan/total_month*100 if total_month else 0
        perf['Peringkat']=np.arange(1,len(perf)+1)
        prev=df_rs[df_rs['Periode_Bulan']==selected_month-1].groupby('Cabang')['Nomor SPK'].nunique().rename('Bulan Lalu')
        perf=perf.merge(prev,on='Cabang',how='left'); perf['Bulan Lalu']=perf['Bulan Lalu'].fillna(0)
        perf['Perubahan (%)']=np.where(perf['Bulan Lalu']>0,(perf.Penjualan-perf['Bulan Lalu'])/perf['Bulan Lalu']*100,np.where(perf.Penjualan>0,100,np.nan))
        top=perf.iloc[0] if len(perf) else None
        a,b,c,d=st.columns(4)
        a.metric('Total realisasi',f'{total_month:,} SPK'); b.metric('Dealer aktif',f'{perf.Cabang.nunique():,}')
        c.metric('Dealer terbaik',top.Cabang if top is not None else '-'); d.metric('Rata-rata per dealer',f'{perf.Penjualan.mean():,.1f}' if len(perf) else '0')
        prev_total=int(prev.sum()) if len(prev) else 0
        month_change=((total_month-prev_total)/prev_total*100) if prev_total else np.nan
        st.markdown('**Pertumbuhan total dibanding bulan sebelumnya**')
        st.markdown(change_badge(month_change),unsafe_allow_html=True)
        left,right=st.columns([1.25,1])
        with left:
            chart=px.bar(perf.head(15).sort_values('Penjualan'),x='Penjualan',y='Cabang',orientation='h',text='Penjualan',title='Top 15 dealer bulan terpilih',color_discrete_sequence=['#b51f37'])
            chart.update_traces(textposition='outside'); chart.update_layout(height=540,paper_bgcolor='white',plot_bgcolor='white',font=dict(size=15,color='#111827'),margin=dict(l=15,r=45,t=55,b=25),xaxis_title='SPK unik',yaxis_title='')
            st.plotly_chart(style_chart(chart),use_container_width=True)
        with right:
            pie=px.pie(perf.head(8),names='Cabang',values='Penjualan',hole=.55,title='Komposisi Top 8 dealer',color_discrete_sequence=['#a71930','#17365d','#64748b','#cbd5e1','#d97706','#0f766e','#475569','#7f1d1d'])
            pie.update_layout(height=420,paper_bgcolor='white',font=dict(size=14,color='#111827')); st.plotly_chart(style_chart(pie),use_container_width=True)
            st.metric('Kontribusi dealer terbesar',f"{top['Kontribusi (%)']:.1f}%" if top is not None else '-')
        st.markdown('### Detail performa seluruh dealer')
        st.dataframe(style_change_table(perf[['Peringkat','Cabang','Penjualan','Kontribusi (%)','Bulan Lalu','Perubahan (%)']].round(2), ['Perubahan (%)']),use_container_width=True,hide_index=True)
        st.download_button('Unduh performa bulan ini (CSV)',perf.to_csv(index=False).encode('utf-8-sig'),file_name=f'performa_dealer_{selected_month}.csv',mime='text/csv')
elif page=='Data & Preprocessing':
    x,y=st.columns(2);x.metric('Baris duplikat (keep=False)',f'{len(duplicates):,}');y.metric('Data setelah preprocessing',f'{len(df):,}')
    st.markdown('**Ringkasan data**');st.dataframe(style_change_table(summary, []),use_container_width=True,hide_index=True)
    st.markdown('**Rekapitulasi per bulan sebelum dan sesudah preprocessing**');st.dataframe(style_change_table(monthly_compare, []),use_container_width=True,hide_index=True)
    with st.expander('Lihat baris duplikat'):st.dataframe(duplicates,use_container_width=True,hide_index=True)
    with st.expander('Lihat data hasil preprocessing'):st.dataframe(df,use_container_width=True,hide_index=True)
    with st.expander('Lihat data realisasi RS'):st.dataframe(df_rs,use_container_width=True,hide_index=True)
elif page=='Analisis Bisnis':
    st.markdown('## Analisis Bisnis Penjualan')
    st.caption('Analisis deskriptif dari dataset yang diunggah. Insight ini bukan hasil prediksi model.')
    monthly=df_rs.groupby('Periode_Bulan')['Nomor SPK'].nunique().sort_index().rename('Penjualan').reset_index()
    monthly['Periode']=monthly.Periode_Bulan.astype(str)
    dealer=df_rs.groupby('Cabang')['Nomor SPK'].nunique().sort_values(ascending=False).rename('Penjualan').reset_index()
    total=int(dealer.Penjualan.sum())
    dealer['Kontribusi (%)']=dealer.Penjualan/total*100 if total else 0
    dealer['Peringkat']=np.arange(1,len(dealer)+1)
    dealer['Kontribusi Kumulatif (%)']=dealer['Kontribusi (%)'].cumsum()
    latest_period=monthly.Periode_Bulan.max() if len(monthly) else None
    latest_df=df_rs[df_rs.Periode_Bulan==latest_period] if latest_period is not None else df_rs.iloc[0:0]
    previous_period=latest_period-1 if latest_period is not None else None
    prev_df=df_rs[df_rs.Periode_Bulan==previous_period] if previous_period is not None else df_rs.iloc[0:0]
    cur=int(latest_df['Nomor SPK'].nunique());prev=int(prev_df['Nomor SPK'].nunique())
    mom=(cur-prev)/prev*100 if prev else np.nan
    aa,bb,cc,dd=st.columns(4)
    aa.metric('Dealer dianalisis',f'{len(dealer):,}')
    bb.metric('Total realisasi',f'{total:,}')
    cc.metric('Dealer kontributor terbesar',dealer.iloc[0].Cabang if len(dealer) else '-',f"{dealer.iloc[0]['Kontribusi (%)']:.1f}% kontribusi" if len(dealer) else '')
    dd.metric('Perubahan periode terakhir',f'{mom:+.1f}%' if pd.notna(mom) else 'N/A',f'{cur:,} vs {prev:,} SPK')
    dd.markdown(change_badge(mom),unsafe_allow_html=True)
    tab1,tab2,tab3,tab4=st.tabs(['Kinerja Dealer','Tren & Pertumbuhan','Konsentrasi Penjualan','SPK & Realisasi'])
    with tab1:
        st.markdown('### Peringkat dan kontribusi dealer')
        fig=px.bar(dealer.head(15).sort_values('Penjualan'),x='Penjualan',y='Cabang',orientation='h',text='Penjualan',title='Top 15 Dealer berdasarkan realisasi SPK',color_discrete_sequence=['#a71930'])
        fig.update_traces(textposition='outside');fig.update_layout(height=520,paper_bgcolor='white',plot_bgcolor='white',font=dict(size=14,color='#111827'),margin=dict(l=15,r=45,t=55,b=25))
        st.plotly_chart(style_chart(fig),use_container_width=True)
        st.dataframe(style_change_table(dealer, []),use_container_width=True,hide_index=True)
    with tab2:
        monthly['MoM (%)']=monthly.Penjualan.pct_change()*100
        monthly['Rata-rata 3 bulan']=monthly.Penjualan.rolling(3,min_periods=1).mean()
        fig=go.Figure()
        fig.add_trace(go.Scatter(x=monthly.Periode,y=monthly.Penjualan,mode='lines+markers',name='Realisasi',line=dict(color='#b51f37',width=3)))
        fig.add_trace(go.Scatter(x=monthly.Periode,y=monthly['Rata-rata 3 bulan'],mode='lines',name='Moving average 3 bulan',line=dict(color='#17365d',width=3,dash='dash')))
        fig.update_layout(title='Tren penjualan dan moving average',height=420,paper_bgcolor='white',plot_bgcolor='white',font=dict(size=14,color='#111827'),yaxis_title='SPK unik')
        st.plotly_chart(style_chart(fig),use_container_width=True)
        st.dataframe(style_change_table(monthly[['Periode','Penjualan','MoM (%)','Rata-rata 3 bulan']].round(2), ['MoM (%)']),use_container_width=True,hide_index=True)
    with tab3:
        fig=px.line(dealer,x='Peringkat',y='Kontribusi Kumulatif (%)',markers=True,title='Kurva Pareto kontribusi dealer',color_discrete_sequence=['#17365d'])
        fig.add_hline(y=80,line_dash='dash',line_color='#d97706',annotation_text='Ambang 80%')
        fig.update_layout(height=400,paper_bgcolor='white',plot_bgcolor='white',font=dict(size=14,color='#111827'),xaxis_title='Peringkat dealer',yaxis_title='Kontribusi kumulatif (%)')
        st.plotly_chart(style_chart(fig),use_container_width=True)
        n80=int((dealer['Kontribusi Kumulatif (%)']<80).sum()+1) if len(dealer) else 0
        st.info(f'{n80} dealer teratas membentuk sekitar 80% kontribusi penjualan (berdasarkan akumulasi data yang diunggah).' if len(dealer) else 'Data dealer belum tersedia.')
        st.dataframe(style_change_table(dealer[['Peringkat','Cabang','Penjualan','Kontribusi (%)','Kontribusi Kumulatif (%)']].round(2), []),use_container_width=True,hide_index=True)
    with tab4:
        spk_month=df.groupby('Periode_SPK')['Nomor SPK'].nunique().rename('SPK berdasarkan tanggal SPK').reset_index()
        rs_month=df_rs.groupby('Periode_Bulan')['Nomor SPK'].nunique().rename('Realisasi berdasarkan tanggal RS').reset_index()
        spk_month['Periode']=spk_month.Periode_SPK.astype(str);rs_month['Periode']=rs_month.Periode_Bulan.astype(str)
        comp=spk_month[['Periode','SPK berdasarkan tanggal SPK']].merge(rs_month[['Periode','Realisasi berdasarkan tanggal RS']],on='Periode',how='outer').fillna(0).sort_values('Periode')
        fig=go.Figure()
        fig.add_trace(go.Bar(x=comp.Periode,y=comp['SPK berdasarkan tanggal SPK'],name='SPK masuk (tanggal SPK)',marker_color='#17365d'))
        fig.add_trace(go.Bar(x=comp.Periode,y=comp['Realisasi berdasarkan tanggal RS'],name='Realisasi (tanggal RS)',marker_color='#a71930'))
        fig.update_layout(title='Perbandingan SPK masuk dan realisasi RS per bulan',barmode='group',height=420,paper_bgcolor='white',plot_bgcolor='white',font=dict(size=14,color='#111827'))
        st.plotly_chart(style_chart(fig),use_container_width=True)
        st.dataframe(style_change_table(comp, []),use_container_width=True,hide_index=True)
        st.caption('Kedua seri menggunakan dasar tanggal yang berbeda. Selisih antarb​​ulan tidak boleh langsung ditafsirkan sebagai jumlah SPK pending karena SPK dapat terealisasi pada bulan berikutnya.')
elif page=='Forecasting':
    st.markdown('### Forecast Configuration')
    default_period=max(pd.Period(date.today().strftime('%Y-%m'),'M'),df_rs.Periode_Bulan.min()+4)
    x,y=st.columns(2)
    with x:period=st.text_input('Periode operasional (YYYY-MM)',value=str(default_period))
    with y:choice=st.selectbox('Pilihan cut-off',['SEMUA']+CUTOFFS)
    selected=CUTOFFS if choice=='SEMUA' else [choice]
    st.markdown('<div class="info">Model mempertahankan fitur temporal (Lag 1, SMA 3, Gap 1), spasial (Haversine + IDW), GridSearchCV dan 3-fold TimeSeriesSplit.</div>',unsafe_allow_html=True)
    st.warning('GridSearchCV menggunakan 288 kombinasi parameter × 3 fold (864 proses fit), sesuai parameter grid penelitian. Proses dapat memerlukan waktu cukup lama.')
    if st.button('▶ Jalankan Forecasting',type='primary',use_container_width=True):
        try:
            pd.Period(period,freq='M')
            bar=st.progress(0);status=st.empty()
            def update(p,msg):bar.progress(min(1,max(0,p)));status.info(msg)
            with st.spinner('Membangun fitur, tuning model, dan menghitung prediksi...'):
                st.session_state.forecast_result=run_forecast(df,df_rs,period,selected,update)
            st.success('Forecasting berhasil diselesaikan.');st.rerun()
        except Exception as exc:st.error(f'Forecasting gagal: {exc}')
    if st.session_state.forecast_result:
        r=st.session_state.forecast_result;st.write(f"Forecast terakhir tersedia untuk periode **{r['periode']}**.")
        with st.expander('Best parameters'):st.json(r['best_params'])
else:
    r=st.session_state.forecast_result
    if not r:st.info('Belum ada hasil. Jalankan forecasting terlebih dahulu.');st.stop()
    if page=='Hasil Prediksi':
        st.markdown(f"### Forecast Result · {r['periode']}");choice=st.selectbox('Filter cut-off',['Semua']+CUTOFFS);out=r['hasil'].copy()
        if choice!='Semua':out=out[out.Cutoff.astype(str)==choice]
        a,b,c,d=st.columns(4)
        a.metric('Jumlah dealer',out.Cabang.nunique())
        b.metric('Penjualan sampai cut-off',f'{out.Penjualan_Cutoff.sum():,.0f}')
        c.metric('Total prediksi EOM',f'{out.Prediksi_Penjualan.sum():,.0f}')
        d.metric('Estimasi tambahan hingga EOM',f'{(out.Prediksi_Penjualan-out.Penjualan_Cutoff).clip(lower=0).sum():,.0f}')
        out['Estimasi Tambahan EOM']=(out['Prediksi_Penjualan']-out['Penjualan_Cutoff']).clip(lower=0)
        out['Capaian terhadap Prediksi (%)']=np.where(out['Prediksi_Penjualan']>0,out['Penjualan_Cutoff']/out['Prediksi_Penjualan']*100,0)
        st.markdown('**Rincian prediksi per dealer**')
        st.dataframe(style_change_table(out, []),use_container_width=True,hide_index=True)
        chart=out.copy();chart['Cutoff']=chart.Cutoff.astype(str)
        fig=px.bar(chart,x='Cabang',y=['Penjualan_Cutoff','Prediksi_Penjualan'],barmode='group',color_discrete_sequence=['#17365d','#a71930'],title='Penjualan sampai Cut-off vs Prediksi EOM')
        fig.update_layout(height=480,xaxis_tickangle=-45,paper_bgcolor='white',plot_bgcolor='white');st.plotly_chart(style_chart(fig),use_container_width=True)
        st.download_button('⬇ Download laporan Excel',data=make_excel(r),file_name=f"Forecast_Nasmoco_{r['periode']}.xlsx",mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',use_container_width=True)
    elif page=='Peta Dealer':
        st.markdown('### Dealer Geographic Performance');cutoff=st.selectbox('Pilih cut-off peta',CUTOFFS)
        map_df=r['peta'];map_df=map_df[(map_df.Cutoff==cutoff)].dropna(subset=['Latitude','Longitude'])
        if map_df.empty:st.warning('Koordinat dealer tidak tersedia untuk cut-off ini.')
        else:
            m=folium.Map(location=[map_df.Latitude.mean(),map_df.Longitude.mean()],zoom_start=6,tiles=None)
            folium.TileLayer(tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}',attr='Tiles © Esri — Esri, DeLorme, NAVTEQ',name='Esri World Street Map',overlay=False,control=True).add_to(m)
            colors={'Lonjakan':'#16834a','Stabil':'#d97706','Turun':'#b51f37'}
            for _,row in map_df.iterrows():
                popup=f"<b>{row['Cabang']}</b><br>Cut-off: {cutoff}<br>Penjualan bulan lalu: {row['Penjualan_Bulan_Lalu']:.0f}<br>Prediksi EOM: {row['Prediksi_Penjualan']:.0f}<br>Perubahan: {row['Perubahan (%)']:.2f}%<br>Status: {row['Status']}"
                folium.CircleMarker([row.Latitude,row.Longitude],radius=8,color=colors[row.Status],fill=True,fill_color=colors[row.Status],fill_opacity=.85,popup=folium.Popup(popup,max_width=260),tooltip=f"{row.Cabang} · {row.Status}").add_to(m)
            st_folium(m,use_container_width=True,height=560,returned_objects=[])
            st.dataframe(style_change_table(map_df[['Cabang','Penjualan_Bulan_Lalu','Prediksi_Penjualan','Perubahan (%)','Status']], ['Perubahan (%)']),use_container_width=True,hide_index=True)
            st.caption('Lonjakan >5%, Turun <-5%, selain itu Stabil; dibandingkan dengan penjualan bulan sebelumnya.')
