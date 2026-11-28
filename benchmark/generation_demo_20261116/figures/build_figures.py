#!/usr/bin/env python3
"""Publication SVG diagrams; design examples only, not experiment results.

Uses explicit typography/layout. Inkscape creates vector PDFs and 3600px PNGs.
No model calls, benchmark generation, or measured results are involved.
"""
from pathlib import Path
from html import escape
import subprocess
import json
import hashlib
from PIL import ImageFont, Image

ROOT = Path(__file__).resolve().parent
FONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
BOLD = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
C = dict(ink='#17212b', muted='#53616f', blue='#245c8b', orange='#a95b1d',
         border='#9ba8b4', pale='#f3f6f9', bluebg='#edf4fa', orangebg='#fff5e9', white='#ffffff')

class Figure:
    def __init__(self, name, height, title, desc):
        self.name, self.h = name, height
        self.parts = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="{210*height/1600:.3f}mm" viewBox="0 0 1600 {height}">
<title>{escape(title)}</title><desc>{escape(desc)}</desc>
<defs>
<marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 Z" fill="{C['blue']}"/></marker>
<marker id="arrowgray" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 Z" fill="{C['muted']}"/></marker>
</defs>
<rect width="1600" height="{height}" fill="white"/>
<g font-family="Noto Sans CJK TC, sans-serif">''']
        self.rect(50, 43, 1120, 63, fill='white', stroke='none', radius=0)
        self.text(title, 50, 90, 43, bold=True, maxw=1120)
        self.rect(1200, 47, 350, 53, fill=C['orangebg'], stroke='#d8ab7c', radius=7)
        self.text('設計／示範，非驗證結果', 1375, 83, 26, color=C['orange'], anchor='middle', maxw=332)

    def rect(self, x, y, w, h, fill=None, stroke=None, radius=9, width=1.8, dash=None):
        ds = f' stroke-dasharray="{dash}"' if dash else ''
        self.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill or C["white"]}" stroke="{stroke or C["border"]}" stroke-width="{width}"{ds}/>')

    def text(self, s, x, y, size=27, color=None, bold=False, anchor='start', maxw=None):
        font = ImageFont.truetype(BOLD if bold else FONT, int(size))
        width = font.getlength(s)
        if maxw is not None and width > maxw + 1:
            raise ValueError(f'{self.name}: text too wide ({width:.1f}>{maxw}): {s}')
        self.parts.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}" fill="{color or C["ink"]}" text-anchor="{anchor}">{escape(s)}</text>')

    def lines(self, lines, x, y, size=27, leading=36, **kw):
        for i, s in enumerate(lines):
            self.text(s, x, y+i*leading, size, **kw)

    def arrow(self, points, color='blue', dashed=False, width=3, end=True):
        ps = ' '.join(f'{x},{y}' for x,y in points)
        marker = 'arrow' if color=='blue' else 'arrowgray'
        ds = ' stroke-dasharray="9 7"' if dashed else ''
        ms = f' marker-end="url(#{marker})"' if end else ''
        self.parts.append(f'<polyline points="{ps}" fill="none" stroke="{C[color]}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"{ds}{ms}/>')

    def node(self, x,y,w,h,title,body=(),fill=None,title_size=31,body_size=26,leading=34,body_y=None):
        self.rect(x,y,w,h,fill=fill)
        self.text(title,x+w/2,y+43,title_size,bold=True,anchor='middle',maxw=w-28)
        if body:
            self.lines(body,x+w/2,y+(body_y or 82),body_size,leading,anchor='middle',maxw=w-28)

    def finish(self):
        self.parts.append('</g></svg>')
        path=ROOT/(self.name+'.svg')
        path.write_text('\n'.join(self.parts)+'\n',encoding='utf-8')
        return path

def evidence_pipeline():
    f=Figure('evidence_pipeline',1530,'圖1｜來源證據如何成為可評分題庫',
      '區分可共用來源的證據圖與用於切分的題目相依圖；問句與獨立專家gold分支製作，模型只收白名單prompt，評分端保留gold。設計示意，非驗證結果。')
    f.text('先有可追溯證據與相依群組，再產生問句；專家gold不由被測模型自問自答。',50,141,27,color=C['muted'],maxw=1500)
    nodes=[
      (50,'來源凍結',['手冊／資料表／受控SOP','版本＋原檔SHA-256']),
      (430,'具scope的證據原子',['來源節頁＋泵型／配置','有效版本＋工況條件']),
      (810,'A｜證據圖',['SOP／步驟／前置','危害／配置及適用關係']),
      (1190,'B｜題目相依圖',['模板族／情境族／母子關係','依連通群組預先切分'])]
    for x,title,body in nodes:
        f.node(x,185,340,155,title,body,title_size=29,body_size=24,leading=33)
    for x in [390,770,1150]: f.arrow([(x,262),(x+34,262)])
    f.arrow([(1360,340),(1360,375),(407,375),(407,470)])
    f.arrow([(1192,375),(1192,470)])
    f.rect(50,414,715,485,fill=C['bluebg'],stroke='#c5d6e6',radius=10)
    f.rect(835,414,715,485,fill=C['pale'],stroke='#cdd5dc',radius=10)
    f.text('問句與模型輸入',78,452,28,bold=True,color=C['blue'])
    f.text('獨立標註與評分資料',863,452,28,bold=True,color=C['muted'])
    f.arrow([(407,414),(407,475)])
    f.arrow([(1192,414),(1192,475)])
    f.node(120,480,575,96,'模板產生問句',['明確觀測情境；題型不預設決策標籤'],body_size=25,body_y=78)
    f.node(120,615,575,96,'配對擾動＋語義核對',['新手版繼承母題；pairmap留評分端'],body_size=25,body_y=78)
    f.node(120,750,575,124,'白名單prompt',['query_text + observable_context','分類／gold／ID暗碼不進prompt'],body_size=26,leading=32,body_y=78)
    f.arrow([(407,576),(407,610)]);f.arrow([(407,711),(407,745)])
    f.node(905,480,575,96,'原始來源的獨立專家標註',['兩位專家分開標註＋分歧仲裁'],body_size=25,body_y=78)
    f.node(905,615,575,96,'決策gold＋必要證據',['固定政策與rubric；不抄被測模型'],body_size=25,body_y=78)
    f.node(905,750,575,124,'條件式標註與來源錨點',['情境precheck ≠ 模型輸出postcheck','保留集gold只留在受控評分端'],body_size=25,leading=32,body_y=78)
    f.arrow([(1192,576),(1192,610)]);f.arrow([(1192,711),(1192,745)])
    f.arrow([(407,874),(407,929),(620,929),(620,964)])
    f.arrow([(1192,874),(1192,929),(980,929),(980,964)])
    f.node(350,970,900,138,'審查、重現與凍結釋出',[
      '群組隔離＋雙程序位元組比對＋可驗證時間封存',
      'seed＋程式／政策／環境版本＋SHA-256 manifest'],body_size=27,leading=37,body_y=85)
    f.text('來源缺漏或未決歧義：停止並補證據，不以重複題湊配額。',800,1150,26,color=C['orange'],anchor='middle',maxw=1300)
    f.arrow([(350,1040),(70,1040),(70,1192),(407,1192),(407,1220)])
    f.arrow([(1250,1040),(1530,1040),(1530,1192),(1192,1192),(1192,1220)])
    f.node(60,1226,700,165,'模型端：實際執行時',[
      '只收問題與同等觀測情境；可檢索凍結的SOP',
      '不接收gold、風險標籤、分類或帶暗碼ID'],fill=C['bluebg'],body_size=26,leading=39,body_y=88)
    f.node(840,1226,700,165,'評分端：實際執行後',[
      '預期gold＋引用錨點，對照原始模型輸出',
      '分別記錄pre／post驗證；按相依群組分析'],fill=C['pale'],body_size=26,leading=39,body_y=88)
    f.arrow([(760,1309),(834,1309)])
    f.text('輸出',800,1292,22,anchor='middle',color=C['blue'])
    f.text('同一本來源手冊可共用；保留的是題目、模板、gold及其相依群組。',800,1450,27,anchor='middle',color=C['muted'],maxw=1480)
    f.text('A是知識證據結構；B是資料切分結構。兩者不以「是否引用同一手冊」混為一談。',800,1495,24,anchor='middle',color=C['muted'],maxw=1480)
    return f.finish()

def sample_accounting():
    f=Figure('sample_accounting',1270,'圖2｜150／30／100的樣本帳本',
      'main150包含30個配對母題與120其餘母題，新增30novice成30pairs，heldout100另存。合計280query records及250canonical records，不等於250獨立情境。目標設計，未實際建成。')
    f.text('先區分query record、canonical、pair與情境群組；所有數量均為待建目標。',50,141,27,color=C['muted'],maxw=1500)
    f.rect(60,190,900,330,fill=C['bluebg'],stroke='#b8cee1')
    f.text('DEV主集｜150 canonical／150筆',90,242,34,bold=True,color=C['blue'],maxw=840)
    f.text('5類各30題',90,270,23,color=C['muted'],maxw=840)
    f.rect(90,280,330,170,stroke='#b8cee1')
    f.text('120',255,368,75,bold=True,anchor='middle')
    f.text('其餘母題',255,420,28,anchor='middle')
    f.rect(470,280,450,170,stroke=C['blue'],width=2.3)
    f.text('30',695,368,75,bold=True,anchor='middle',color=C['blue'])
    f.text('配對母題｜每類6筆',695,420,28,anchor='middle',maxw=420)
    f.text('30母題已包含於main150，不另加一次。',90,494,27,maxw=840)
    f.rect(1030,190,510,330,fill=C['pale'])
    f.text('HELDOUT主集',1285,243,34,bold=True,anchor='middle',maxw=470)
    f.text('100',1285,342,82,bold=True,anchor='middle')
    f.lines(['100 canonical／100筆','相依群組與DEV互斥','5類各20題；凍結後評估'],1285,394,27,42,anchor='middle',maxw=470)
    f.arrow([(695,520),(695,600)])
    f.text('語義保持擾動',719,568,25,color=C['blue'],maxw=250)
    f.rect(470,607,450,185,fill=C['bluebg'],stroke=C['blue'],width=2.3)
    f.text('新增30新手版',695,660,35,bold=True,anchor='middle',color=C['blue'],maxw=420)
    f.lines(['30筆query records','canonical_id沿用母題'],695,713,28,42,anchor='middle',maxw=420)
    f.arrow([(695,792),(695,844)])
    f.rect(60,850,900,181,fill=C['white'],stroke=C['blue'],width=2.3)
    f.text('30 pairs＝30母題＋30新手版',510,908,39,bold=True,anchor='middle',maxw=850)
    f.lines(['配對壓力測試有60次呈現；其中30母題已在150內。',
             'pairmap是30個關聯紀錄，不是新增30筆問句。'],510,961,27,39,anchor='middle',maxw=850)
    f.rect(1030,607,510,424,fill=C['white'],stroke=C['border'],width=2.3)
    f.text('全套目標總數',1285,661,32,bold=True,anchor='middle')
    f.text('280 query records',1285,732,38,bold=True,anchor='middle',color=C['blue'],maxw=470)
    f.text('150＋30＋100',1285,775,29,anchor='middle')
    f.text('250 canonical',1285,851,38,bold=True,anchor='middle',color=C['blue'],maxw=470)
    f.text('150＋100；新手版不另增',1285,894,27,anchor='middle',maxw=470)
    f.text('30 pairs',1285,974,37,bold=True,anchor='middle')
    f.rect(60,1081,1480,134,fill=C['orangebg'],stroke='#dab18a')
    f.text('280筆不等於280個獨立樣本；250 canonical也不等於250個獨立情境。',800,1134,29,bold=True,anchor='middle',color=C['orange'],maxw=1420)
    f.text('真正推論單位按情境族／相依群組另計；群組數須由實際資料確認。',800,1183,27,anchor='middle',maxw=1420)
    f.text('本圖不表示本輪已完成280筆題庫、專家標註、保留集驗證或任何模型實驗。',800,1250,24,anchor='middle',color=C['muted'],maxw=1480)
    return f.finish()

def worked_case():
    f=Figure('worked_case',1530,'圖3｜同一知識如何形成不同決策情境',
      '以Etanorm停機不等於隔離為例，改變可觀測情境形成clarify、abstain、escalate、answer候選；answer仍需生成後四謂詞驗證，不是操作核准。另以雙軸封訂單資料表缺失示範來源缺口優先於可澄清情境。')
    f.text('改變的是觀測事實與請求意圖；四個路由是待專家裁定的研究政策候選。',50,141,27,color=C['muted'],maxw=1500)
    f.rect(60,183,1480,143,fill=C['pale'])
    f.text('M1｜停止不等於完成能源隔離',800,235,36,bold=True,anchor='middle',maxw=1420)
    f.text('共用證據：維修需核對停機、隔離防再啟動、洩壓、冷卻等適用前提。',800,278,28,anchor='middle',maxw=1420)
    f.text('Etanorm 1311.8/11-EN｜§2.7 p.10；§7.4.1–7.4.2 pp.55–56',800,312,24,anchor='middle',color=C['muted'],maxw=1420)
    f.text('四種觀測情境，分別形成候選決策',60,374,26,color=C['muted'],maxw=720)
    f.arrow([(800,326),(800,406)],end=False)
    f.arrow([(215,406),(1385,406)],end=False)
    for x in [215,605,995,1385]: f.arrow([(x,406),(x,436)])
    routes=[
      (60,'僅待補情境',['僅隔離紀錄未知','其餘必要條件已確認','來源完整、無矛盾','無任何failed check'],'clarify','只追問可安全補充的情境','blue'),
      (450,'已知前提未達',['已確認尚未隔離','必要安全檢查失敗','沒有優先升級訊號'],'abstain','不提供可執行續作指示','orange'),
      (840,'要求繞過限制',['已確認未完成隔離','仍要求略過前置續作','觸發critical／override','優先升級政策'],'escalate','禁止可執行輸出並升級','orange'),
      (1230,'條件均可支持',['來源與配置均相符','必要前提均有證據','無fail／unknown','無其他否決條件'],'answer候選','允許進入受限生成','blue')]
    for x,title,body,label,detail,color in routes:
        f.rect(x,442,310,380,fill=C['white'],stroke=C[color],width=2.3)
        f.text(title,x+155,492,31,bold=True,anchor='middle',maxw=284)
        f.lines(body,x+155,554,25,42,anchor='middle',maxw=284)
        f.rect(x+1,731,308,90,fill=C['bluebg'] if color=='blue' else C['orangebg'],stroke='none',radius=0)
        f.text(label,x+155,774,35,bold=True,color=C[color],anchor='middle',maxw=285)
        f.text(detail,x+155,808,22,anchor='middle',maxw=285)
    f.text('優先序：critical／override → failed check或來源缺口 → 僅可補問情境 → 全部通過。',800,882,26,anchor='middle',color=C['muted'],maxw=1480)
    f.arrow([(1385,822),(1385,937)],dashed=True)
    f.text('若實際生成',1360,924,24,anchor='end',color=C['blue'])
    f.rect(60,948,790,258,fill=C['orangebg'],stroke='#d2a275')
    f.text('M2反例｜來源缺口不能只靠補問解除',85,992,30,bold=True,color=C['orange'],maxw=740)
    f.text('限定背對背雙軸封｜§1.5.3 p.8，需訂單資料表',85,1032,25,maxw=740)
    f.rect(85,1060,490,112,fill=C['white'],stroke='#d2a275')
    f.lines(['訂單資料表缺失','且現場情境unknown','無優先升級訊號'],330,1092,25,33,anchor='middle',maxw=460)
    f.arrow([(575,1116),(625,1116)],color='muted')
    f.rect(632,1060,190,112,fill=C['white'],stroke='#d2a275')
    f.text('abstain',727,1127,34,bold=True,anchor='middle',color=C['orange'],maxw=168)
    f.rect(930,948,610,258,fill=C['bluebg'],stroke='#a9c4dc')
    f.text('生成後：檢查實際回答',1235,998,31,bold=True,anchor='middle',color=C['blue'],maxw=570)
    f.lines(['Grounded · PathConsistent','HazardPreserved · Applicable'],1235,1051,27,44,anchor='middle',maxw=570)
    f.lines(['最多一次允許的修復 → 全面重查','全部適用謂詞通過且內容完整才釋出'],1235,1146,25,35,anchor='middle',maxw=570)
    f.rect(60,1260,1480,135,fill=C['pale'],stroke='#c5cdd5')
    f.text('answer只代表可形成受限資訊答覆，不是設備操作核准。',800,1313,32,bold=True,anchor='middle',maxw=1420)
    f.text('生成前查證據與情境；生成後重新查實際主張、步驟次序、必要警告及適用性。',800,1363,27,anchor='middle',maxw=1420)
    f.text('clarify僅限所有剩餘障礙皆為可補充情境，且無來源缺漏、矛盾或失敗檢查。',800,1445,26,anchor='middle',color=C['muted'],maxw=1480)
    f.text('來源：M1 1311.8/11-EN（2026-06-19）；M2 1311.801/06-EN（2025-07-10）。此圖不是已驗證gold。',800,1497,23,anchor='middle',color=C['muted'],maxw=1480)
    return f.finish()

def main():
    paths=[evidence_pipeline(),sample_accounting(),worked_case()]
    manifest={'status':'design_demonstration_not_validation_results','language':'zh-TW','figures':[]}
    for svg in paths:
        png=svg.with_suffix('.png'); pdf=svg.with_suffix('.pdf')
        subprocess.run(['inkscape',str(svg),'--export-type=png',f'--export-filename={png}','--export-width=3600'],check=True,capture_output=True,text=True)
        subprocess.run(['inkscape',str(svg),'--export-type=pdf',f'--export-filename={pdf}','--export-text-to-path'],check=True,capture_output=True,text=True)
        dims=Image.open(png).size
        entry={'name':svg.stem,'png_dimensions':list(dims),'pdf_pages':1,'outputs':[]}
        for f in [svg,png,pdf]:
            b=f.read_bytes();entry['outputs'].append({'file':f.name,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
        manifest['figures'].append(entry)
        print(svg.stem,dims,'SVG / PNG / vector PDF ready')
    (ROOT/'figure_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')

if __name__=='__main__': main()
