"""Two different questions, from the saved counts and frozen forecasts."""
from pathlib import Path
from statistics import mean
import csv
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

root = Path(__file__).resolve().parent


def read(name):
    with (root/name).open() as f:
        return list(csv.DictReader(f))


records = [r for r in read('counts.csv') if r['mode']=='main']
rates = [mean(float(r[key])/int(r['histories']) for r in records)
         for key in ['uniform', 'level', 'intact']]
forecasts = read('forecasts.csv')
cases = read('outcomes.csv')
observed = [mean(int(r['intact']) for r in cases if int(r['clip']) == k) for k in range(1, 19)]
predicted = [float(r['P']) for r in forecasts]

ink, green, blue, pale = '#112f44', '#007863', '#385e96', '#dce5e9'
fig, (left, right) = plt.subplots(1, 2, figsize=(10.6, 4.95), gridspec_kw={'width_ratios':[1, 1.02]})
fig.subplots_adjust(left=.065, right=.958, bottom=.19, top=.685, wspace=.37)
fig.text(.05, .902, 'Which runs of six clicks survived the mix?', size=18, color=ink, weight='bold')
fig.text(.05, .83, 'Four-channel audio from different weeks added together. Each clip has equal weight.',
         size=11, color=ink)
left.set_title('First three sites  ·  36 clips', color=ink, size=12, weight='bold', loc='left', pad=11)
left.bar([0,1,2], rates, color=['#8199ab',blue,green], width=.70)
left.set_ylim(0,.72)
left.set_yticks([0,.2,.4,.6])
left.yaxis.set_major_formatter(PercentFormatter(1))
left.set_xticks([0,1,2], ['Losses at\nrandom','Losses within\nlevel bands','Actually\nintact'])
for i,v in enumerate(rates):
    left.text(i,v+.017,f'{100*v:.1f}%',color=ink,weight='bold',ha='center',fontsize=11,
              bbox=dict(facecolor='white', edgecolor='none', pad=1))
right.set_title('Cape Hatteras  ·  18 other clips', color=ink, size=12, weight='bold', loc='left', pad=11)
right.plot([0,1],[0,1],ls='--',lw=1.4,color='#879eac',zorder=1)
right.scatter(predicted,observed,s=50,marker='o',color=green,edgecolors='white',lw=.8,zorder=3)
right.set_xlim(-.02,1.02)
right.set_ylim(-.04,1.04)
right.set_xlabel('Forecast from unmixed click levels', color=ink, labelpad=8)
right.set_ylabel('Actually intact', color=ink, labelpad=6)
for axis in (right.xaxis,right.yaxis):
    axis.set_ticks([0,.25,.5,.75,1])
    axis.set_major_formatter(PercentFormatter(1))
for ax in (left,right):
    ax.tick_params(length=0,pad=5,labelsize=10,colors=ink)
    ax.spines[:].set_visible(False)
    ax.grid(axis='y',color=pale,linewidth=.8)
    ax.set_axisbelow(True)
fig.text(.05,.034,'Left uses the known number lost. Right uses predictions frozen before mixing. The dashed line is exact agreement.',
         color='#476378',size=9.5)
fig.savefig(root/'survival.png', dpi=150)
