"""Generate the R5 report figures. Pass the local Hub model directory. Requires Arial."""
from pathlib import Path
import csv, sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

here=Path(__file__).resolve().parents[1] / "report"
model=Path(sys.argv[1])
def read(path):
    with (model/path).open(encoding='utf-8') as f: return list(csv.DictReader(f))
rows=read('validation/episodes.csv')
fresh=[r for r in rows if int(r['seed'])>=48]
fail=[r for r in fresh if not int(r['success'])]
paired=read('validation/comparison/paired.csv')
assert len(fresh)==250 and len(fail)==7 and len(paired)==250
assert [(int(r['seed']),int(r['id'])) for r in fail]==[(48,32),(48,37),(49,12),(49,38),(51,15),(52,18),(52,31)]
assert sum(int(r['target']) for r in fresh)==17 and sum(int(r['target']) for r in fail)==5
assert sum(float(r['by'])<6.50 for r in fresh)==165 and all(float(r['by'])<6.50 for r in fail)
for r in fresh:
    r['label']=r['seed']+' / '+r['id']
    assert int(r['target'])==(float(r['by'])<6.5 and float(r['gap_cm'])>32.27311380971554)
blue,orange,ink,gray='#2166ac','#d6561f','#1a1a1a','#595959'
plt.rcParams.update({'font.family':'Arial','font.size':8,'text.color':ink,'axes.titlesize':9,
 'axes.labelsize':9,'axes.labelcolor':ink,'axes.edgecolor':ink,'axes.linewidth':.6,
 'xtick.labelsize':8,'ytick.labelsize':8,'xtick.color':ink,'ytick.color':ink,
 'xtick.major.width':.6,'ytick.major.width':.6,'xtick.major.size':3,'ytick.major.size':3,
 'legend.fontsize':8,'legend.frameon':False,'pdf.fonttype':42})
fig=plt.figure(figsize=(6.5,5.05))
def axes(x,y,w,h,title):
    ax=fig.add_axes([x/6.5,y/5.05,w/6.5,h/5.05])
    ax.set_title(title,loc='left',pad=6,fontweight='bold')
    return ax
a=axes(.63,3.22,2.51,1.46,'(a) Training loss')
b=axes(3.86,3.22,2.47,1.46,'(b) First run per seed')
c=axes(.63,.52,4.35,1.93,'(c) Initial positions and outcomes on five new seeds')
for m,label,color in [('D','Control (547)',gray),('E','R5 (567)',blue)]:
    data=read('training/loss_'+m+'.csv')
    a.plot([int(r['step'])/1000 for r in data],[float(r['loss']) for r in data],color=color,lw=1,label=label)
a.set(xlim=(0,5),ylim=(.0195,.027),yticks=[.020,.022,.024,.026],xlabel='Training steps (thousands)',ylabel='Loss')
a.legend(ncols=2,loc='upper center',handlelength=1.4,columnspacing=1.3,handletextpad=.45,borderaxespad=.12)
seeds=[42,43,44,46,47,48,49,50,51,52]
for i,seed in enumerate(seeds):
    results=[int(r.get('E',r.get('success'))) for r in paired+fresh if int(r['seed'])==seed]
    assert len(results)==50
    b.plot(i,sum(results)*2,ls='',marker='o',ms=4.6,mec='white',mew=.5,mfc=blue if i>=5 else gray)
b.axvline(4.5,c='#8c8c8c',lw=.65,ls='--')
b.set(xlim=(-.5,9.5),ylim=(93.5,101),yticks=[94,96,98,100],xlabel='Evaluation seed',ylabel='Success rate (%)')
b.set_xticks(range(10),seeds)
for i,t in [(2,'Initial'),(7,'New')]: b.text(i,94.15,t,ha='center',color=gray)
c.fill_between([6.37,6.5],32.27311381,44,color='#f9e6db',zorder=0)
c.plot([6.37,6.5,6.5],[32.27311381,32.27311381,44],lw=.6,ls='--',color=gray,zorder=1)
for ok,mark,col,ms in [('1','o',blue,4.6),('0','X',orange,6)]:
    rs=[r for r in fresh if r['success']==ok]
    c.plot([float(r['by']) for r in rs],[float(r['gap_cm']) for r in rs],ls='',marker=mark,ms=ms,mfc=col,mec='white',mew=.5)
c.set(xlim=(6.37,6.59),ylim=(4,44),yticks=[10,20,30,40],xticks=[6.38,6.42,6.46,6.50,6.54,6.58],xlabel='Initial blue cup y (m)',ylabel='Initial cup gap (cm)')
handles=[Line2D([],[],ls='',marker=m,mfc=col,ms=sz,mec='white',mew=.5,label=lbl) for m,col,sz,lbl in [('o',blue,4.6,'Success (243)'),('X',orange,6,'Failure (7)')]]
c.legend(handles=handles,loc='upper left',bbox_to_anchor=(1.025,1.02),handlelength=1,handletextpad=.3,borderaxespad=0)
c.text(1.05,.61,'Shaded region',va='top',transform=c.transAxes,weight='bold')
c.text(1.05,.5,'12/17 solved',va='top',transform=c.transAxes)
c.text(1.05,.29,'Elsewhere',va='top',transform=c.transAxes,weight='bold')
c.text(1.05,.18,'231/233 solved',va='top',transform=c.transAxes)
for ext in ['png','pdf']: fig.savefig(here/f'act_r5.{ext}',dpi=300)
plt.close(fig)
fig=plt.figure(figsize=(6.5,3.43))
ax=fig.add_axes([.097,.17,.57,.70])
ax.set_title('Seven timeouts on new seeds',loc='left',fontweight='bold')
ax.fill_between([6.38,6.50],32.27311381,41,color='#f9e6db',zorder=0)
ax.axhline(32.27311381,ls='--',color=gray,lw=.65)
ax.set(xlim=(6.38,6.50),ylim=(22,41),xlabel='Initial blue cup y (m)',ylabel='Initial cup gap (cm)',yticks=[24,28,32,36,40])
sel=[r for r in fresh if r['success']=='1' and 6.38<=float(r['by'])<6.5 and 22<=float(r['gap_cm'])<=41]
ax.plot([float(r['by']) for r in sel],[float(r['gap_cm']) for r in sel],ls='',marker='o',ms=4,mfc='#c0d3e5',mec='white',mew=.4)
labels=[(6.426,36.1),(6.412,31.2),(6.415,23.7),(6.396,37.7),(6.477,35.6),(6.456,39.2),(6.423,28.3)]
for r,pos in zip(fail,labels):
    x,y=float(r['by']),float(r['gap_cm'])
    ax.plot(x,y,marker='X',ms=7,mfc=orange,mec='white',mew=.5,zorder=4)
    ax.annotate(r['label'],(x,y),pos,ha='center',va='center',bbox=dict(facecolor='white',pad=1,edgecolor='none',alpha=.94),arrowprops=dict(arrowstyle='-',color=gray,lw=.65,shrinkB=3))
ax.text(1.06,1,'Labels = seed / episode',weight='bold',transform=ax.transAxes,va='top')
ax.text(1.06,.89,'Episode IDs start at zero.\nAll seven reached 20 s.',transform=ax.transAxes,va='top',linespacing=1.35)
ax.text(1.06,.65,'Near-side failures',weight='bold',transform=ax.transAxes,va='top')
ax.text(1.06,.54,'Gap > 32.27 cm      5/17\nGap ≤ 32.27 cm    2/148',transform=ax.transAxes,va='top',linespacing=1.4)
ax.text(1.06,.30,'Other positions',weight='bold',transform=ax.transAxes,va='top')
ax.text(1.06,.19,'Blue y ≥ 6.50 m      0/85',transform=ax.transAxes,va='top')
for ext in ['png','pdf']: fig.savefig(here/f'act_r5_failures.{ext}',dpi=300)
