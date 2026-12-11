"""Task 3 - Customer Cohort & Churn Analytics (IBM Telco Churn)"""
import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt, seaborn as sns
from matplotlib.backends.backend_pdf import PdfPages
import textwrap, sys
plt.rcParams['text.parse_math']=False
SRC = sys.argv[1] if len(sys.argv)>1 else 'data/telco_customer_churn.csv'
OUT = sys.argv[2] if len(sys.argv)>2 else 'output'

# 1. Load & clean
d = pd.read_csv(SRC)
d['TotalCharges'] = pd.to_numeric(d['TotalCharges'], errors='coerce')
d['TotalCharges'] = d['TotalCharges'].fillna(0)          # 11 new customers (tenure 0)
d['churn'] = (d.Churn=='Yes').astype(int)

# 2. Baseline churn
N=len(d); base=d.churn.mean()*100

# 3. Cohorts
d['TenureCohort']=pd.cut(d.tenure,[-1,12,24,36,48,60,72],labels=['0-12','13-24','25-36','37-48','49-60','61-72'])
d['ChargeBand']=pd.cut(d.MonthlyCharges,[0,35,55,75,95,200],labels=['<$35','$35-55','$55-75','$75-95','$95+'])
rate=lambda g:d.groupby(g,observed=True).churn.mean()*100
tc,ct,pm,cb,isv=[rate(c) for c in ['TenureCohort','Contract','PaymentMethod','ChargeBand','InternetService']]

# Retention matrix: contract x tenure cohort = % still active (1 - churn rate)
churn_mat=d.pivot_table(index='Contract',columns='TenureCohort',values='churn',aggfunc='mean',observed=True)*100
ret_mat=100-churn_mat
cnt_mat=d.pivot_table(index='Contract',columns='TenureCohort',values='churn',aggfunc='count',observed=True)

# Kaplan-Meier retention curves
def km(df):
    t=np.arange(0,73);s=1;out=[]
    for x in t:
        at=(df.tenure>=x).sum();ev=((df.tenure==x)&(df.churn==1)).sum()
        if x>0 and at>0:s*=1-ev/at
        out.append(s*100)
    return t,out

# High-risk segments
d['NoTechSupport']=d.TechSupport=='No'
fiber_nts=d[(d.InternetService=='Fiber optic')&(d.TechSupport=='No')]
risk=d.groupby(['InternetService','TechSupport'],observed=True).churn.agg(['mean','count']).reset_index();risk['mean']*=100
combo=d[(d.Contract=='Month-to-month')&(d.InternetService=='Fiber optic')&(d.PaymentMethod=='Electronic check')]
heat_svc=d[d.InternetService!='No'].pivot_table(index='InternetService',columns='TechSupport',values='churn',aggfunc='mean')*100
heat_pay=d.pivot_table(index='PaymentMethod',columns='Contract',values='churn',aggfunc='mean')*100

# 4. Charts / PDF
NAVY,BLUE,RED,GREEN='#0B2545','#1F6FEB','#D64545','#2E9E6B'
def hdr(fig,t,s=''):
    fig.patches.append(plt.Rectangle((0,.93),1,.07,transform=fig.transFigure,color=NAVY))
    fig.text(.03,.965,t,color='w',fontsize=18,weight='bold',va='center');fig.text(.97,.965,s,color='#C7D2FE',fontsize=10,ha='right',va='center')
def bar(ax,s,title,color=BLUE):
    b=ax.bar(s.index.astype(str),s.values,color=color);ax.axhline(base,ls='--',c='grey',lw=1)
    for r,v in zip(b,s.values):ax.text(r.get_x()+r.get_width()/2,v+.6,f'{v:.1f}%',ha='center',fontsize=9)
    ax.set_title(title,loc='left',weight='bold',color=NAVY);ax.set_ylabel('Churn %');ax.set_ylim(0,max(s.max()*1.2,base*1.2))
    for q in['top','right']:ax.spines[q].set_visible(False);
    ax.tick_params(axis='x',labelsize=8)
pdf=PdfPages(f'{OUT}/Churn_Analysis_Report.pdf')
# p1 summary
fig=plt.figure(figsize=(16.5,11.7));hdr(fig,'Customer Cohort & Churn Analytics','IBM Telco Churn | %d customers'%N)
k=[('Customers',f'{N:,}'),('Churned',f'{d.churn.sum():,}'),('Baseline Churn Rate',f'{base:.1f}%'),('Avg Monthly Charge',f'${d.MonthlyCharges.mean():.0f}')]
for i,(a,b) in enumerate(k):
    ax=fig.add_axes([.03+i*.245,.80,.22,.1]);ax.axis('off');ax.add_patch(plt.Rectangle((0,0),1,1,fc='#F3F6FB',ec='#D5DDEA'))
    ax.text(.08,.7,a,fontsize=10,color='grey');ax.text(.08,.25,b,fontsize=22,weight='bold',color=NAVY)
ax=fig.add_axes([.05,.40,.42,.33]);bar(ax,tc,'Churn % by Tenure Cohort (months)',RED)
ax=fig.add_axes([.55,.40,.4,.33]);bar(ax,ct,'Churn % by Contract Type',BLUE)
ax=fig.add_axes([.05,.06,.42,.27]);bar(ax,pm,'Churn % by Payment Method',BLUE);ax.tick_params(axis='x',labelsize=7)
ax=fig.add_axes([.55,.06,.4,.27]);bar(ax,cb,'Churn % by Monthly Charge Band',RED)
pdf.savefig(fig);plt.close(fig)
# p2 retention matrix + KM
fig=plt.figure(figsize=(16.5,11.7));hdr(fig,'Cohort Retention Matrix & Retention Curves','Contract vintage x Tenure cohort')
ax=fig.add_axes([.07,.55,.42,.3]);sns.heatmap(ret_mat,annot=True,fmt='.1f',cmap='RdYlGn',vmin=40,vmax=100,cbar_kws={'label':'% retained'},ax=ax)
ax.set_title('Cohort Retention Matrix (% customers retained)',loc='left',weight='bold',color=NAVY);ax.set_xlabel('Tenure cohort (months)');ax.set_ylabel('')
ax=fig.add_axes([.58,.55,.38,.3]);sns.heatmap(churn_mat,annot=True,fmt='.1f',cmap='Reds',cbar_kws={'label':'% churned'},ax=ax)
ax.set_title('Churn Heatmap (% churned)',loc='left',weight='bold',color=NAVY);ax.set_xlabel('Tenure cohort (months)');ax.set_ylabel('')
ax=fig.add_axes([.07,.08,.42,.35])
for c,col in zip(['Month-to-month','One year','Two year'],[RED,BLUE,GREEN]):
    t,s=km(d[d.Contract==c]);ax.step(t,s,where='post',label=c,color=col,lw=2.2)
ax.set_title('Kaplan-Meier Retention Curve by Contract',loc='left',weight='bold',color=NAVY);ax.set_xlabel('Tenure (months)');ax.set_ylabel('% retained');ax.legend(frameon=False);ax.grid(alpha=.25)
ax=fig.add_axes([.58,.08,.38,.35])
for c,col in zip(['Fiber optic','DSL','No'],[RED,BLUE,GREEN]):
    t,s=km(d[d.InternetService==c]);ax.step(t,s,where='post',label=c if c!='No' else 'No internet',color=col,lw=2.2)
ax.set_title('Retention Curve by Internet Service',loc='left',weight='bold',color=NAVY);ax.set_xlabel('Tenure (months)');ax.legend(frameon=False);ax.grid(alpha=.25)
pdf.savefig(fig);plt.close(fig)
# p3 service tier heatmaps
fig=plt.figure(figsize=(16.5,11.7));hdr(fig,'Churn by Service Tier & High-Risk Segments','')
ax=fig.add_axes([.07,.55,.35,.3]);sns.heatmap(heat_svc,annot=True,fmt='.1f',cmap='Reds',ax=ax,cbar_kws={'label':'% churned'})
ax.set_title('Churn %: Internet Service x Tech Support',loc='left',weight='bold',color=NAVY);ax.set_ylabel('')
ax=fig.add_axes([.52,.55,.44,.3]);sns.heatmap(heat_pay,annot=True,fmt='.1f',cmap='Reds',ax=ax,cbar_kws={'label':'% churned'})
ax.set_title('Churn %: Payment Method x Contract',loc='left',weight='bold',color=NAVY);ax.set_ylabel('');ax.tick_params(axis='x',labelsize=8)
seg=[('Fiber optic + No Tech Support',fiber_nts),('M2M + Fiber + Electronic check',combo),('Tenure 0-12 + Month-to-month',d[(d.tenure<=12)&(d.Contract=='Month-to-month')]),('Two-year contract',d[d.Contract=='Two year'])]
ax=fig.add_axes([.07,.1,.88,.32]);names=[s[0] for s in seg];vals=[s[1].churn.mean()*100 for s in seg]
b=ax.barh(names,vals,color=[RED,RED,RED,GREEN]);ax.axvline(base,ls='--',c='grey')
for r,(n,s) in zip(b,seg):ax.text(r.get_width()+.8,r.get_y()+.4,f'{s.churn.mean()*100:.1f}%  (n={len(s):,})',fontsize=11)
ax.set_xlim(0,max(vals)*1.25);ax.set_title('High-risk segments vs baseline (dashed)',loc='left',weight='bold',color=NAVY);ax.invert_yaxis()
for q in['top','right']:ax.spines[q].set_visible(False)
pdf.savefig(fig);plt.close(fig)
# p4 insights + recs
m2m=ct['Month-to-month'];tw=ct['Two year'];f=isv['Fiber optic'];ec=pm['Electronic check']
ts_y=d[d.TechSupport=='Yes'].churn.mean()*100;ts_n=d[(d.TechSupport=='No')&(d.InternetService!='No')].churn.mean()*100
ins=[f'Baseline churn is {base:.1f}% ({d.churn.sum():,} of {N:,} customers).',
f'New customers are most at risk: {tc.iloc[0]:.1f}% churn in months 0-12 vs {tc.iloc[-1]:.1f}% after 5 years.',
f'Contract is the strongest driver: Month-to-month {m2m:.1f}% vs Two-year {tw:.1f}%.',
f'Fiber optic churn is {f:.1f}% vs DSL {isv["DSL"]:.1f}%; Fiber users without Tech Support churn {fiber_nts.churn.mean()*100:.1f}% (n={len(fiber_nts):,}).',
f'Tech Support matters: {ts_y:.1f}% churn with it vs {ts_n:.1f}% without (internet users).',
f'Electronic check users churn {ec:.1f}% vs {pm.drop("Electronic check").mean():.1f}% for other payment methods.',
f'Higher monthly charges raise risk: {cb.iloc[0]:.1f}% (<$35) vs {cb.loc["$75-95"]:.1f}% ($75-95).',
f'Worst segment: Month-to-month + Fiber + E-check = {combo.churn.mean()*100:.1f}% churn (n={len(combo):,}).']
rec=['1. Onboarding program for first 12 months (welcome calls, month-3 and month-6 check-ins).',
'2. Offer discounts/incentives to move Month-to-month customers to 1- or 2-year contracts.',
'3. Bundle free or discounted Tech Support (and Online Security) for all Fiber optic customers.',
'4. Promote autopay (credit card / bank transfer) with a small credit to reduce e-check dependence.',
'5. Review Fiber pricing and service quality; target high-bill ($75+) customers with loyalty plans.',
'6. Build a churn-risk score from these drivers and run proactive retention outreach monthly.']
fig=plt.figure(figsize=(16.5,11.7));hdr(fig,'Key Findings & Strategic Retention Recommendations','')
fig.text(.05,.88,'Key Findings',fontsize=16,weight='bold',color=NAVY)
for i,t in enumerate(ins):fig.text(.05,.83-i*.045,'•  '+t,fontsize=12.5,color=NAVY)
fig.text(.05,.43,'Recommendations',fontsize=16,weight='bold',color=GREEN)
for i,t in enumerate(rec):fig.text(.05,.38-i*.05,t,fontsize=12.5,color=NAVY)
pdf.savefig(fig);plt.close(fig);pdf.close()
# extra: standalone heatmap png
fig,ax=plt.subplots(figsize=(9,4));sns.heatmap(ret_mat,annot=True,fmt='.1f',cmap='RdYlGn',vmin=40,vmax=100,ax=ax);ax.set_title('Cohort Retention Matrix (% retained)');plt.tight_layout();plt.savefig(f'{OUT}/cohort_retention_matrix.png',dpi=150)
print(ret_mat.round(1));print(cnt_mat);print('\n'.join(ins))
