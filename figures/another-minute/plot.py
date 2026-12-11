"""Reproduce the four analytic figures in the portfolio's light and dark palettes."""
from pathlib import Path
from math import comb
from io import StringIO
import re
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.font_manager import fontManager
import numpy as np

OUT = Path(__file__).resolve().parent
for font in ('NotoSans-Regular.ttf', 'NotoSans-Bold.ttf'):
    path = Path('/usr/share/fonts/truetype/noto') / font
    if path.exists():
        fontManager.addfont(path)
plt.rcParams.update({'font.family':['Noto Sans','DejaVu Sans'],'font.size':10.2,
                     'axes.spines.top':False, 'axes.spines.right':False,
                     'svg.fonttype':'path','svg.hashsalt':'another-minute-december',
                     'lines.solid_capstyle':'round','lines.solid_joinstyle':'round',
                     'pdf.fonttype':42})
LIGHT = {'surface':'#ffffff','text':'#1b1d20','muted':'#5a6068','grid':'#e0e3e7',
         'quiet':'#f5f6f7','tint':'#e9f0fb','blue':'#1256b8','ochre':'#a45c00','violet':'#737594'}
DARK = {'surface':'#16191b','text':'#e7e9ec','muted':'#b6bbc1','grid':'#343b41',
        'quiet':'#1d2124','tint':'#172c47','blue':'#8fb8f7','ochre':'#efb45e','violet':'#b2b4d8'}

def label(ax, x, y, value, color, size=10, bold=False, align='left', va='center'):
    return ax.text(x,y,value,ha=align,va=va,color=color,fontsize=size,
                   weight='bold' if bold else 'normal',clip_on=False)

def rounded(ax, x, y, w, h, fill, outline, radius=0.07, thick=1):
    patch=FancyBboxPatch((x,y),w,h,boxstyle=f'round,pad=0,rounding_size={radius}',
                         linewidth=thick,edgecolor=outline,facecolor=fill)
    ax.add_patch(patch)
    return patch

def save(fig, name):
    """Export a single vector drawing that uses the embedding page's color scheme."""
    data = StringIO()
    fig.savefig(data, format='svg', facecolor=LIGHT['surface'], metadata={'Date': None})
    svg = data.getvalue()
    for token, color in LIGHT.items():
        svg = re.sub(r'(fill|stroke): ' + color + r'\b',
                     lambda m: f'{m[1]}: var(--{token}, {color})', svg)
    dark = ' '.join(f'--{token}: {color};' for token, color in DARK.items())
    svg = svg.replace('<defs>', '<style>@media (prefers-color-scheme: dark) { :root { '
                      + dark + ' } }</style>\n <defs>', 1)
    svg = '\n'.join(line.rstrip() for line in svg.splitlines()) + '\n'
    (OUT / f'{name}.svg').write_text(svg, encoding='utf-8')
    plt.close(fig)

def diagram(size, p):
    fig,ax=plt.subplots(figsize=size)
    fig.subplots_adjust(left=.01,right=.99,top=.98,bottom=.02)
    ax.set_facecolor(p['surface']);ax.axis('off')
    return fig,ax

def truth_tables(p):
    fig,ax=diagram((7.2,2.50),p)
    ax.set_xlim(0,8.5);ax.set_ylim(-.12,2.95)
    for rule,x0 in enumerate([1.37,5.63]):
        label(ax,x0+.94,2.76,['Return left','Return right'][rule],p['text'],13,True,'center')
        for row in (0,1):
            for col in (0,1):
                x=x0+col*.91;y=1.30-row*.83;known=row==col
                rounded(ax,x,y,.84,.73,p['quiet'] if known else p['tint'],
                        p['grid'] if known else p['blue'],.055,.9)
                label(ax,x+.42,y+.40,str((row,col)[rule]),p['muted'] if known else p['blue'],14,True,'center')
            label(ax,x0-.20,1.67-row*.83,str(row),p['muted'],10,align='right')
        for col in (0,1):
            label(ax,x0+col*.91+.42,2.23,str(col),p['muted'],10,align='center')
        label(ax,x0+.87,2.47,'Second input',p['muted'],9,align='center')
        ax.text(x0-.58,1.24,'First input',color=p['muted'],fontsize=9,rotation=90,ha='center',va='center')
    ax.plot([4.32,4.32],[.36,2.75],color=p['grid'],lw=.9)
    for x,style,txt in [(1.47,'quiet','Seen in the log'),(4.80,'tint','Distinguishes the rules')]:
        rounded(ax,x,.05,.22,.21,p[style],p['grid'] if style=='quiet' else p['blue'],.025,1)
        label(ax,x+.31,.155,txt,p['muted'],9.1)
    return fig

def axes(p, xlabel, ylabel, xticks, yticks):
    fig,ax=plt.subplots(figsize=(7.2,2.8))
    fig.subplots_adjust(left=.11,right=.73,bottom=.247,top=.84)
    ax.set_facecolor(p['surface'])
    ax.set_axisbelow(True)
    ax.grid(axis='y',color=p['grid'],linewidth=.7)
    for k in ('left','bottom'): ax.spines[k].set_color(p['grid'])
    ax.set_xticks(xticks);ax.set_yticks(yticks,[f'{y:.0%}' for y in yticks])
    ax.tick_params(axis='both',color=p['grid'],labelcolor=p['muted'],labelsize=9.4,length=3)
    ax.set_xlabel(xlabel,color=p['muted'],labelpad=7,fontsize=9.8)
    ax.text(-.11,1.16,ylabel,transform=ax.transAxes,color=p['text'],weight='bold',size=10.4)
    return fig,ax

def endpoint(ax,p,x,y,name,color,style='-',offset=0):
    end=ax.transData.transform((x,y))
    y_axes=ax.transAxes.inverted().transform(end)[1]
    ax.plot([1.015,1.06],[y_axes,y_axes+offset],transform=ax.transAxes,color=color,
            linestyle=style,lw=1.25,clip_on=False)
    ax.text(1.075,y_axes+offset,name,transform=ax.transAxes,color=color,ha='left',va='center',fontsize=9.5)

def witness(p):
    fig,ax=axes(p,'Number of plausible witnesses, K','Chance of recovering the reliable report',
                [1,8,16,24,32],[.5,.75,1.0])
    x=np.arange(1,33)
    ax.set_xlim(1,32);ax.set_ylim(.47,1.035)
    for memory,color,marker,style in [(16,p['blue'],'o','-'),(4,p['ochre'],'D',(0,(4,2)))]:
        vals=.5+np.minimum(x,memory)/(2*x)
        ax.plot(x,vals,color=color,ls=style,lw=2.05)
        ax.plot(memory,1,marker,color=color,markersize=5,markeredgecolor=p['surface'])
        endpoint(ax,p,32,vals[-1],f'{memory} bits',color)
    ax.axhline(.5,color=p['muted'],lw=1,ls=(0,(1.5,2)))
    endpoint(ax,p,32,.5,'Guess',p['muted'],offset=-.01)
    return fig

def majority(n,p):
    return sum(comb(n,k)*p**k*(1-p)**(n-k) for k in range(n//2+1,n+1))

def errors(p):
    fig,ax=axes(p,'Number of candidates in the vote, k','Probability that the majority is wrong',
                [1,5,9,13,17],[0,.05,.10,.15,.20])
    ax.set_xlim(1,17);ax.set_ylim(-.008,.218)
    x=list(range(1,18,2));base=.2
    for share,color,marker,style,name in [
        (1,p['ochre'],'s',(0,(4,2)),'All faults shared'),
        (.25,p['violet'],'D',(0,(5,2,1.3,2)),'¼ shared'),
        (0,p['blue'],'o','-','Independent')]:
        ys=[share*base+(1-share)*majority(n,base) for n in x]
        ax.plot(x,ys,marker=marker,ms=4.8,ls=style,color=color,lw=1.85,
                markeredgecolor=p['surface'],markeredgewidth=.8)
        endpoint(ax,p,17,ys[-1],name,color)
    return fig

def corrections(p):
    fig,ax=diagram((7.2,2.15),p)
    ax.set_xlim(0,8);ax.set_ylim(0,2.45)
    nodes={'a':(.25,.78,1.45,.85),'b':(3.0,1.36,1.62,.84),
           'c':(6.10,1.36,1.62,.84),'d':(3.0,.12,1.62,.84)}
    for first,second in [('a','b'),('b','c'),('a','d')]:
        x,y,w,h=nodes[first];u,v,ww,hh=nodes[second]
        ax.add_patch(FancyArrowPatch((x+w+.035,y+h/2),(u-.045,v+hh/2),arrowstyle='-|>',
                       mutation_scale=11,lw=1.25,color=p['muted']))
    for letter,desc,after in [('a','premise','1 → 0'),('b','a AND u','1 → 0'),
                               ('c','b OR v','1 → 1'),('d','a XOR w','1 → 0')]:
        x,y,w,h=nodes[letter];same=letter=='c';col=p['ochre'] if same else p['blue']
        rounded(ax,x,y,w,h,p['quiet'] if same else p['tint'],p['grid'] if same else p['blue'],.095)
        label(ax,x+w/2,y+.60,f'{letter}  ·  {desc}',p['muted'],9,align='center')
        label(ax,x+w/2,y+.26,after,col,12.4,True,'center')
    label(ax,6.91,.86,'Still true via v',p['ochre'],9.5,align='center')
    ax.plot([6.91,6.91],[1.04,1.28],color=p['ochre'],lw=.8)
    return fig

if __name__ == '__main__':
    for name, draw in [('which-call', truth_tables), ('witness-memory', witness),
                       ('shared-errors', errors), ('revision', corrections)]:
        save(draw(LIGHT), name)
