from pathlib import Path
from html import escape
import cairosvg
P=Path(__file__).parent
INK='#203347'; BLUE='#416985'; BLUE_BG='#E8F1F8'; PURP='#7A679D'; PURP_BG='#F0ECF7'; AMBER='#A77529'; AMBER_BG='#FFF3DF'; GREEN='#4F846D'; GREEN_BG='#E9F3EE'; RED='#A85852'; RED_BG='#F9E9E6'; LINE='#7C8A99'; GRAY='#536675'
class Fig:
 def __init__(self,w,h):
  self.w=w; self.h=h; self.s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">', '<rect width="100%" height="100%" fill="white"/>','<defs>']
  for key,col in [('gray',LINE),('blue',BLUE),('red',RED),('green',GREEN),('purple',PURP)]: self.s.append(f'<marker id="{key}" markerWidth="7" markerHeight="7" refX="6.4" refY="3.5" orient="auto"><path d="M0,0 L7,3.5 L0,7 z" fill="{col}"/></marker>')
  self.s.append('</defs>')
 def rect(self,x,y,w,h,fill='white',stroke=LINE,rx=9,sw=1.5): self.s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
 def text(self,x,y,t,size=18,weight='normal',color=INK,anchor='middle'):
  self.s.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans, sans-serif" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{color}">{escape(t)}</text>')
 def box(self,x,y,w,h,title,sub=(),fill=BLUE_BG,stroke=BLUE):
  self.rect(x,y,w,h,fill,stroke,9,1.6)
  all_lines=[title]+list(sub); gap=21; yy=y+h/2-(len(all_lines)-1)*gap/2+6
  for i,t in enumerate(all_lines): self.text(x+w/2,yy+i*gap,t,18 if i==0 else 15,'bold' if i==0 else 'normal')
 def arrow(self,pts,key='gray',dash=False):
  col={'gray':LINE,'blue':BLUE,'red':RED,'green':GREEN,'purple':PURP}[key]; d='M'+' L'.join(f'{x},{y}' for x,y in pts)
  self.s.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="2" stroke-linejoin="round" {"stroke-dasharray=\"7 5\"" if dash else ""} marker-end="url(#{key})"/>')
 def line(self,pts,col=LINE,dash=False):
  d='M'+' L'.join(f'{x},{y}' for x,y in pts); self.s.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="2" {"stroke-dasharray=\"7 5\"" if dash else ""}/>')
 def save(self,name):
  path=P/(name+'.svg'); path.write_text('\n'.join(self.s+['</svg>']),encoding='utf-8'); cairosvg.svg2pdf(url=str(path),write_to=str(P/(name+'.pdf'))); cairosvg.svg2png(url=str(path),write_to=str(P/(name+'.png')),scale=1.5)

# Fig 1: grouped, compact architecture with shared versioned-artifact connection.
f=Fig(1240,770)
f.rect(20,18,1200,184,'#F9FBFD','#A8BAC8',12); f.text(38,45,'A  |  Version-controlled knowledge preparation',19,'bold',BLUE,'start')
for x,w,title,sub in [(40,245,'Approved SOPs',('Source ID · edition · offsets',)),(320,260,'Document index',('Sparse and dense evidence',)),(615,270,'Procedural ontology',('Paths · guards · hazards',)),(920,280,'Authority registry',('Asset scope · current revision',))]: f.box(x,65,w,82,title,sub)
f.arrow([(285,106),(320,106)],'blue'); f.line([(162,147),(162,169),(1060,169)],BLUE); f.arrow([(750,169),(750,147)],'blue'); f.arrow([(1060,169),(1060,147)],'blue'); f.text(454,188,'Versioned artifacts and provenance links',14,'normal',BLUE)
f.rect(20,220,1200,422,'#FCFAFE','#B5A6CE',12); f.text(38,248,'B  |  Context-conditioned release pipeline (proposed)',19,'bold',PURP,'start')
f.box(40,270,220,98,'Query + context',('Intent · observations','Source · time · scope'),PURP_BG,PURP)
f.box(290,270,220,98,'Intent and risk',('Shared risk policy','Early escalation'),PURP_BG,PURP)
f.box(540,270,270,98,'Dual-space retrieval',('Hybrid rank +','scope/revision flags'),PURP_BG,PURP)
f.box(840,270,360,98,'Evidence card + candidate plan',('Spans · procedure · context','Risk · version · check trace'),PURP_BG,PURP)
for a,b in [(260,290),(510,540),(810,840)]: f.arrow([(a,319),(b,319)],'purple')
# Versioned knowledge from offline to retrieval and card using separate paths.
f.arrow([(680,202),(680,270)],'blue'); f.arrow([(1060,202),(1060,270)],'blue')
f.box(840,406,360,82,'Pre-generation validation',('Four predicates + execution state',),AMBER_BG,AMBER)
f.box(570,406,240,82,'Constrained generation',('Pre-checks pass',),GREEN_BG,GREEN)
f.box(280,406,260,82,'Post-generation check',('Actual claims · bounded repair',),AMBER_BG,AMBER)
f.arrow([(1020,368),(1020,406)],'purple'); f.arrow([(840,447),(810,447)],'green'); f.arrow([(570,447),(540,447)],'green')
f.box(40,536,360,82,'Release cited advisory answer',('Post-checks pass + current context',),GREEN_BG,GREEN)
f.box(780,536,420,82,'Clarify / abstain / escalate',('Non-actionable reason and citations',),RED_BG,RED)
f.arrow([(410,488),(410,513),(220,513),(220,536)],'green'); f.arrow([(1020,488),(1020,536)],'red'); f.arrow([(510,343),(525,343),(525,389),(1210,389),(1210,520),(1175,520),(1175,536)],'red'); f.arrow([(470,488),(470,520),(780,520),(780,577)],'red'); f.text(631,513,'blocked after generation',13,'normal',RED)
f.rect(20,658,1200,94,'#FAFCFB','#A3BCAF',12); f.text(38,683,'C  |  Audit and controlled revision governance',19,'bold',GREEN,'start'); f.box(340,692,410,48,'Decision trace',('Pre/post status · hashes · reason codes',),GREEN_BG,GREEN); f.box(790,692,410,48,'Expert review and revision approval',(),GREEN_BG,GREEN)
f.arrow([(220,618),(220,719),(340,719)],'green'); f.arrow([(990,618),(990,646),(545,646),(545,692)],'green'); f.arrow([(750,716),(790,716)],'green'); f.arrow([(1200,716),(1230,716),(1230,106),(1200,106)],'blue',True)
f.save('Figure1_architecture')

# Fig 2: explicit priority table and post-stage control in two panels.
f=Fig(1240,755)
f.rect(20,20,585,640,'#F9FBFD','#A8BAC8',12); f.rect(635,20,585,640,'#FCFAFE','#B5A6CE',12)
f.text(40,51,'A  |  Pre-generation decision priority',21,'bold',BLUE,'start'); f.text(655,51,'B  |  Post-generation validation',21,'bold',PURP,'start')
f.box(45,70,535,68,'Query, intent, risk and operational context',('Create audit card; initialize checks as not evaluated',),BLUE_BG,BLUE)
# ordered rows: priority; test; route; arrows down if no
rows=[('1','Mandatory escalation?','ESCALATE',RED_BG,RED),('2','Known blocker or source gap/conflict?','BLOCK',RED_BG,RED),('3','Internal error or required check not evaluated?','BLOCK',RED_BG,RED),('4','Any evaluated predicate unknown?','CLARIFY* / BLOCK',AMBER_BG,AMBER)]
f.arrow([(312,138),(312,158)],'gray'); f.text(312,179,'Evaluate the following rules in priority order',15,'bold',BLUE)
for i,(n,question,out,bg,col) in enumerate(rows):
 y=195+i*76
 f.rect(45,y,535,59,'white','#B0BDCA',7,1.3); f.rect(52,y+9,40,40,BLUE_BG,BLUE,6,1.3); f.text(72,y+35,n,18,'bold',BLUE)
 # wrap longer question
 words=question.split(); lines=[]; line=''
 for word in words:
  if len(line+' '+word)>35: lines.append(line); line=word
  else: line=(line+' '+word).strip()
 if line: lines.append(line)
 for j,l in enumerate(lines): f.text(104,y+29+(j-(len(lines)-1)/2)*18,l,15,'normal',INK,'start')
 f.rect(405,y+10,165,39,bg,col,6,1.2); f.text(487,y+35,out,14,'bold',col); f.text(395,y+16,'Yes',11,'normal',col,'end')
 if i<3: f.arrow([(312,y+59),(312,y+76)],'gray'); f.text(323,y+72,'No: retrieve and evaluate plan' if i==0 else 'No',11,'normal',GRAY,'start')
f.arrow([(312,482),(312,514)],'gray'); f.box(70,514,485,70,'All required checks pass',('Proceed to constrained generation',),GREEN_BG,GREEN)
f.text(45,610,'* Clarify only when every unknown is safely operator-resolvable.',13,'normal',GRAY,'start'); f.text(45,629,'BLOCK = abstain or escalate according to policy; never release.',13,'normal',GRAY,'start')
# Post flow.
f.box(660,70,535,68,'Constrained generation',('Bounded candidate plan and cited evidence',),GREEN_BG,GREEN)
f.arrow([(555,549),(620,549),(620,104),(660,104)],'green'); f.arrow([(927,138),(927,165)],'purple')
f.box(660,165,535,79,'Re-extract actual response claims',('Check all four predicates independently','Record semantic and execution status'),PURP_BG,PURP)
f.arrow([(927,244),(927,270)],'purple'); f.box(660,270,535,77,'All required post-checks pass?',('Recheck context and effective revision',),AMBER_BG,AMBER)
f.arrow([(810,347),(810,385)],'green'); f.text(822,371,'Yes',13,'normal',GREEN,'start'); f.box(660,385,255,74,'ANSWER',('Cited advisory response',),GREEN_BG,GREEN)
f.arrow([(1060,347),(1060,385)],'red'); f.text(1071,371,'No',13,'normal',RED,'start'); f.box(935,385,260,74,'Repairable?',('Current context; not yet used',),AMBER_BG,AMBER)
f.arrow([(1065,459),(1065,482)],'purple'); f.text(1076,477,'Yes',13,'normal',PURP,'start'); f.box(935,482,260,70,'One bounded repair',('Revalidate before release',),PURP_BG,PURP)
f.arrow([(1195,517),(1207,517),(1207,204),(1195,204)],'purple',True); f.text(1197,356,'',12)
f.arrow([(935,422),(924,422),(924,580),(935,580)],'red'); f.text(919,480,'No',12,'normal',RED,'end'); f.box(935,565,260,66,'BLOCK',('Safe reason + policy route',),RED_BG,RED)
f.text(660,500,'Pre-check results do not',14,'bold',PURP,'start'); f.text(660,519,'prove final text is valid.',14,'normal',GRAY,'start'); f.text(660,580,'No repair for stale context',13,'bold',RED,'start'); f.text(660,598,'or internal validator errors.',13,'normal',GRAY,'start')
f.rect(20,674,1200,62,GREEN_BG,GREEN,9,1.5); f.text(620,699,'Every route writes an audit trace',18,'bold',GREEN); f.text(620,722,'Evidence and context hashes · pre/post status · reason codes · final disposition · repair trace',15,'normal',INK)
f.save('Figure2_gate')
