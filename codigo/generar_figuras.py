"""Genera las figuras del análisis exploratorio (censos bovinos ICA 2023-2025).
Uso: python generar_figuras.py Validacion_censos_ICA.xlsx
Los archivos PNG se escriben en la carpeta figuras/."""
import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import sys, os
X = sys.argv[1] if len(sys.argv) > 1 else 'Validacion_censos_ICA.xlsx'
OUT = 'figuras/'; os.makedirs(OUT, exist_ok=True)
BLUE='#257de0'; ORANGE='#f47230'; INK='#191919'; GREY='#666666'; LIGHT='#d9d9d9'; DEEP='#0b3d7a'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.edgecolor':'#999999','axes.labelcolor':GREY,'xtick.color':GREY,'ytick.color':GREY,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':100})
fmt=lambda v:f'{v:,.0f}'.replace(',','.')
m=pd.read_excel(X,sheet_name='Municipal_2023_2025',dtype={'COD_DANE':str})
ar=pd.read_excel(X,sheet_name='Arauca_bovinos',header=2); ar=ar[pd.to_numeric(ar['Bovinos 2023'],errors='coerce').notna()]
ed=pd.read_excel(X,sheet_name='Arauca_edades',header=2)
ed=ed[pd.to_numeric(ed['Año'],errors='coerce').notna()]
dep=m.groupby(['ANIO','DEPARTAMENTO'])['TOTAL BOVINOS'].sum().unstack(0)
FIX={'Puerto Rondon':'Puerto Rondón','Cordoba':'Córdoba','Caqueta':'Caquetá','Choco':'Chocó','Bogota D.C.':'Bogotá D.C.','Boyaca':'Boyacá','Atlantico':'Atlántico','Quindio':'Quindío','Guainia':'Guainía','Vaupes':'Vaupés','San Andres Y Providencia':'San Andrés y Providencia','Norte De Santander':'Norte de Santander','Valle Del Cauca':'Valle del Cauca','Bolivar':'Bolívar','Narino':'Nariño','Nariño':'Nariño'}
def tidy(n):
    t=n.title(); return FIX.get(t,t)

# ---- F1 concentración (curva acumulada) 2025
d=dep[2025].sort_values(ascending=False); cum=d.cumsum()/d.sum()*100
fig,ax=plt.subplots(figsize=(6.3,3.4))
ax.plot(range(1,len(d)+1),cum.values,color=BLUE,lw=2,marker='o',ms=4)
r=list(d.index).index('ARAUCA')+1
ax.plot([r],[cum.iloc[r-1]],'o',ms=10,color=ORANGE,mec='white',mew=1.5,zorder=5)
ax.annotate(f'Arauca: puesto {r} de {len(d)}\n{d["ARAUCA"]/d.sum()*100:.1f} % del hato nacional',xy=(r,cum.iloc[r-1]),xytext=(r+4,cum.iloc[r-1]-30),fontsize=9,color=INK,arrowprops=dict(arrowstyle='-',color=GREY))
ax.text(5.6,cum.iloc[4]-9,f'Los 5 primeros departamentos\nconcentran {cum.iloc[4]:.0f} %',fontsize=8,color=GREY,ha='left',va='top')
ax.plot([5],[cum.iloc[4]],'o',ms=6,color=BLUE)
ax.set_xlabel('Departamentos ordenados de mayor a menor inventario bovino'); ax.set_ylabel('Porcentaje acumulado del hato nacional (%)')
ax.set_ylim(0,105); ax.set_xlim(0.5,len(d)+0.5); ax.grid(axis='y',color='#eeeeee'); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig(OUT+'f_concentracion.png',dpi=200); plt.close()
print('Arauca rank',r,d['ARAUCA'],d.sum(), 'top5',cum.iloc[4],'top10',cum.iloc[9])

# ---- F2 mapa esquemático
xy={'ARAUCA':(-70.759,7.085),'ARAUQUITA':(-71.426,7.029),'CRAVO NORTE':(-70.204,6.302),'FORTUL':(-71.771,6.793),'PUERTO RONDON':(-71.105,6.281),'SARAVENA':(-71.873,6.940),'TAME':(-71.736,6.460)}
fig,ax=plt.subplots(figsize=(6.3,3.9))
for _,row in ar[ar['Municipio']!='Total Arauca'].iterrows():
    x,y=xy[row['Municipio']]; v=row['Bovinos 2025']
    ax.scatter(x,y,s=v/700,color=BLUE,alpha=.85,edgecolor='white',linewidth=1.5,zorder=3)
    off={'SARAVENA':(0,0.2,'center'),'FORTUL':(-0.14,-0.02,'right'),'TAME':(0,-0.22,'center')}.get(row['Municipio'],(0,-0.2,'center'))
    ax.text(x+off[0],y+off[1],f"{tidy(row['Municipio'])}\n{fmt(v)}",ha=off[2],va='center',fontsize=8,color=INK,zorder=4)
ax.set_xlim(-72.6,-69.9); ax.set_ylim(5.95,7.45); ax.set_aspect('equal')
ax.set_xlabel('Longitud (°O)'); ax.set_ylabel('Latitud (°N)')
ax.text(-70.0,7.38,'Frontera con Venezuela\n(río Arauca) al norte y al oriente',ha='right',va='top',fontsize=8,color=GREY,style='italic')
ax.text(-70.0,5.99,'Mapa esquemático, no a escala',fontsize=7.5,color=GREY,ha='right',style='italic')
ax.grid(color='#eeeeee'); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig(OUT+'f_mapa.png',dpi=200); plt.close()

# ---- F3 series de tiempo (pequeños múltiplos)
muni=[x for x in ar['Municipio'] if x!='Total Arauca']
fig,axs=plt.subplots(2,4,figsize=(6.5,3.9)); axs=axs.ravel()
for i,mn in enumerate(muni+['Total Arauca']):
    row=ar[ar['Municipio']==mn].iloc[0]; v=[row['Bovinos 2023'],row['Bovinos 2024'],row['Bovinos 2025']]
    a=axs[i]; a.plot([2023,2024,2025],v,color=BLUE,lw=2,marker='o',ms=5)
    if mn in ('TAME','CRAVO NORTE'):
        a.plot([2024],[v[1]],'o',ms=8,color=ORANGE,mec='white',mew=1.2,zorder=5)
    a.set_title(tidy(mn),fontsize=8.5,color=INK,loc='left',fontweight='bold')
    a.set_ylim(0,max(v)*1.25); a.set_xticks([2023,2024,2025]); a.tick_params(labelsize=7)
    a.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda t,_:f'{t/1000:.0f}'))
    a.grid(axis='y',color='#eeeeee'); a.set_axisbelow(True)
axs[7].set_visible(True)
fig.supylabel('Miles de bovinos',fontsize=8,color=GREY,x=0.01)
fig.text(0.5,0.005,'Naranja: valor 2024 atípico (Tame ↑ 43 %, Cravo Norte ↓ 28 %) que se compensa a nivel departamental.',ha='center',fontsize=7.5,color=GREY)
fig.tight_layout(rect=(0.02,0.03,1,1)); fig.savefig(OUT+'f_series.png',dpi=200); plt.close()

# ---- F4 mapa de calor: composición por edad y sexo 2025
e=ed[ed['Año'].astype(int)==2025].set_index('Municipio')
cols=['Terneras <1','Terneros <1','Hembras 1-2','Machos 1-2','Hembras 2-3','Machos 2-3','Hembras >3','Machos >3']
pct=e[cols].div(e[cols].sum(axis=1),axis=0)*100
pct=pct.loc[[x for x in ['ARAUCA','ARAUQUITA','CRAVO NORTE','FORTUL','PUERTO RONDON','SARAVENA','TAME'] if x in pct.index]]
fig,ax=plt.subplots(figsize=(6.3,3.4))
from matplotlib.colors import LinearSegmentedColormap
cm=LinearSegmentedColormap.from_list('b',['#eaf2fc','#257de0','#0b3d7a'])
im=ax.imshow(pct.values,cmap=cm,aspect='auto',vmin=0,vmax=pct.values.max())
ax.set_xticks(range(len(cols))); ax.set_xticklabels(cols,rotation=30,ha='right',fontsize=8)
ax.set_yticks(range(len(pct))); ax.set_yticklabels([tidy(i) for i in pct.index],fontsize=8.5)
for i in range(pct.shape[0]):
    for j in range(pct.shape[1]):
        v=pct.values[i,j]; ax.text(j,i,f'{v:.0f}',ha='center',va='center',fontsize=8,color='white' if v>pct.values.max()*0.55 else INK)
for s in ax.spines.values(): s.set_visible(False)
cb=fig.colorbar(im,ax=ax,fraction=0.03,pad=0.02); cb.set_label('% del hato municipal',fontsize=8,color=GREY); cb.outline.set_visible(False)
fig.tight_layout(); fig.savefig(OUT+'f_calor.png',dpi=200); plt.close()

# ---- F5 tamaño de finca: Arauca vs Colombia 2023 (puntos conectados)
cl=['FINCAS 1-50','FINCAS 51-100','FINCAS 101-500','FINCAS 501+']; lab=['1–50','51–100','101–500','501 o más']
a23=m[(m['ANIO']==2023)]
na=a23[cl].sum(); na=na/na.sum()*100
aa=a23[a23['DEPARTAMENTO']=='ARAUCA'][cl].sum(); aa=aa/aa.sum()*100
fig,ax=plt.subplots(figsize=(6.3,2.9))
y=np.arange(4)[::-1]
for i,yy in enumerate(y): ax.plot([na.iloc[i],aa.iloc[i]],[yy,yy],color=LIGHT,lw=3,zorder=1)
ax.scatter(na.values,y,s=70,color='#8a8a8a',zorder=3,label='Colombia'); ax.scatter(aa.values,y,s=70,color=BLUE,zorder=3,label='Arauca')
for i,yy in enumerate(y):
    ax.text(max(na.iloc[i],aa.iloc[i])+2.2,yy,f'Arauca {aa.iloc[i]:.1f} %  ·  Colombia {na.iloc[i]:.1f} %',va='center',fontsize=8,color=INK)
ax.set_yticks(y); ax.set_yticklabels(lab); ax.set_ylabel('Animales por finca'); ax.set_xlabel('Porcentaje de fincas con bovinos (%)')
ax.set_xlim(-3,138); ax.set_xticks([0,20,40,60,80,100]); ax.legend(frameon=False,loc='lower right',fontsize=8); ax.grid(axis='x',color='#eeeeee'); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig(OUT+'f_fincas.png',dpi=200); plt.close()
print(aa.round(1).to_dict(), na.round(1).to_dict())

# ---- F6 variación departamental 2023-2025 (lollipop divergente)
ch=((dep[2025]/dep[2023]-1)*100).dropna().sort_values()
fig,ax=plt.subplots(figsize=(6.3,5.2))
yy=np.arange(len(ch))
cols_=[BLUE if v>=0 else ORANGE for v in ch.values]
ax.hlines(yy,0,ch.values,color=cols_,lw=2); ax.scatter(ch.values,yy,color=cols_,s=28,zorder=3)
ax.axvline(0,color='#999999',lw=1)
ax.set_yticks(yy); ax.set_yticklabels([tidy(i) for i in ch.index],fontsize=7)
for lbl in ax.get_yticklabels():
    if lbl.get_text()=='Arauca': lbl.set_fontweight('bold'); lbl.set_color(INK)
ai=list(ch.index).index('ARAUCA'); ax.scatter([ch['ARAUCA']],[ai],s=90,color=BLUE,edgecolor=INK,linewidth=1.5,zorder=4)
ax.annotate(f'Arauca {ch["ARAUCA"]:+.1f} %',xy=(ch['ARAUCA'],ai),xytext=(ch['ARAUCA']+6,ai+2.3),fontsize=8.5,color=INK,arrowprops=dict(arrowstyle='-',color=GREY))
ax.set_xlabel('Variación del inventario bovino 2023→2025 (%)'); ax.grid(axis='x',color='#eeeeee'); ax.set_axisbelow(True)
ax.legend(handles=[plt.Line2D([],[],marker='o',color=BLUE,ls='-',label='Aumenta'),plt.Line2D([],[],marker='o',color=ORANGE,ls='-',label='Disminuye')],frameon=False,loc='lower right',fontsize=8)
fig.tight_layout(); fig.savefig(OUT+'f_variacion.png',dpi=200); plt.close()
print(ch.tail(3).round(1).to_dict(), ch.head(3).round(1).to_dict(), ch['ARAUCA'])

# ---- F7 diagrama metodológico
fig,ax=plt.subplots(figsize=(6.5,4.2)); ax.set_xlim(0,100); ax.set_ylim(0,66); ax.axis('off')
def box(x,y,w,h,title,body,fc='#eaf2fc',ec=BLUE):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.4,rounding_size=1.5',fc=fc,ec=ec,lw=1.4))
    ax.text(x+w/2,y+h-2.2,title,ha='center',va='top',fontsize=8,fontweight='bold',color=INK)
    ax.text(x+w/2,y+h-6.5,body,ha='center',va='top',fontsize=6.8,color=INK,linespacing=1.35)
def arrow(x1,y1,x2,y2,c=GREY):
    ax.add_patch(FancyArrowPatch((x1,y1),(x2,y2),arrowstyle='-|>',mutation_scale=11,color=c,lw=1.4))
ax.text(1,64,'Componente cuantitativo',fontsize=8,color=BLUE,fontweight='bold',va='top')
w=16.5;g=3.2;y=39;h=21
S=[('1. Datos','Censos ICA\nMovilización (GSMI)\nClima IDEAM\nEventos sanitarios'),('2. Calidad y EDA','Validación\nSeries de tiempo\nMapas y redes\nTablas descriptivas'),('3. Variables','Rezagos climáticos\nCentralidad de red\nEstacionalidad\nClase de finca'),('4. Modelado','Regresión logística\nRandom Forest\nXGBoost\nValidación cruzada'),('5. DSS','Mapa de riesgo\nAlertas\nDashboard')]
for i,(t,b) in enumerate(S):
    x=1+i*(w+g); box(x,y,w,h,t,b)
    if i<4: arrow(x+w+0.6,y+h/2,x+w+g-0.6,y+h/2)
ax.text(1,33,'Componente cualitativo',fontsize=8,color=ORANGE,fontweight='bold',va='top')
Q=[('Entrevistas y\ngrupos focales','Actores del sistema\nde vigilancia'),('Análisis temático','Teoría fundamentada\nCodificación'),('Barreras sociotécnicas','Subregistro\nConfianza institucional')]
y2=8;h2=19;w2=19.5
for i,(t,b) in enumerate(Q):
    x=1+i*(w2+4.5); box(x,y2,w2,h2,t,b,fc='#fdece3',ec=ORANGE)
    if i<2: arrow(x+w2+0.6,y2+h2/2,x+w2+3.9,y2+h2/2,ORANGE)
box(72,y2,26.5,h2,'Triangulación','Convergencia entre\nmodelo y realidad\ninstitucional\n→ Recomendaciones',fc='#f0f0f0',ec=GREY)
arrow(1+2*(w2+4.5)+w2+0.6,y2+h2/2,71.4,y2+h2/2,ORANGE)
arrow(1+3*(w+g)+w/2+3,y-0.8,85,y2+h2+0.8,BLUE)
fig.tight_layout(pad=0.3); fig.savefig(OUT+'f_diagrama.png',dpi=200); plt.close()
print('ok')
