"""Feature engineering temporal-spatial, tuning, training, dan forecasting XGBoost."""
from datetime import date
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import TimeSeriesSplit, GridSearchCV
from sklearn.metrics.pairwise import haversine_distances
from xgboost import XGBRegressor

CUTOFFS=['H-10','H-7','H-3']


FEATURES=['Penjualan_Cutoff','Rata2_Penjualan_Harian','SPK_Cutoff','SPK_Belum_RS','Cabang_Code','Bulan_Code','Cutoff_Code','Lag_1_Penjualan','Gap_1_Penjualan','SMA_3_Penjualan','Spatial_Lag_Cutoff','Latitude','Longitude']


TARGET='Penjualan_Akhir_Bulan'


PARAM_GRID={'learning_rate':[0.01,0.3],'n_estimators':[300,500],'max_depth':[3,5,10],'min_child_weight':[1,10],'subsample':[0.5,1.0],'colsample_bytree':[0.5,1.0],'gamma':[0,5],'reg_lambda':[0.05,0.5,1]}


def run_forecast(df,df_rs,target_month,selected_cutoffs,progress=None):
    target_period=pd.Period(target_month,freq='M')
    monthly_sales=df_rs.groupby(['Cabang','Periode_Bulan']).agg(Penjualan_Akhir_Bulan=('Nomor SPK','nunique')).reset_index()
    branches=sorted(df.Cabang.dropna().unique()); branch_code={b:i+1 for i,b in enumerate(branches)}
    months=pd.period_range(df_rs.Periode_Bulan.min(),target_period-1,freq='M')
    if len(months)<4: raise ValueError('Data historis terlalu pendek untuk membentuk fitur SMA dan 3-fold TimeSeriesSplit.')
    base=pd.MultiIndex.from_product([branches,months],names=['Cabang','Periode_Bulan']).to_frame(index=False)
    base=base.merge(monthly_sales,on=['Cabang','Periode_Bulan'],how='left'); base['Penjualan_Akhir_Bulan']=base.Penjualan_Akhir_Bulan.fillna(0)
    history=base.sort_values(['Cabang','Periode_Bulan']).copy()
    history['Lag_1_Penjualan']=history.groupby('Cabang').Penjualan_Akhir_Bulan.shift(1)
    history['SMA_3_Penjualan']=history.groupby('Cabang').Penjualan_Akhir_Bulan.transform(lambda x:x.shift(1).rolling(3).mean())
    cutoff_rows=[]
    for month in months:
        end=month.to_timestamp('M')
        for h in [10,7,3]: cutoff_rows.append({'Periode_Bulan':month,'Cutoff':f'H-{h}','Tanggal_Cutoff':end-pd.Timedelta(days=h)})
    train=base.merge(pd.DataFrame(cutoff_rows),on='Periode_Bulan',how='inner')
    def spk_ids(row):
        d=df[(df.Cabang==row.Cabang)&(df.Periode_SPK==row.Periode_Bulan)&(df['Tanggal SPK']<=row.Tanggal_Cutoff)]
        return set(d['Nomor SPK'].dropna().unique())
    def count_sales(row):
        d=df_rs[(df_rs.Cabang==row.Cabang)&(df_rs.Periode_Bulan==row.Periode_Bulan)&(df_rs['Periode RS Nis']<=row.Tanggal_Cutoff)]
        return d['Nomor SPK'].nunique()
    def count_unrealized(row):
        ids=spk_ids(row)
        if not ids:return 0
        d=df_rs[(df_rs.Cabang==row.Cabang)&df_rs['Nomor SPK'].isin(ids)&(df_rs['Periode RS Nis']<=row.Tanggal_Cutoff)]
        return len(ids-set(d['Nomor SPK'].dropna().unique()))
    train['Penjualan_Cutoff']=train.apply(count_sales,axis=1)
    train['SPK_Cutoff']=train.apply(lambda r:len(spk_ids(r)),axis=1)
    train['SPK_Belum_RS']=train.apply(count_unrealized,axis=1)
    train['Cabang_Code']=train.Cabang.map(branch_code);train['Cutoff_Code']=train.Cutoff.map({'H-10':1,'H-7':2,'H-3':3})
    train['Bulan_Code']=train.Periode_Bulan.dt.month;train['Hari_Berjalan']=train.Tanggal_Cutoff.dt.day
    train['Rata2_Penjualan_Harian']=train.Penjualan_Cutoff/train.Hari_Berjalan
    train=train.merge(history[['Cabang','Periode_Bulan','Lag_1_Penjualan','SMA_3_Penjualan']],on=['Cabang','Periode_Bulan'],how='left')
    train['Gap_1_Penjualan']=train.Lag_1_Penjualan-train.Penjualan_Cutoff
    train=train[train.Periode_Bulan>=pd.Period('2026-01',freq='M')].copy()
    train[['Lag_1_Penjualan','SMA_3_Penjualan','Gap_1_Penjualan']]=train[['Lag_1_Penjualan','SMA_3_Penjualan','Gap_1_Penjualan']].fillna(0)
    locations=df[['Cabang','Latitude','Longitude']].drop_duplicates('Cabang').dropna().sort_values('Cabang').reset_index(drop=True)
    locations['Latitude']=pd.to_numeric(locations.Latitude,errors='coerce');locations['Longitude']=pd.to_numeric(locations.Longitude,errors='coerce')
    locations=locations.dropna(subset=['Latitude','Longitude']).reset_index(drop=True)
    if len(locations)<2:raise ValueError('Minimal dua dealer harus memiliki koordinat untuk fitur spasial.')
    distances=haversine_distances(np.radians(locations[['Latitude','Longitude']].values))*6371
    branch_idx={b:i for i,b in enumerate(locations.Cabang)}; neighbors={}
    for i,b in enumerate(locations.Cabang):
        ix=np.argsort(distances[i]);neighbors[b]=locations.iloc[ix[ix!=i][:min(6,len(locations)-1)]].Cabang.tolist()
    def spatial_lag(row,data):
        b=row.Cabang
        if b not in branch_idx:return 0.0
        near=data[data.Cabang.isin(neighbors.get(b,[]))&(data.Periode_Bulan==row.Periode_Bulan)&(data.Cutoff==row.Cutoff)]
        vals=[];weights=[]
        for _,other in near.iterrows():
            if other.Cabang not in branch_idx:continue
            dist=distances[branch_idx[b],branch_idx[other.Cabang]]
            if dist>0:vals.append(other.Penjualan_Cutoff);weights.append(1/dist)
        return np.average(vals,weights=weights) if weights else 0.0
    train=train.merge(locations,on='Cabang',how='left',validate='many_to_one')
    train['Spatial_Lag_Cutoff']=train.apply(lambda r:spatial_lag(r,train),axis=1)
    data_train=train.dropna(subset=FEATURES+[TARGET]).copy();unique_months=data_train.Periode_Bulan.drop_duplicates().sort_values().reset_index(drop=True)
    if len(unique_months)<4:raise ValueError('Minimal 4 bulan training diperlukan untuk TimeSeriesSplit 3-fold.')
    cv=TimeSeriesSplit(n_splits=3);splits=[];folds=[]
    for fold,(it,iv) in enumerate(cv.split(unique_months),1):
        train_months=unique_months.iloc[it];val_months=unique_months.iloc[iv]
        splits.append((np.flatnonzero(data_train.Periode_Bulan.isin(train_months).to_numpy()),np.flatnonzero(data_train.Periode_Bulan.isin(val_months).to_numpy())))
        folds.append({'Fold':fold,'Data Training':f'{train_months.min()} - {train_months.max()}','Validation':f'{val_months.min()}'})
    grid=GridSearchCV(XGBRegressor(random_state=42,verbosity=0),PARAM_GRID,scoring='neg_mean_absolute_error',cv=splits,n_jobs=-1,verbose=0)
    if progress:progress(.12,'Menjalankan GridSearchCV dengan parameter notebook asli...')
    grid.fit(data_train[FEATURES],data_train[TARGET])
    if progress:progress(.78,'Mengevaluasi fold dan melatih model final...')
    validations=[]
    for fold,(it,iv) in enumerate(splits,1):
        tr=data_train.iloc[it];va=data_train.iloc[iv];model=XGBRegressor(**grid.best_params_,random_state=42,verbosity=0)
        model.fit(tr[FEATURES],tr[TARGET]);pred=model.predict(va[FEATURES]);actual=va[TARGET].values;mask=actual!=0
        mape=np.mean(np.abs((actual[mask]-pred[mask])/actual[mask]))*100 if mask.any() else np.nan
        validations.append({**folds[fold-1],'MAE':mean_absolute_error(actual,pred),'MAPE (%)':mape})
    evaluation=pd.DataFrame(validations);final_model=XGBRegressor(**grid.best_params_,random_state=42,verbosity=0)
    final_model.fit(data_train[FEATURES],data_train[TARGET])
    end=target_period.to_timestamp('M');cutoff_dates={f'H-{h}':end-pd.Timedelta(days=h) for h in [10,7,3]};rows=[]
    for branch in branches:
        for cutoff in selected_cutoffs:
            cutoff_date=cutoff_dates[cutoff]
            realized=df_rs[(df_rs.Cabang==branch)&(df_rs.Periode_Bulan==target_period)&(df_rs['Periode RS Nis']<=cutoff_date)]
            spk=df[(df.Cabang==branch)&(df.Periode_SPK==target_period)&(df['Tanggal SPK']<=cutoff_date)]
            realized_count=realized['Nomor SPK'].nunique();ids=set(spk['Nomor SPK'].dropna().unique())
            linked=df_rs[(df_rs.Cabang==branch)&df_rs['Nomor SPK'].isin(ids)&(df_rs['Periode RS Nis']<=cutoff_date)]
            hist=history[history.Cabang==branch].sort_values('Periode_Bulan')
            lag=hist.Penjualan_Akhir_Bulan.iloc[-1] if len(hist) else 0;sma=hist.Penjualan_Akhir_Bulan.tail(3).mean() if len(hist)>=3 else 0
            rows.append({'Cabang':branch,'Periode_Bulan':target_period,'Cutoff':cutoff,'Tanggal_Cutoff':cutoff_date,'Penjualan_Cutoff':realized_count,
                'Rata2_Penjualan_Harian':realized_count/cutoff_date.day,'SPK_Cutoff':len(ids),'SPK_Belum_RS':len(ids-set(linked['Nomor SPK'].dropna().unique())),
                'Cabang_Code':branch_code[branch],'Bulan_Code':target_period.month,'Cutoff_Code':{'H-10':1,'H-7':2,'H-3':3}[cutoff],
                'Lag_1_Penjualan':lag,'Gap_1_Penjualan':lag-realized_count,'SMA_3_Penjualan':sma})
    operational=pd.DataFrame(rows).merge(locations,on='Cabang',how='left',validate='many_to_one')
    operational['Spatial_Lag_Cutoff']=operational.apply(lambda r:spatial_lag(r,operational),axis=1)
    operational[FEATURES]=operational[FEATURES].replace([np.inf,-np.inf],np.nan).fillna(0)
    operational['Prediksi_Penjualan']=np.maximum(0,np.rint(final_model.predict(operational[FEATURES]))).astype(int)
    result=operational[['Cabang','Periode_Bulan','Cutoff','Tanggal_Cutoff','Penjualan_Cutoff','Prediksi_Penjualan']].copy()
    result['Cutoff']=pd.Categorical(result.Cutoff,categories=CUTOFFS,ordered=True);result=result.sort_values(['Cabang','Cutoff']).reset_index(drop=True)
    recap=result.groupby('Cutoff',observed=False).agg(Jumlah_Dealer=('Cabang','nunique'),Total_Prediksi=('Prediksi_Penjualan','sum')).reset_index()
    previous=monthly_sales[monthly_sales.Periode_Bulan==target_period-1][['Cabang','Penjualan_Akhir_Bulan']].rename(columns={'Penjualan_Akhir_Bulan':'Penjualan_Bulan_Lalu'})
    map_data=operational.merge(previous,on='Cabang',how='left');map_data['Penjualan_Bulan_Lalu']=map_data.Penjualan_Bulan_Lalu.fillna(0)
    map_data['Perubahan (%)']=np.where(map_data.Penjualan_Bulan_Lalu>0,(map_data.Prediksi_Penjualan-map_data.Penjualan_Bulan_Lalu)/map_data.Penjualan_Bulan_Lalu*100,np.where(map_data.Prediksi_Penjualan>0,100,0))
    map_data['Status']=np.select([map_data['Perubahan (%)']>5,map_data['Perubahan (%)']< -5],['Lonjakan','Turun'],default='Stabil')
    if progress:progress(1.0,'Forecasting selesai.')
    return {'hasil':result,'rekap':recap,'evaluasi':evaluation,'peta':map_data,'monthly':monthly_sales,'train':train,'data_train':data_train,'best_params':grid.best_params_,'best_mae':-grid.best_score_,'periode':str(target_period),'operational':operational}

