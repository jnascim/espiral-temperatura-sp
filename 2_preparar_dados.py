"""Agrega a A701 por dia, completa as lacunas da convencional 83781 e calcula os desvios (base 1961-1990).

Saídas: saida/mirante_santana_1961-2026_completada.csv e saida/data.json
"""
import glob,json,os
import numpy as np,pandas as pd
OUT='saida';os.makedirs(OUT,exist_ok=True)
CONV='dados/dados_83781_D_1961-01-01_2026-12-30.csv'
TAB='dados/a701_tabela_2026-11-26_2026-12-30.csv'

# --- A701: dados horários -> diários (dia local aproximado: 01 a 00 UTC, janela que melhor reproduz a convencional)
L=[]
arquivos=sorted(glob.glob('dados/a701/*.csv'))
assert arquivos,'rode antes 1_baixar_a701.py'
for f in arquivos:
    h=pd.read_csv(f,sep=';',skiprows=8,decimal=',',encoding='latin1',na_values=['-9999','null'])
    t=pd.to_datetime(h.iloc[:,0].str.replace('/','-')+' '+h.iloc[:,1].astype(str).str.replace(':','').str[:4],format='%Y-%m-%d %H%M')
    L.append(pd.DataFrame({'t':h.iloc[:,7].values,'x':h.iloc[:,9].values,'n':h.iloc[:,10].values},index=t))
h=pd.concat(L);h=h.where((h>-5)&(h<45))
k=(h.index-pd.Timedelta(hours=1)).normalize();H=h.index.hour;g=h.groupby(k)
A=pd.DataFrame({'n':g.x.count(),'tx':g.x.max(),'tn':g.n.min(),
 't12':h.t[H==12].groupby(k[H==12]).first(),'t24':h.t[H==0].groupby(k[H==0]).first()})
A.loc[A.n<20,['tx','tn']]=np.nan

# --- série convencional
raw=open(CONV,encoding='utf8').read().splitlines()
d=pd.read_csv(CONV,sep=';',skiprows=10,decimal=',',na_values=['null'],index_col=0,parse_dates=True).iloc[:,[3,4,5]];d.columns=['tx','tm','tn'];o=d.copy()
D=pd.read_csv(TAB,header=0,index_col=0,parse_dates=True,names=['n','tx','tn','t12','t24'])
c=D.index.intersection(A.index);print('página x ZIP, dif máx',(D.loc[c]-A.loc[c,D.columns]).abs().max().to_dict())
A=pd.concat([A[A.index<'2026-11-26'],D]);A['tmc']=(A.t12+2*A.t24+A.tx+A.tn)/5;A=A.reindex(d.index)
# 1974: média < mínima (2 dias incoerentes) -> média anulada
bad=(o.tm<o.tn);d.loc[bad,'tm']=np.nan;print('incoerentes',bad.sum())
src=pd.DataFrame('83781 convencional',index=d.index,columns=d.columns).where(d.notna(),'')
for a,b in [('tx','tx'),('tn','tn'),('tm','tmc')]:
    m=d[a].isna()&A[b].notna();d.loc[m,a]=A.loc[m,b].round(1);src.loc[m,a]='A701 automatica'
# média a partir de Tmax/Tmin (regressão por mês) quando só a média falta
g=o[o.notna().all(axis=1)&~bad];R=[]
for mo in range(1,13):
    q=g[g.index.month==mo];X=np.c_[q.tx,q.tn,np.ones(len(q))];b=np.linalg.lstsq(X,q.tm,rcond=None)[0];R.append((q.tm-X@b).std())
    m=d.tm.isna()&d.tx.notna()&d.tn.notna()&(d.index.month==mo);d.loc[m,'tm']=(np.c_[d.tx[m],d.tn[m],np.ones(m.sum())]@b).round(1);src.loc[m,'tm']='estimada de Tmax e Tmin'
print('erro padrão regressão',np.round(R,2))
# ajuste só para o gráfico
e=(A.tmc-o.tm);v1,v2=e[:'2019'].mean(),e['2020':].mean();print('viés A701 tm',v1,v2)
adj=d.tm.copy();m=src.tm=='A701 automatica';adj[m&(d.index<'2020')]-=v1;adj[m&(d.index>='2020')]-=v2
for k in d: print(k,'faltavam',o[k].isna().sum(),'faltam',d[k].isna().sum(),src[k].value_counts().to_dict())
f=lambda s:s.map(lambda x:'null' if pd.isna(x) else f'{x:.1f}'.replace('.',','))
L=raw[:10]+[raw[10]+'ORIGEM TEMP MAXIMA;ORIGEM TEMP MEDIA;ORIGEM TEMP MINIMA;TEMP MEDIA AJUSTADA PARA O GRAFICO(°C);']
F={k:f(d[k]) for k in d};fa=adj.map(lambda x:'null' if pd.isna(x) else f'{x:.2f}'.replace('.',','))
for i,l in enumerate(raw[11:11+len(d)]):
    p=l.split(';');assert p[0]==str(d.index[i].date())
    for col,k in [(4,'tx'),(5,'tm'),(6,'tn')]:
        if src[k].iloc[i]!='83781 convencional':p[col]=F[k].iloc[i]
    L.append(';'.join(p[:10]+[src.tx.iloc[i],src.tm.iloc[i],src.tn.iloc[i],fa.iloc[i],'']))
open(OUT+'/mirante_santana_1961-2026_completada.csv','w',encoding='utf8').write('\n'.join(L)+'\n')
M=adj.resample('MS').mean();n=adj.resample('MS').count();M[n<20]=np.nan
print('meses sem dado',[str(x)[:7] for x in M[M.isna()].index],'meses <25 dias',n[(n<25)&(n>=20)].to_dict())
base=M['1961':'1990'].groupby(M['1961':'1990'].index.month).mean();an=M-base.reindex(M.index.month).values
r=an.rolling(12,min_periods=9).mean();r.iloc[:11]=np.nan
print('mensal',an.min(),an.idxmin(),an.max(),an.idxmax());print('12m',r.min(),r.idxmin(),r.max(),r.idxmax())
Y=an.groupby(an.index.year).mean();print(Y.round(2).to_dict());print('décadas',an.groupby(an.index.year//10*10).mean().round(2).to_dict());print('top',r[r.index.month==12].sort_values().tail(6).round(2).to_dict())
raw_an=(d.tm.resample('MS').mean().where(n>=20)-base.reindex(M.index.month).values);print('sem ajuste, 2020-26',raw_an['2020':].groupby(raw_an['2020':].index.year).mean().round(2).to_dict())
j=lambda s:[None if pd.isna(x) else round(float(x),3) for x in s]
json.dump({'an':j(an),'r12':j(r),'t':j(M.round(2)),'base':j(base)},open(OUT+'/data.json','w'))
