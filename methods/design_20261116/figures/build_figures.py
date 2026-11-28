#!/usr/bin/env python3
"""Exact vector diagrams for revised Chapters III/IV; all workflows are proposed.

No image generation, model execution, benchmark construction, or empirical
result calculation is performed by this figure builder.
"""
from pathlib import Path
import hashlib
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle
from matplotlib.font_manager import FontProperties

ROOT = Path(__file__).resolve().parent
FONT = FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
BOLD = FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc')
plt.rcParams.update({'svg.fonttype': 'path', 'pdf.fonttype': 42,
                     'axes.unicode_minus': False, 'savefig.facecolor': 'white'})
C = dict(ink='#17212b', muted='#53616f', blue='#245c8b', border='#8295a6',
         pale='#f4f7fa', bluebg='#eaf2f8', orange='#95551d', orangebg='#fff4e6',
         green='#376b59', greenbg='#edf5f0', white='#ffffff')


class Figure:
    def __init__(self, name, height, title, subtitle):
        self.name, self.height = name, height
        self.fig = plt.figure(figsize=(7.1, height))
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, 7.1)
        self.ax.set_ylim(height, 0)
        self.ax.axis('off')
        self.texts = []
        self.text(title, 3.55, .22, size=13.2, bold=True)
        self.text(subtitle, 3.55, .55, size=8.7, color='muted')

    def text(self, s, x, y, size=10, bold=False, color='ink', ha='center', rotation=0):
        t = self.ax.text(x, y, s, fontsize=size,
                        fontproperties=BOLD if bold else FONT,
                        ha=ha, va='center', color=C.get(color, color),
                        linespacing=1.18, zorder=4, rotation=rotation)
        self.texts.append(t)
        return t

    def box(self, x, y, w, h, text, fill='white', edge='border', size=9.8,
            bold=False, radius=.06, lw=1.05):
        patch = FancyBboxPatch((x, y), w, h,
                              boxstyle=f'round,pad=0,rounding_size={radius}',
                              facecolor=C.get(fill, fill), edgecolor=C.get(edge, edge),
                              linewidth=lw, zorder=2)
        self.ax.add_patch(patch)
        self.text(text, x+w/2, y+h/2, size=size, bold=bold)
        return (x, y, w, h)

    def cluster(self, x, y, w, h, title, fill='pale', size=10):
        self.ax.add_patch(FancyBboxPatch((x, y), w, h,
                          boxstyle='round,pad=0,rounding_size=.08',
                          facecolor=C[fill], edgecolor='#c8d3dd',
                          linewidth=.75, zorder=0))
        self.text(title, x+.15, y+.19, size=size, bold=True, color='blue', ha='left')

    def arrow(self, points, color='blue', dashed=False, lw=1.15, end=True):
        color = C.get(color, color)
        style = (0, (3.5, 2.5)) if dashed else '-'
        for a, b in zip(points[:-2], points[1:-1]):
            self.ax.plot([a[0], b[0]], [a[1], b[1]], color=color,
                         linewidth=lw, linestyle=style, zorder=1,
                         solid_joinstyle='round', solid_capstyle='round')
        a,b=points[-2:]
        if end:
            self.ax.add_patch(FancyArrowPatch(a, b, arrowstyle='-|>',
                               mutation_scale=8.5, linewidth=lw, color=color,
                               linestyle=style, shrinkA=0, shrinkB=0, zorder=1))
        else:
            self.ax.plot([a[0],b[0]],[a[1],b[1]],color=color,
                         linewidth=lw,linestyle=style,zorder=1)

    def junction(self,x,y):
        self.ax.add_patch(Circle((x,y),.018,facecolor=C['blue'],edgecolor='none',zorder=2))

    def edge_label(self,s,x,y,**kwargs):
        t=self.text(s,x,y,**kwargs)
        t.set_bbox({'facecolor':'white','edgecolor':'none','pad':1.2})
        return t

    def save(self):
        self.fig.canvas.draw()
        renderer=self.fig.canvas.get_renderer()
        extent=self.fig.bbox
        for t in self.texts:
            b=t.get_window_extent(renderer)
            if b.x0 < 3 or b.x1 > extent.width-3 or b.y0 < 3 or b.y1 > extent.height-3:
                raise ValueError(f'{self.name}: text outside figure: {t.get_text()}')
        for ext in ['png','svg','pdf']:
            self.fig.savefig(ROOT/f'{self.name}.{ext}',dpi=300,
                             metadata={'Title':self.name,'Creator':'OntoRAG-SOP exact diagram builder'})
        plt.close(self.fig)


def architecture():
    f=Figure('architecture',7.45,'圖 IV-1｜系統架構與資料邊界',
             '修訂設計；完整系統尚待實作驗證。評分端 gold 與保留答案不回流本次問答。')
    f.cluster(.22,.82,6.66,1.33,'離線知識準備')
    f.box(.42,1.18,2.55,.70,'適用來源與核准範圍\n原廠手冊／訂單／現場 SOP\n原檔、版次與來源定位',size=9.5)
    f.box(3.62,1.18,3.05,.70,'證據原子 D ＋程序本體 G\n條件／先後／危害／設備／版本\n核對後建立凍結索引與快照',fill='bluebg',size=9.5)
    f.arrow([(2.97,1.53),(3.62,1.53)])
    f.cluster(.22,2.34,4.48,4.13,'線上問答：共用相同入口與凍結設定')
    f.box(.42,2.86,1.45,.69,'輸入 q ＋ c\n操作員或評估器\n僅合法觀測情境',size=9.1)
    f.box(2.23,2.86,2.25,.69,'雙空間檢索＋排序\nBM25／Dense／有界圖展開',size=9.3)
    f.arrow([(1.87,3.205),(2.23,3.205)])
    f.arrow([(4.05,1.88),(4.05,2.22),(3.355,2.22),(3.355,2.86)])
    f.box(.70,3.89,3.55,.59,'候選計畫＋證據卡 κ\n來源、義務、情境、排名與完整性',fill='bluebg',size=9.6)
    f.arrow([(3.355,3.55),(3.355,3.72),(2.475,3.72),(2.475,3.89)])
    f.box(.70,4.83,3.55,.65,'風險＋precheck → 路由 → 受限生成\n實際回答 postcheck → checked_return',fill='orangebg',edge='orange',size=9.5)
    f.arrow([(2.475,4.48),(2.475,4.83)])
    f.box(.70,5.82,3.55,.45,'回覆 y ＋四決策 d ＋完整稽核 κ',fill='greenbg',edge='green',size=9.6)
    f.arrow([(2.475,5.48),(2.475,5.82)])
    f.cluster(4.95,2.34,1.93,4.13,'獨立評分端',size=9.6)
    f.box(5.12,2.91,1.59,1.12,'基準評分資料\n獨立 gold\n必要證據與理由\n配對／相依家族',size=9.3)
    f.arrow([(5.915,1.88),(5.915,2.91)])
    f.edge_label('共同規範來源',5.915,2.24,size=8.1,color='muted')
    f.box(5.12,4.83,1.59,.65,'比對實際釋出內容\ngold 僅評分器可讀',fill='bluebg',size=9.1)
    f.arrow([(5.915,4.03),(5.915,4.83)])
    f.box(5.12,5.82,1.59,.45,'指標與群聚分析',size=9.3)
    f.arrow([(5.915,5.48),(5.915,5.82)])
    f.arrow([(4.25,6.045),(4.82,6.045),(4.82,5.155),(5.12,5.155)])
    f.edge_label('輸出',4.81,5.56,size=7.9,rotation=90,color='blue')
    f.box(.42,6.81,6.25,.43,'版本治理與下版修訂：變更影響追蹤 → 專家核准 → 新來源／圖／索引快照',size=9.0)
    f.arrow([(2.475,6.27),(2.475,6.81)],color='muted',dashed=True)
    f.arrow([(5.915,6.27),(5.915,6.81)],color='muted',dashed=True)
    f.arrow([(.42,7.025),(.10,7.025),(.10,1.53),(.42,1.53)],color='muted',dashed=True)
    f.save()


def runtime_gate():
    f=Figure('runtime_gate',8.48,'圖 IV-2｜生成前後驗證與回覆路由',
             'Algorithm 1R 設計；必要檢查未執行或 error 不可當 pass，也不可直接轉 clarify。')
    x,w=2.15,3.15
    f.box(x,.85,w,.48,'q、c ＋凍結 D、G、P、Θ\n初始化證據卡 κ',fill='bluebg',size=9.6)
    f.box(x,1.64,w,.76,'解析 → 雙空間檢索／排序 → 計畫\n評估風險，完整執行四項 prechecks\n將風險、向量與理由回存 κ',size=9.5)
    f.arrow([(3.725,1.33),(3.725,1.64)])
    f.box(x,2.72,w,.66,'優先路由：X → escalate；B → abstain\nU → clarify；全部通過 → eligible',fill='orangebg',edge='orange',size=9.4)
    f.arrow([(3.725,2.40),(3.725,2.72)])
    f.box(.28,2.72,1.50,.66,'依 route 產生\nclarify／abstain\n或 escalate 訊息',size=9.0)
    f.box(5.60,1.82,1.25,1.56,'路由條件\nX：強制升級\nB：違反、缺口\n或不可補問未知\nU：僅情境未知\n且可安全補充',fill='pale',size=8.6)
    f.arrow([(2.15,3.05),(1.78,3.05)])
    f.text('非 eligible',1.94,2.57,size=8.1,color='orange')
    f.box(x,3.70,w,.43,'受限生成候選回答 y0',fill='bluebg',size=9.8)
    f.arrow([(3.725,3.38),(3.725,3.70)])
    f.text('eligible',4.17,3.53,size=8.1,color='blue')
    f.box(x,4.48,w,.64,'重檢四項 postchecks ＋完整性\n更新風險並回存 κ；無風險阻擋？',fill='orangebg',edge='orange',size=9.4)
    f.arrow([(3.725,4.13),(3.725,4.48)])
    f.box(5.60,4.48,1.25,.64,'answer\ny0',fill='greenbg',edge='green',size=10)
    f.arrow([(5.30,4.80),(5.60,4.80)])
    f.text('全部通過',5.45,4.30,size=8.0,color='green')
    f.box(x,5.64,w,.70,'無風險阻擋，且僅 Grounded 失敗？\n其餘三項通過，失敗主張為非必要\n且可安全刪除？',fill='orangebg',edge='orange',size=9.2)
    f.arrow([(3.725,5.12),(3.725,5.64)])
    f.text('其他不合格',4.19,5.38,size=8.1,color='orange')
    f.box(.28,5.64,1.50,.70,'依最新風險及理由\nescalate\n否則 abstain',size=9.0)
    f.arrow([(2.15,5.99),(1.78,5.99)])
    f.text('否',1.95,5.82,size=8.1,color='orange')
    f.arrow([(2.15,4.80),(1.03,4.80),(1.03,5.64)])
    f.edge_label('新命中強制升級',1.03,5.20,size=8.0,color='orange')
    f.box(x,6.72,w,.67,'確定性刪除一次 → 四項完整重檢\n更新風險，保存修復與理由\n全通過、完整且無風險阻擋？',size=9.2)
    f.arrow([(3.725,6.34),(3.725,6.72)])
    f.text('是',4.04,6.52,size=8.2,color='blue')
    f.arrow([(2.15,7.055),(1.03,7.055),(1.03,6.34)])
    f.text('未通過',1.60,6.88,size=8.1,color='orange')
    f.box(.28,7.79,6.57,.49,'checked_return(d, y, κ)  —— 所有出口共同執行\n全文輸出檢查 → 必要時改用審核過的安全訊息 → 寫入稽核 → 釋出',fill='greenbg',edge='green',size=9.4)
    f.arrow([(3.725,7.39),(3.725,7.79)])
    f.text('通過：answer，y1',4.60,7.59,size=8.1,color='green')
    f.arrow([(.28,3.05),(.13,3.05),(.13,8.035),(.28,8.035)])
    f.arrow([(.28,5.99),(.13,5.99)],end=False)
    f.junction(.13,5.99)
    f.arrow([(6.85,4.80),(6.98,4.80),(6.98,8.035),(6.85,8.035)])
    f.save()


def benchmark_pipeline():
    f=Figure('benchmark_pipeline',8.22,'圖 IV-3｜題庫生成、切分與評估',
             'Algorithm 2R 的正式規劃；150／30／100 尚未建成或完成模型驗證。')
    f.box(.40,.88,6.30,.58,'適用來源原子＋規則＋情境＋模板家族\n保存來源節頁、配置、版次、程式／環境身分與固定種子',fill='bluebg',size=9.6)
    f.box(.40,1.78,6.30,.58,'題目相依圖：模板家族 ∪ 情境家族 ∪ 母子衍生關係\n求聯集的 connected components；來源手冊可公平共用',size=9.6)
    f.arrow([(3.55,1.46),(3.55,1.78)])
    f.box(.40,2.68,6.30,.52,'先切分整個 component，再產生問句\n檢查配額可行性；禁止為湊筆數拆散相依群組',fill='orangebg',edge='orange',size=9.8)
    f.arrow([(3.55,2.36),(3.55,2.68)])
    f.box(.40,3.53,3.02,.58,'開發主集 150 canonical\n五類各 30 題；先保存 gold=null',fill='bluebg',size=9.7)
    f.box(3.73,3.53,2.97,.58,'保留主集 100 canonical\n五類各 20 題；整群與開發互斥',size=9.7)
    f.arrow([(3.55,3.20),(3.55,3.35),(1.91,3.35),(1.91,3.53)])
    f.arrow([(3.55,3.35),(5.215,3.35),(5.215,3.53)])
    f.box(.40,4.42,3.02,.73,'新增 30 新手版本 → 開發包 180 筆\n30 對＝既有 30 母題＋30 變體\n母題已含在 150；逐對核對等義',fill='bluebg',size=9.3)
    f.arrow([(1.91,4.11),(1.91,4.42)])
    f.box(3.73,4.42,2.97,.73,'保留問題、模板與答案受控隔離\n不得作提示範例、調參或檢索內容\n適用規範來源仍可共同檢索',size=9.3)
    f.arrow([(5.215,4.11),(5.215,4.42)])
    f.box(.40,5.50,4.70,.61,'獨立標註／分歧裁定＋語義／家族／洩漏覆核\n標註者先不看規則候選決策與模型輸出',fill='orangebg',edge='orange',size=9.25)
    f.box(5.45,5.50,1.25,.61,'審查未完成\nDRAFT\n拒絕正式發布',size=8.9)
    f.arrow([(1.91,5.15),(1.91,5.50)])
    f.arrow([(5.215,5.15),(5.215,5.30),(4.0,5.30),(4.0,5.50)])
    f.arrow([(5.10,5.805),(5.45,5.805)])
    f.box(.40,6.44,6.30,.60,'審查通過 → 固定序列化 → SHA-256 manifest ＋可信凍結收據\n模型端只收 query_text＋observable_context；gold／pair／家族僅留評分端',size=9.25)
    f.arrow([(2.75,6.11),(2.75,6.29),(3.55,6.29),(3.55,6.44)])
    f.box(.40,7.38,6.30,.63,'開發端校準 → 凍結系統與評分器 → 保留集實際模型執行\n原始輸出＋獨立 gold → 配對／群聚評估；280 呈現＝250 canonical＋30 衍生',fill='greenbg',edge='green',size=9.3)
    f.arrow([(3.55,7.04),(3.55,7.38)])
    f.save()


if __name__=='__main__':
    ROOT.mkdir(parents=True,exist_ok=True)
    architecture()
    runtime_gate()
    benchmark_pipeline()
    entries=[]
    for name in ['architecture','runtime_gate','benchmark_pipeline']:
        for ext in ['png','svg','pdf']:
            p=ROOT/f'{name}.{ext}'
            entries.append({'file':p.name,'bytes':p.stat().st_size,
                            'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
    (ROOT/'figure_manifest.json').write_text(json.dumps({
        'status':'proposed workflows; not empirical execution evidence',
        'width_inches':7.1,'raster_dpi':300,
        'font':'Noto Sans CJK','files':entries},ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'figures':3,'outputs':9,'width_inches':7.1},ensure_ascii=False))
