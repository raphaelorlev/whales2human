"""Draw the overlapping history losses from the saved insertion trace."""
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

root = Path(__file__).resolve().parent
rows = [line.split() for line in (root/'inserts.txt').read_text().splitlines() if line.startswith('25 ')]
last = [list(map(int,r[-1].split(','))) for r in rows]
lo, hi = min(map(min,last)), max(map(max,last))
assert len(rows)==5 and len(set(sum(last, [])))==17 and sum(map(len,last))==24
ink, green, ochre, grey = '#173746','#00755f','#ae5119','#e8eff2'
fig, ax = plt.subplots(figsize=(9.6,4.2))
fig.subplots_adjust(left=.218, right=.968, bottom=.255, top=.73)
fig.text(.045,.889,'Five extra peaks broke 17 overlapping runs',fontsize=16,weight='bold',color=ink)
fig.text(.045,.797,'Pair 25, Cape Hatteras   ·   Each filled square marks one interrupted six-click run.',
         fontsize=10.5,color=ink)
for i, (row, indices) in enumerate(zip(rows,last)):
    color = green if row[5]=='1' else ochre
    for j in range(lo,hi+1):
        ax.add_patch(Rectangle((j-.452,i-.425),.904,.85,facecolor=color if j in indices else grey))
    ax.text(lo-.92,i,f'{int(row[2])/16000:7.2f} s    +{float(row[3]):.2f} ms',ha='right',va='center',
            color=ink,fontsize=9.8)
ax.text(lo-.87,-.82,'Time     Delay',ha='right',color=ink,size=9.5,weight='bold')
ax.set(xlim=(lo-.5,hi+.5),ylim=(4.5,-.5),xticks=range(lo,hi+1),yticks=[])
ax.tick_params(colors=ink,length=0,labelsize=8.8,pad=5)
ax.spines[:].set_visible(False)
ax.set_xlabel('Last mark of each run, numbered from zero in the clip',size=10,labelpad=7,color=ink)
for x,c,word in [(.047,green,'Also detected in the unmixed clip'),(.535,ochre,'No qualifying unmixed match')]:
    fig.add_artist(Rectangle((x,.047),.016,.035,transform=fig.transFigure,facecolor=c))
    fig.text(x+.025,.049,word,size=10,color=ink)
fig.savefig(root/'overlap.png',dpi=150)
