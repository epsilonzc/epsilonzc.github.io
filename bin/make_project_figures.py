"""Generate conceptual project figures: python3 bin/make_project_figures.py.

Requires matplotlib and numpy. Outputs SVG for the site and PDF/PNG for reuse.
The bridge samples are simulated; no panel reports experimental results.
"""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle, FancyBboxPatch, Circle, Polygon
import numpy as np

OUT = Path(__file__).resolve().parents[1] / 'assets/img/research'
OUT.mkdir(parents=True, exist_ok=True)
INK, GRAY, BLUE, ORANGE = '#202830', '#63717d', '#28658a', '#b66a34'
plt.rcParams.update({'font.family': ['Arial', 'Helvetica'], 'font.size': 10,
                     'mathtext.fontset': 'custom', 'mathtext.rm': 'Arial',
                     'mathtext.it': 'Arial:italic', 'mathtext.bf': 'Arial:bold',
                     'text.color': INK, 'axes.labelcolor': INK,
                     'svg.fonttype': 'path', 'pdf.fonttype': 42,
                     'savefig.facecolor': 'white'})

def canvas():
    fig = plt.figure(figsize=(10, 3.35))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set(xlim=(0, 10), ylim=(0, 3.35))
    ax.axis('off')
    return fig, ax

def text(ax, x, y, label, size=10, color=INK, **kw):
    # At a 720px page width, 14–16pt labels render at about 14–16px.
    size = max(14, size + 4) if size <= 12 else size
    return ax.text(x, y, label, fontsize=size, color=color, va='center', **kw)

def box(ax, x, y, w, h, label, color=BLUE, size=10):
    ax.add_patch(Rectangle((x, y), w, h, facecolor='white', edgecolor=color, lw=1))
    text(ax, x+w/2, y+h/2, label, size, color, ha='center', linespacing=1.5)

def arrow(ax, a, b, color=GRAY, dashed=False):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle='-|>', mutation_scale=10,
                                lw=1, color=color, linestyle='--' if dashed else '-'))

def heading(ax, x, label):
    text(ax, x, 3.02, label, 11, fontweight='bold')

def save(fig, name):
    for ext in ('svg', 'pdf', 'png'):
        fig.savefig(OUT / f'{name}.{ext}', dpi=200)
    plt.close(fig)

def stochastic():
    fig, ax = canvas()
    heading(ax, .25, '(a) Encode a document')
    heading(ax, 3.45, '(b) Model latent dynamics')
    heading(ax, 7.35, '(c) Evaluate sequences')
    for i, label in enumerate([r'$s_1$', r'$s_2$', r'$\cdots$', r'$s_T$']):
        box(ax, .3 + i*.65, 2.12, .5, .42, label, GRAY, 11)
    arrow(ax, (1.5, 2.02), (1.5, 1.76))
    box(ax, .45, 1.13, 2.15, .58, 'Language model encoder')
    text(ax, 1.52, .77, r'$z_1,\ z_2,\ \ldots,\ z_T$', 12, ha='center')
    arrow(ax, (2.75, 1.43), (3.18, 1.43))
    plot = fig.add_axes([.365, .28, .285, .46])
    t = np.linspace(0, 1, 160)
    rng = np.random.default_rng(17)
    for alpha in (.38, .6, .95):
        w = np.r_[0, np.cumsum(rng.normal(size=159))] / np.sqrt(159)
        bridge = .65*t + .45*(w-t*w[-1])
        plot.plot(t, bridge, color=BLUE, lw=1, alpha=alpha)
    plot.plot(t, .65*t, '--', color=GRAY, lw=1)
    plot.scatter([0, 1], [0, .65], s=22, color=INK, zorder=5)
    plot.set(xlim=(-.03, 1.03), ylim=(-.65, 1), xticks=[0, 1], yticks=[], xlabel='Sequence position')
    plot.set_xticklabels(['Start', 'End'], fontsize=9)
    plot.spines[['top', 'right', 'left']].set_visible(False)
    plot.spines['bottom'].set_color('#bac1c7')
    plot.tick_params(length=0)
    text(ax, 5.05, .33, 'Illustrative Brownian bridge samples', 8, GRAY, ha='center')
    arrow(ax, (6.65, 1.43), (7.1, 1.43))
    box(ax, 7.35, 1.85, 2.35, .57, 'Coherence scoring')
    box(ax, 7.35, .98, 2.35, .57, 'Temporal consistency')
    text(ax, 8.52, .55, 'BBScore / BBScoreV2', 9, GRAY, ha='center')
    save(fig, 'stochastic-latent')

def deconfounding():
    fig, ax = canvas()
    heading(ax, .25, '(a) Provenance shift')
    heading(ax, 3.55, '(b) Adjust the model')
    heading(ax, 7.15, '(c) Evaluate robustness')
    text(ax, .35, 2.55, 'Source–label association changes', 9, GRAY)
    for j, (label, vals) in enumerate([('Training', [.85, .2]), ('Deployment', [.25, .8])]):
        x = .4 + j*1.5
        text(ax, x+.48, 2.14, label, 9, ha='center')
        for k, v in enumerate(vals):
            y = 1.61-k*.48
            ax.add_patch(Rectangle((x, y), .92, .2, fc='#e8edf0', ec='none'))
            ax.add_patch(Rectangle((x, y), .92*v, .2, fc=BLUE, ec='none'))
            text(ax, x+.46, y-.13, 'Site A' if k == 0 else 'Site B', 8, GRAY, ha='center')
    text(ax, 1.52, .54, r'$P_{\mathrm{train}}(Y\mid C)\ne P_{\mathrm{test}}(Y\mid C)$', 11, ha='center')
    text(ax, 1.52, .23, 'Schematic class proportions; C denotes source', 8, GRAY, ha='center')
    arrow(ax, (3.04, 1.5), (3.4, 1.5))
    for y, label in [(2.12, 'Statistical adjustment'), (1.35, 'Weight masking / task arithmetic'), (.58, 'Soft-prompt composition')]:
        box(ax, 3.55, y, 3.05, .52, label, size=9)
    arrow(ax, (6.72, 1.5), (7.03, 1.5))
    box(ax, 7.15, 1.25, 2.6, 1.15, 'Controlled source shifts\n\nTask performance × robustness', size=9)
    text(ax, 8.45, .82, 'DeconDTN evaluation framework', 9, GRAY, ha='center')
    text(ax, 8.45, .47, 'Compare across shift severity', 9, GRAY, ha='center')
    save(fig, 'deconfounding')

def clinical():
    fig, ax = canvas()
    heading(ax, .25, '(a) Probe language-model behavior')
    heading(ax, 5.35, '(b) Ground assessment dialogue')
    ax.plot([5, 5], [.48, 2.72], color='#d5dbe0', lw=.8)
    box(ax, .3, 1.65, 1.35, .7, 'Patient\ntranscripts', GRAY)
    arrow(ax, (1.7, 2), (1.99, 2))
    box(ax, 2.02, 1.65, 2.45, .7, 'Attention-head ablation')
    arrow(ax, (3.24, 1.59), (3.24, 1.18))
    text(ax, 2.42, .89, 'Perplexity · linguistic anomalies', 10, ha='center')
    text(ax, 2.42, .46, 'Compare model sizes and elicitation conditions', 8.5, GRAY, ha='center')
    box(ax, 5.38, 1.65, 1.28, .7, 'Assessor\nquery', GRAY)
    arrow(ax, (6.69, 2), (7.02, 2))
    box(ax, 7.05, 1.65, 2.55, .7, 'Query understanding\n+ response generation')
    box(ax, 7.05, .55, 2.55, .58, 'Biographical knowledge base', GRAY, 9)
    arrow(ax, (8.33, 1.18), (8.33, 1.6))
    text(ax, 5.39, .9, 'Simulated', 9, GRAY)
    text(ax, 5.39, .6, 'participant', 9, GRAY)
    arrow(ax, (7, 1.78), (6.38, 1.12))
    save(fig, 'clinical-applications')

PALE_BLUE, PALE_TEAL, PALE_AMBER = '#eaf1fc', '#e7f4ef', '#fff2df'
TEAL, AMBER = '#247b66', '#ad6d20'

def panel(ax, x, width, label, fill, color):
    ax.add_patch(FancyBboxPatch((x, .35), width, 2.65,
                 boxstyle='round,pad=0.02,rounding_size=0.14',
                 fc=fill, ec='none'))
    text(ax, x+width/2, .7, label, 13, color, ha='center', fontweight='bold')

def document(ax, x, y, color):
    ax.add_patch(FancyBboxPatch((x-.25, y-.36), .5, .72,
                 boxstyle='round,pad=0.02,rounding_size=0.035', fc='white', ec=color, lw=1.5))
    for dy in [-.16, 0, .16]:
        ax.plot([x-.14, x+.14], [y+dy, y+dy], color=color, lw=1.5)

def chip(ax, x, y, color, masked=False):
    ax.add_patch(FancyBboxPatch((x-.43, y-.43), .86, .86,
                 boxstyle='round,pad=0.015,rounding_size=0.08', fc='white', ec=color, lw=1.7))
    for d in [-.24, 0, .24]:
        for side in [-1, 1]:
            ax.plot([x+side*.45, x+side*.57], [y+d, y+d], color=color, lw=1.5)
            ax.plot([x+d, x+d], [y+side*.45, y+side*.57], color=color, lw=1.5)
    for i in range(3):
        for j in range(3):
            ax.add_patch(Rectangle((x-.27+i*.2, y-.27+j*.2), .14, .14,
                         fc='#cbd3d9' if masked and i==1 else color, ec='none'))

def hospital(ax, x, y, color):
    ax.add_patch(Rectangle((x-.35,y-.4), .7,.8, fc='white',ec=color,lw=1.5))
    ax.plot([x-.12,x+.12],[y+.15,y+.15],color=color,lw=3)
    ax.plot([x,x],[y+.03,y+.27],color=color,lw=3)
    for dx in [-.2,.12]:
        ax.add_patch(Rectangle((x+dx,y-.25),.1,.13,fc=color,ec='none'))

def chat(ax, x, y, color, fill='white'):
    ax.add_patch(FancyBboxPatch((x-.43,y-.24),.86,.48,
                 boxstyle='round,pad=0.03,rounding_size=0.09',fc=fill,ec=color,lw=1.5))
    ax.add_patch(Polygon([(x-.25,y-.23),(x-.25,y-.4),(x-.05,y-.23)],fc=fill,ec=color,lw=1.3))
    for dx in [-.2,0,.2]:
        ax.add_patch(Circle((x+dx,y),.035,fc=color))

def shield(ax,x,y,color):
    ax.add_patch(Polygon([(x-.44,y+.4),(x+.44,y+.4),(x+.37,y-.15),
                         (x,y-.48),(x-.37,y-.15)],fc='white',ec=color,lw=1.8))
    ax.plot([x-.22,x-.05,x+.24],[y,y-.17,y+.18],color=color,lw=2.4)

def slide_stochastic():
    fig,ax=canvas()
    panel(ax,.15,2.55,'Text → embeddings',PALE_BLUE,BLUE)
    panel(ax,3.2,3.6,'Latent bridge',PALE_TEAL,TEAL)
    panel(ax,7.3,2.55,'Coherence',PALE_AMBER,AMBER)
    document(ax,.75,1.95,BLUE)
    arrow(ax,(1.12,1.95),(1.53,1.95),BLUE)
    chip(ax,2.02,1.95,BLUE)
    arrow(ax,(2.79,1.7),(3.1,1.7))
    t=np.linspace(0,1,110)
    rng=np.random.default_rng(17)
    for alpha in [.4,.7,1]:
        w=np.r_[0,np.cumsum(rng.normal(size=109))]/np.sqrt(109)
        ax.plot(3.55+2.9*t,1.8+.45*t+.42*(w-t*w[-1]),color=TEAL,lw=1.5,alpha=alpha)
    ax.scatter([3.55,6.45],[1.8,2.25],s=35,color=TEAL,zorder=4)
    text(ax,5,1.2,'Simulated paths',8,GRAY,ha='center')
    arrow(ax,(6.89,1.7),(7.2,1.7))
    document(ax,8.25,2,AMBER)
    ax.plot([8.65,8.82,9.13],[1.99,1.82,2.2],color=AMBER,lw=3)
    text(ax,8.58,1.2,'BBScore · BBScoreV2',10,AMBER,ha='center')
    save(fig,'stochastic-latent')

def slide_deconfounding():
    fig,ax=canvas()
    panel(ax,.15,2.8,'Provenance shift',PALE_AMBER,AMBER)
    panel(ax,3.45,3.1,'Deconfound',PALE_BLUE,BLUE)
    panel(ax,7.05,2.8,'Robustness',PALE_TEAL,TEAL)
    hospital(ax,.9,2.08,AMBER)
    hospital(ax,2.18,2.08,AMBER)
    text(ax,1.54,2.08,r'$\ne$',24,AMBER,ha='center')
    text(ax,1.54,1.28,'Source ↔ label',11,AMBER,ha='center')
    arrow(ax,(3.04,1.72),(3.35,1.72))
    chip(ax,5,2.08,BLUE,masked=True)
    text(ax,5,1.23,'Weights / prompts',11,BLUE,ha='center')
    arrow(ax,(6.64,1.72),(6.95,1.72))
    shield(ax,8.45,2.08,TEAL)
    text(ax,8.45,1.23,'Across sources',11,TEAL,ha='center')
    save(fig,'deconfounding')

def slide_clinical():
    fig,ax=canvas()
    panel(ax,.15,4.6,'Model probing',PALE_BLUE,BLUE)
    panel(ax,5.25,4.6,'Grounded dialogue',PALE_TEAL,TEAL)
    document(ax,.86,2.1,BLUE)
    arrow(ax,(1.24,2.1),(1.69,2.1),BLUE)
    chip(ax,2.38,2.1,BLUE,masked=True)
    arrow(ax,(3,2.1),(3.45,2.1),BLUE)
    text(ax,3.98,2.1,r'$\Delta\mathrm{PPL}$',16,BLUE,ha='center')
    text(ax,2.45,1.15,'Transcripts · head ablation',11,BLUE,ha='center')
    chat(ax,6.1,2.24,TEAL)
    arrow(ax,(6.65,2.24),(7.19,2.24),TEAL)
    chip(ax,7.83,2.24,TEAL)
    chat(ax,9.06,2.24,TEAL)
    arrow(ax,(8.45,2.24),(8.56,2.24),TEAL)
    text(ax,7.28,1.22,'Knowledge',10,TEAL,ha='center')
    arrow(ax,(7.87,1.24),(7.87,1.6),TEAL)
    save(fig,'clinical-applications')

def distinct_stochastic():
    fig, ax = canvas()
    purple, indigo = '#8055b4', '#414c98'
    ax.add_patch(FancyBboxPatch((.2,.3),9.6,2.75,boxstyle='round,pad=0,rounding_size=.12',fc='#f2eff9',ec='none'))
    text(ax,.5,2.73,'Language as a trajectory',12,indigo,fontweight='bold')
    for i in range(4):
        box(ax,.5+i*.62,1.6,.48,.45,rf'$s_{i+1}$',indigo,12)
    text(ax,1.65,1.15,'Sentence sequence',10,indigo,ha='center')
    arrow(ax,(3.05,1.83),(3.6,1.83),indigo)
    t=np.linspace(0,1,150)
    rng=np.random.default_rng(17)
    for alpha in [.25,.5,.9]:
        w=np.r_[0,np.cumsum(rng.normal(size=149))]/np.sqrt(149)
        ax.plot(3.85+5.3*t,1.3+.8*t+.55*(w-t*w[-1]),color=purple,lw=1.6,alpha=alpha)
    for x,y,label in [(3.85,1.3,r'$z_1$'),(9.15,2.1,r'$z_T$')]:
        ax.scatter([x],[y],s=65,color=indigo,zorder=5)
        text(ax,x,y-.3,label,12,indigo,ha='center')
    text(ax,6.6,.65,'Latent bridge · coherence',12,indigo,ha='center')
    text(ax,9.35,2.73,'Simulated paths',8,GRAY,ha='right')
    save(fig,'stochastic-latent')

def distinct_deconfounding():
    fig,ax=canvas()
    coral,slate='#bd5b4c','#455566'
    ax.add_patch(Rectangle((.25,.35),5.25,2.65,fc='#fcf0ed',ec='none'))
    text(ax,.5,2.75,'Identify the shortcut',12,coral,fontweight='bold')
    for x,y,label in [(2.85,2.13,'Source'),(1.25,.95,'Text'),(4.35,.95,'Label')]:
        ax.add_patch(FancyBboxPatch((x-.6,y-.25),1.2,.5,boxstyle='round,pad=.03,rounding_size=.08',fc='white',ec=coral,lw=1.3))
        text(ax,x,y,label,12,slate,ha='center')
    arrow(ax,(2.3,1.9),(1.45,1.26),coral,True)
    arrow(ax,(3.4,1.9),(4.15,1.26),coral,True)
    arrow(ax,(1.9,.95),(3.7,.95),slate)
    arrow(ax,(5.65,1.65),(6.2,1.65),slate)
    text(ax,8,2.72,'Adjust the model',12,slate,ha='center',fontweight='bold')
    for x,label,fill in [(6.4,'Task','#e7edf2'),(8.45,'Source','#f8dfd9')]:
        ax.add_patch(Rectangle((x,1.25),1.2,.9,fc=fill,ec='none'))
        for i in range(3):
            for j in range(2):
                ax.add_patch(Rectangle((x+.18+i*.3,1.43+j*.3),.19,.19,fc=slate if label=='Task' else coral,ec='none'))
        text(ax,x+.6,.96,label,11,slate,ha='center')
    text(ax,8.02,1.7,r'$\setminus$',25,coral,ha='center')
    # Equal branches present alternatives rather than a sequence of steps.
    ax.add_patch(FancyBboxPatch((6.12,.08),3.72,.73,
                 boxstyle='round,pad=0.02,rounding_size=.07',
                 fc='#f5f7f9',ec='#aab6c0',lw=1))
    text(ax,7.98,.66,'Adjustment options',9,slate,ha='center')
    ax.plot([6.75,9.2],[.49,.49],color='#aab6c0',lw=.9)
    ax.plot([7.98,7.98],[.53,.49],color='#aab6c0',lw=.9)
    for x,label in [(6.75,'Weights'),(7.98,'Prompts'),(9.2,'Backdoor')]:
        ax.plot([x,x],[.49,.4],color='#aab6c0',lw=.9)
        ax.add_patch(FancyBboxPatch((x-.53,.14),1.06,.26,
                     boxstyle='round,pad=0.02,rounding_size=.04',
                     fc='white',ec='#aab6c0',lw=.8))
        text(ax,x,.27,label,9,slate,ha='center')
    save(fig,'deconfounding')

def distinct_clinical():
    fig,ax=canvas()
    teal,navy='#277d79','#344f62'
    text(ax,.4,2.8,'Probe',12,navy,fontweight='bold')
    # Schematic counts illustrate the qualitative finding, not measured ratios.
    for x,cols,rows,removed,label in [(.55,3,2,{(1,0)},'Smaller LM'),
                                     (2.65,5,3,{(0,0),(1,0),(2,1),(3,1),(4,2),(1,2)},'Larger LM')]:
        text(ax,x+cols*.27/2,2.4,label,10,navy,ha='center')
        for i in range(cols):
            for j in range(rows):
                xx,yy=x+i*.27,1.38+j*.27
                masked=(i,j) in removed
                ax.add_patch(Rectangle((xx,yy),.22,.22,fc='#e7ecee' if masked else '#7faaa7',ec='none'))
                if masked:
                    ax.plot([xx+.03,xx+.19],[yy+.03,yy+.19],color=navy,lw=1.2)
                    ax.plot([xx+.03,xx+.19],[yy+.19,yy+.03],color=navy,lw=1.2)
    text(ax,2.05,1.75,'→',18,navy,ha='center')
    text(ax,2.35,1.08,r'Equal $\Delta\mathrm{PPL}$',10,navy,ha='center')
    # Small two-hemisphere brain silhouette with cortical folds.
    from matplotlib.path import Path as MplPath
    from matplotlib.patches import PathPatch
    vertices=[(.88,.26),(.65,.2),(.51,.35),(.58,.48),(.43,.63),(.64,.83),(.79,.76),
              (.87,.91),(1.05,.86),(1.09,.74),(1.29,.82),(1.43,.64),(1.34,.5),
              (1.48,.31),(1.23,.19),(1.1,.27),(1.02,.2),(.94,.2),(.88,.26)]
    codes=[MplPath.MOVETO]+[MplPath.CURVE3]*18
    ax.add_patch(PathPatch(MplPath(vertices,codes),fc='#eaf5f2',ec=teal,lw=1.4))
    ax.plot([.98,.96,.99],[.76,.52,.3],color=teal,lw=1)
    ax.plot([.66,.8,.75],[.6,.57,.4],color=teal,lw=1)
    ax.plot([1.25,1.12,1.2],[.62,.51,.37],color=teal,lw=1)
    text(ax,2.95,.55,'Reserve analogy',10,navy,ha='center')
    text(ax,4.35,2.83,'Schematic',8,GRAY,ha='right')
    ax.plot([4.65,4.65],[.45,2.85],color='#d6e3e2',lw=1)
    text(ax,5.1,2.8,'Agent',12,teal,fontweight='bold')
    text(ax,9.65,2.8,'Assess daily living quality',10,teal,ha='right')
    ax.add_patch(FancyBboxPatch((5.1,.42),4.55,2.05,boxstyle='round,pad=0,rounding_size=.15',fc='#eaf5f2',ec='none'))
    ax.add_patch(Circle((5.85,1.83),.2,fc=teal))
    ax.add_patch(FancyBboxPatch((5.49,1.06),.72,.48,boxstyle='round,pad=0,rounding_size=.18',fc=teal,ec='none'))
    chat(ax,6.95,1.92,teal)
    chat(ax,8.45,1.92,navy)
    arrow(ax,(7.5,1.92),(7.91,1.92),teal)
    text(ax,7.5,.75,'Biographical knowledge',10,teal,ha='center')
    arrow(ax,(8.45,1.02),(8.45,1.4),teal)
    save(fig,'clinical-applications')

if __name__ == '__main__':
    distinct_stochastic()
    distinct_deconfounding()
    distinct_clinical()
