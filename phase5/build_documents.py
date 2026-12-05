"""Render the English response-letter Markdown as a reviewable PDF (requires reportlab)."""
from pathlib import Path
import argparse,html,re,textwrap
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Preformatted,PageBreak
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
ROOT=Path(__file__).resolve().parents[1]
def clean(s):
 for old,new in {'→':'->','×':'x','≥':'>=','≤':'<=','−':'-','–':'-','—':' - ','‑':'-','\u00a0':' '}.items():s=s.replace(old,new)
 return s
def inline(s):
 s=html.escape(clean(s))
 def link(m):
  label,url=m.group(1),m.group(2)
  return '<link href="'+url+'" color="#12645d">'+label+'</link>' if url.startswith(('https://','http://')) else label+' ('+url+')'
 s=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',link,s)
 s=re.sub(r'\*\*([^*]+)\*\*',r'<b>\1</b>',s)
 s=re.sub(r'`([^`]+)`',r'<font name="Courier" size="8.5">\1</font>',s)
 return s
def build(source,destination):
 styles=getSampleStyleSheet()
 styles.add(ParagraphStyle(name='Text',fontName='Helvetica',fontSize=9.6,leading=13.2,spaceAfter=6,textColor=colors.HexColor('#29473e'),splitLongWords=True))
 styles.add(ParagraphStyle(name='SmallCell',parent=styles['Text'],fontSize=8.2,leading=11,spaceAfter=0))
 styles.add(ParagraphStyle(name='CodeSmall',fontName='Courier',fontSize=7.5,leading=10,spaceAfter=10,backColor=colors.HexColor('#f0f5f2'),borderPadding=8))
 for name,size in [('Title',21),('Heading1',16),('Heading2',12.5),('Heading3',11)]:
  styles[name].fontName='Helvetica-Bold';styles[name].fontSize=size;styles[name].leading=size*1.2;styles[name].textColor=colors.HexColor('#174c45');styles[name].spaceBefore=10;styles[name].spaceAfter=7;styles[name].keepWithNext=True
 lines=source.read_text(encoding='utf-8').splitlines();story=[];i=0
 while i<len(lines):
  line=lines[i].strip()
  if not line:i+=1;continue
  if line=='<!-- PAGEBREAK -->':story.append(PageBreak());i+=1;continue
  if line.startswith('```'):
   block=[];i+=1
   while i<len(lines) and not lines[i].strip().startswith('```'):block.extend(textwrap.wrap(clean(lines[i]),94,replace_whitespace=False,drop_whitespace=False) or ['']);i+=1
   story.append(Preformatted('\n'.join(block),styles['CodeSmall']));i+=1;continue
  if line.startswith('|'):
   rows=[]
   while i<len(lines) and lines[i].strip().startswith('|'):
    cells=[c.strip() for c in lines[i].strip().strip('|').split('|')]
    if not all(re.fullmatch(r':?-+:?',c.replace(' ','')) for c in cells):rows.append(cells)
    i+=1
   n=max(map(len,rows));rows=[r+['']*(n-len(r)) for r in rows]
   data=[[Paragraph(inline(c),styles['SmallCell']) for c in row] for row in rows]
   widths={2:[125,367],3:[105,193.5,193.5],4:[80,145,140,127],5:[65,65,140,80,142]}.get(n,[492/n]*n)
   table=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
   table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e4efea')),('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,0),.7,colors.HexColor('#9ebdb0')),('LINEBELOW',(0,1),(-1,-1),.3,colors.HexColor('#dbe5df')),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7)]))
   story.extend([table,Spacer(1,10)]);continue
  h=re.match(r'^(#{1,4})\s+(.+)',line)
  if h:
   level=len(h[1]);story.append(Paragraph(inline(h[2]),styles['Title' if level==1 else 'Heading'+str(min(level-1,3))]));i+=1;continue
  if re.fullmatch(r'[-*_]{3,}',line):i+=1;continue
  bullet=re.match(r'^([-*]|\d+\.)\s+(.+)',line)
  if bullet:story.append(Paragraph(inline(bullet[2]),styles['Text'],bulletText='-' if bullet[1] in '-*' else bullet[1]));i+=1;continue
  para=[line];i+=1
  while i<len(lines) and lines[i].strip() and not re.match(r'^(#|[-*]\s|\d+\.\s|\||```)',lines[i].strip()):para.append(lines[i].strip());i+=1
  story.append(Paragraph(inline(' '.join(para)),styles['Text']))
 def footer(canvas,doc):
  canvas.saveState();canvas.setStrokeColor(colors.HexColor('#c8dbd1'));canvas.line(60,42,552,42)
  canvas.setFont('Helvetica',7.6);canvas.setFillColor(colors.HexColor('#5b7568'));canvas.drawString(60,29,'DSO 576 | Review draft - new demo video link pending')
  canvas.drawRightString(552,29,str(doc.page));canvas.restoreState()
 doc=SimpleDocTemplate(str(destination),pagesize=letter,rightMargin=60,leftMargin=60,topMargin=42,bottomMargin=56,title='DSO 576 Phase 5 Response Letter - REVIEW DRAFT',author='DSO 576 project team')
 doc.build(story,onFirstPage=footer,onLaterPages=footer)
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--output-dir',type=Path,default=ROOT/'phase5/drafts');args=parser.parse_args();args.output_dir.mkdir(parents=True,exist_ok=True)
 target=args.output_dir/'response-letter-DRAFT.pdf';build(ROOT/'phase5/response-letter.md',target);print(target)
