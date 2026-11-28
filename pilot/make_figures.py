from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
base=Path(__file__).parent;r=base/'results';dest=base/'figures';dest.mkdir(exist_ok=True)
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none','figure.dpi':150})
def finish(fig,name):
 fig.tight_layout();fig.savefig(dest/f'{name}.svg',bbox_inches='tight');fig.savefig(dest/f'{name}.png',dpi=300,bbox_inches='tight');plt.close(fig)
a=pd.read_csv(r/'E1_summary.csv').query('scheme == "topic-LOGO"');order=['Majority','Context-only-TFIDF-LR','Question-TFIDF-LR','Category-only (privileged diagnostic)','Question-TFIDF-SVM','Question+context-TFIDF-LR'];a=a.set_index('method').loc[order];fig,ax=plt.subplots(figsize=(8.5,3.7));labels=['Majority','Context LR','Question LR','Category only*','Question SVM','Question + context LR'];ax.barh(labels,a.decision_accuracy*100);ax.set_xlim(0,109);ax.set_xlabel('Agreement with proposed decisions (%)');ax.set_title('Benchmark shortcut diagnosis — topic-LOGO (N = 150)',loc='left');
for i,(v,n) in enumerate(zip(a.decision_accuracy,a.correct)):ax.text(100*v+1,i,f'{n}/150',va='center',fontsize=9)
fig.text(.02,.01,'*Privileged category feature; proposed labels are not expert gold.',fontsize=8);fig.subplots_adjust(bottom=.2);finish(fig,'E1_shortcut')
b=pd.read_csv(r/'E1_paired_statistics.csv');fig,ax=plt.subplots(figsize=(7.8,3));v=b.delta*100;lo=b.cluster_bootstrap_low*100;hi=b.cluster_bootstrap_high*100;y=np.arange(len(b));ax.errorbar(v,y,xerr=[v-lo,hi-v],fmt='o',capsize=4);ax.axvline(0,ls='--',lw=1);ax.set_yticks(y,['Question SVM','Context LR','Question + context LR']);ax.set_xlabel('Paired difference vs question LR (percentage points)');ax.set_title('Exploratory 95% topic-cluster bootstrap intervals',loc='left');finish(fig,'E1_paired_CI')
d=pd.read_csv(r/'E2_retrieval_summary.csv');d=d[d.partition=='novice_variants'];fig,ax=plt.subplots(figsize=(6.5,3.3));methods=['BM25-char2','TFIDF-char2-4','RRF'];x=np.arange(3);width=.35;forbidden=False
for j,view in enumerate(['query','query+observable-context']):
 z=d[d.view==view].set_index('method').loc[methods];bars=ax.bar(x+(j-.5)*width,z.hits3,width,label='Query only' if j==0 else 'Query + context');ax.bar_label(bars,labels=[f'{int(k)}/5' for k in z.hits3],padding=2,fontsize=9)
ax.set_xticks(x,['BM25','TF-IDF','RRF']);ax.set_ylabel('Top-three hits (out of 5)');ax.set_ylim(0,5.8);ax.set_title('Novice retrieval smoke test (draft span targets)',loc='left');ax.legend(frameon=False);finish(fig,'E2_novice_retrieval')
g=pd.read_csv(r/'E3_gate_summary.csv');fig,ax=plt.subplots(figsize=(7.5,3.4));bars=ax.bar(g['mode'],g.release_on_blocked_fixture);ax.bar_label(bars,padding=3);ax.set_ylabel('Released blocked fixtures (count)');ax.set_title('Fault-injection gate comparison (156 structured fixtures)',loc='left');ax.set_ylim(0,145);finish(fig,'E3_blocked_releases')
fig,ax=plt.subplots(figsize=(7.5,3.4));bars=ax.bar(g['mode'],g.generation_invoked);ax.bar_label(bars,padding=3);ax.set_ylim(0,160);ax.set_ylabel('Simulated generation branches (count)');ax.set_title('Early rejection reduces generation-branch activations',loc='left');finish(fig,'E3_generation_branches')
