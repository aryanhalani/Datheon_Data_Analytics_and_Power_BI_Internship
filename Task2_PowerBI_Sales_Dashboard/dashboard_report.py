import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt, squarify
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.ticker import FuncFormatter
d=pd.read_csv('data/superstore_sales.csv').dropna(subset=['Order ID']).dropna(subset=['Order ID'])
print(d.isna().sum()[lambda s:s>0])
d=d.dropna(subset=['Order Date']).copy();d['Order Date']=pd.to_datetime(d['Order Date']);d['Y']=d['Order Date'].dt.year.astype(int)
d['M']=d['Order Date'].dt.to_period('M')
S,P,O=d.Sales.sum(),d.Profit.sum(),d['Order ID'].nunique()
yr=d.groupby('Y').agg(s=('Sales','sum'),p=('Profit','sum'),o=('Order ID','nunique'))
yr['g']=yr.s.pct_change()*100
NAVY,BLUE,GREEN,RED,GREY='#0B2545','#1F6FEB','#2E9E6B','#D64545','#6B7280'
k=lambda x:FuncFormatter(lambda v,_:f'${v/1e3:,.0f}K')
def header(fig,title,sub):
    fig.patches.append(plt.Rectangle((0,0.93),1,0.07,transform=fig.transFigure,color=NAVY))
    fig.text(0.03,0.962,title,color='white',fontsize=18,weight='bold',va='center')
    fig.text(0.97,0.962,sub,color='#C7D2FE',fontsize=10,ha='right',va='center')
def card(fig,x,y,w,h,label,val,note,col=BLUE):
    ax=fig.add_axes([x,y,w,h]);ax.axis('off')
    ax.add_patch(plt.Rectangle((0,0),1,1,fc='#F3F6FB',ec='#D5DDEA',transform=ax.transAxes))
    ax.add_patch(plt.Rectangle((0,0),0.02,1,fc=col,transform=ax.transAxes))
    ax.text(.08,.75,label,fontsize=9,color=GREY,transform=ax.transAxes)
    ax.text(.08,.38,val,fontsize=20,weight='bold',color=NAVY,transform=ax.transAxes)
    ax.text(.08,.1,note,fontsize=8,color=GREEN if '▲' in note else (RED if '▼' in note else GREY),transform=ax.transAxes)
def styl(ax):
    for s in ['top','right']:ax.spines[s].set_visible(False)
    ax.grid(axis='y',alpha=.25)
pdf=PdfPages('output/Superstore_Executive_Dashboard.pdf')
# PAGE 1
fig=plt.figure(figsize=(16.5,11.7));header(fig,'Executive Sales & Profit Dashboard','Superstore | Jan 2015 – Dec 2018 | All Regions')
g=yr.g.iloc[-1]
card(fig,.03,.80,.22,.1,'TOTAL SALES',f'${S/1e6:.2f}M',f'2018 YoY ▲ {g:.1f}%' if g>0 else f'2018 YoY ▼ {g:.1f}%')
card(fig,.27,.80,.22,.1,'TOTAL PROFIT',f'${P/1e3:,.0f}K',f'2018 YoY {"▲" if yr.p.pct_change().iloc[-1]>0 else "▼"} {yr.p.pct_change().iloc[-1]*100:.1f}%',GREEN)
card(fig,.51,.80,.22,.1,'PROFIT MARGIN %',f'{P/S*100:.1f}%','Profit ÷ Sales','#F59E0B')
card(fig,.75,.80,.22,.1,'TOTAL ORDERS',f'{O:,}',f'Avg order ${S/O:,.0f}','#8B5CF6')
ax=fig.add_axes([.05,.42,.9,.31]);m=d.groupby('M').Sales.sum();x=m.index.to_timestamp()
ax.plot(x,m.values,color=BLUE,lw=2.2,marker='o',ms=3);ax.fill_between(x,m.values,alpha=.12,color=BLUE)
ax.set_title('Monthly Sales Trend',loc='left',weight='bold',color=NAVY);ax.yaxis.set_major_formatter(k(0));styl(ax)
ax=fig.add_axes([.05,.06,.4,.28]);ax.bar(yr.index.astype(str),yr.s,color=BLUE)
for i,(v,gg) in enumerate(zip(yr.s,yr.g)):ax.text(i,v,f'${v/1e3:,.0f}K'+('' if np.isnan(gg) else f'\n{gg:+.1f}% YoY'),ha='center',va='bottom',fontsize=9)
ax.set_title('Yearly Sales & YoY Growth %',loc='left',weight='bold',color=NAVY);ax.set_ylim(0,yr.s.max()*1.25);ax.yaxis.set_major_formatter(k(0));styl(ax)
ax=fig.add_axes([.55,.06,.4,.28]);cols=[GREEN if v>0 else RED for v in yr.p.diff().fillna(1)]
ax.bar(yr.index.astype(str),yr.p,color=GREEN)
for i,v in enumerate(yr.p):ax.text(i,v,f'${v/1e3:,.0f}K\n{v/yr.s.iloc[i]*100:.1f}% margin',ha='center',va='bottom',fontsize=9)
ax.set_title('Yearly Profit & Margin',loc='left',weight='bold',color=NAVY);ax.set_ylim(0,yr.p.max()*1.3);ax.yaxis.set_major_formatter(k(0));styl(ax)
pdf.savefig(fig);plt.close(fig)
# PAGE 2
fig=plt.figure(figsize=(16.5,11.7));header(fig,'Regional & Category Performance','Treemaps sized by Sales')
r=d.groupby('Region').agg(s=('Sales','sum'),p=('Profit','sum'))
ax=fig.add_axes([.04,.52,.44,.36]);cm=plt.cm.Blues
squarify.plot(r.s,label=[f'{i}\n${a/1e3:,.0f}K\nMargin {b/a*100:.1f}%' for i,(a,b) in r.iterrows()],color=[cm(.35+.5*v/r.s.max()) for v in r.s],ax=ax,text_kwargs={'fontsize':11,'color':'white','weight':'bold'},pad=True)
ax.axis('off');ax.set_title('Sales by Region',loc='left',weight='bold',color=NAVY)
sc=d.groupby(['Category','Sub-Category']).agg(s=('Sales','sum'),p=('Profit','sum')).reset_index();sc['m']=sc.p/sc.s*100
ax=fig.add_axes([.52,.52,.44,.36]);cs=[plt.cm.RdYlGn(np.clip((v+10)/40,0,1)) for v in sc.m]
squarify.plot(sc.s,label=[f'{a}\n${b/1e3:,.0f}K\n{c:.1f}%' for a,b,c in zip(sc['Sub-Category'],sc.s,sc.m)],color=cs,ax=ax,text_kwargs={'fontsize':8},pad=True)
ax.axis('off');ax.set_title('Sub-Category Treemap (size=Sales, colour=Profit Margin)',loc='left',weight='bold',color=NAVY)
ct=d.groupby('Category').agg(s=('Sales','sum'),p=('Profit','sum'))
ax=fig.add_axes([.05,.08,.4,.33]);w=.38;xx=np.arange(len(ct))
ax.bar(xx-w/2,ct.s,w,label='Sales',color=BLUE);ax.bar(xx+w/2,ct.p,w,label='Profit',color=GREEN);ax.set_xticks(xx);ax.set_xticklabels(ct.index)
ax.legend(frameon=False);ax.yaxis.set_major_formatter(k(0));ax.set_title('Category: Sales vs Profit',loc='left',weight='bold',color=NAVY);styl(ax)
ax=fig.add_axes([.55,.08,.4,.33]);rr=r.sort_values('p');ax.barh(rr.index,rr.p,color=GREEN)
for i,v in enumerate(rr.p):ax.text(v,i,f' ${v/1e3:,.0f}K',va='center')
ax.set_title('Profit by Region',loc='left',weight='bold',color=NAVY);ax.xaxis.set_major_formatter(k(0));ax.set_xlim(0,rr.p.max()*1.2)
for s in ['top','right']:ax.spines[s].set_visible(False)
pdf.savefig(fig);plt.close(fig)
# PAGE 3 matrix
fig=plt.figure(figsize=(16.5,11.7));header(fig,'Product Profitability Matrix','Sub-Category × Region (Profit Margin %)')
pv=d.pivot_table(index='Sub-Category',columns='Region',values=['Sales','Profit'],aggfunc='sum')
mm=(pv['Profit']/pv['Sales']*100);mm['Total']=d.groupby('Sub-Category').Profit.sum()/d.groupby('Sub-Category').Sales.sum()*100
mm=mm.sort_values('Total',ascending=False)
ax=fig.add_axes([.06,.1,.6,.78]);im=ax.imshow(mm.values,cmap='RdYlGn',vmin=-30,vmax=40,aspect='auto')
ax.set_xticks(range(mm.shape[1]));ax.set_xticklabels(mm.columns);ax.set_yticks(range(len(mm)));ax.set_yticklabels(mm.index)
for i in range(mm.shape[0]):
    for j in range(mm.shape[1]):ax.text(j,i,f'{mm.values[i,j]:.1f}%',ha='center',va='center',fontsize=9)
ax.xaxis.tick_top()
t=d.groupby('Sub-Category').Profit.sum().sort_values()
ax=fig.add_axes([.74,.1,.23,.78]);ax.barh(t.index,t.values,color=[RED if v<0 else GREEN for v in t.values]);ax.set_title('Total Profit by Sub-Category',loc='left',weight='bold',color=NAVY,fontsize=10)
ax.xaxis.set_major_formatter(k(0));ax.tick_params(labelsize=8)
for s in ['top','right']:ax.spines[s].set_visible(False)
pdf.savefig(fig);plt.close(fig)
# PAGE 4 insights
neg=t[t<0];top=t.index[-1];seg=d.groupby('Segment').Sales.sum()
fig=plt.figure(figsize=(16.5,11.7));header(fig,'Key Insights & Recommendations','Auto-generated from data')
ins=[f'Total Sales ${S/1e6:.2f}M, Profit ${P/1e3:,.0f}K, margin {P/S*100:.1f}% across {O:,} orders.',
f'Sales grew {yr.g.iloc[-1]:.1f}% YoY in 2018 (${yr.s.iloc[-1]/1e3:,.0f}K vs ${yr.s.iloc[-2]/1e3:,.0f}K).',
f'Best region by profit: {r.p.idxmax()} (${r.p.max()/1e3:,.0f}K); weakest margin: {(r.p/r.s).idxmin()} ({(r.p/r.s).min()*100:.1f}%).',
f'Most profitable sub-category: {top} (${t.iloc[-1]/1e3:,.0f}K).',
('Loss-making sub-categories: '+', '.join(f'{i} (${v/1e3:,.1f}K)' for i,v in neg.items())+'.') if len(neg) else 'No loss-making sub-categories.',
f'Top segment by sales: {seg.idxmax()} ({seg.max()/S*100:.0f}% of sales).',
'Recommendation: review discounting on loss-making sub-categories and replicate high-margin product mix in low-margin regions.']
for i,tx in enumerate(ins):fig.text(.05,.84-i*.08,'•  '+tx,fontsize=14,color=NAVY,wrap=True)
pdf.savefig(fig);plt.close(fig);pdf.close()
yr.to_csv('output/yearly_summary.csv');print(yr);print(ins)
