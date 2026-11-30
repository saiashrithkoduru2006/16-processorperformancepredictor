from pathlib import Path
import json
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Image,PageBreak,KeepTogether,Table,TableStyle
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER,TA_LEFT
from reportlab.lib.units import inch
from xml.sax.saxutils import escape
ROOT=Path(__file__).resolve().parents[2]
metrics=json.loads((ROOT/'results/26_Visual_Story_Metrics.json').read_text());figs=metrics['figures']
p=ROOT/'report/02_Visualization_Appendix.pdf'
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='H',parent=styles['Heading2'],fontName='Helvetica-Bold',textColor=colors.HexColor('#1f476b'),fontSize=14,spaceBefore=6,spaceAfter=6))
styles.add(ParagraphStyle(name='Question',parent=styles['Normal'],fontSize=9.5,leading=12,textColor=colors.HexColor('#233748'),spaceAfter=3))
styles.add(ParagraphStyle(name='Meaning',parent=styles['Normal'],fontSize=8.7,leading=11,textColor=colors.HexColor('#555f6d'),spaceAfter=4))
styles.add(ParagraphStyle(name='Intro',parent=styles['Normal'],fontSize=10,leading=15,spaceAfter=10))
story=[Spacer(1,.5*inch),Paragraph('CPU Performance Research — Visual Evidence Atlas',styles['Title']),Paragraph('24 charts • dataset description → models → outcomes → conditional futures',styles['Intro']),Spacer(1,.2*inch),Paragraph('Course: CS5113 Essentials of Data Science, Mahindra University',styles['Intro']),Paragraph('Team: SE24UMCS003 / SE24UMCS047 / SE24UMCS058 / SE24UMCS098',styles['Intro']),Paragraph('<b>How to read this appendix:</b> Each chart answers a specific research question. The next sentence states the cautious interpretation. This atlas is meant to accompany the paper and executed notebooks, not replace them.',styles['Intro']),Paragraph('<b>Source warning:</b> 1,340 CPU rows and 4,380 positive benchmark values appear in a compiled dataset. Most numeric scores have not been independently verified against CPU-specific public pages. Forecasts are scenario calculations, not claims about unreleased processors.',styles['Intro']),PageBreak()]
from PIL import Image as PILImage
for i,item in enumerate(figs):
 f=ROOT/'figures'/item['file']
 with PILImage.open(f) as im:w,h=im.size
 ww=7.0*inch;hh=ww*h/w
 if hh>3.25*inch:hh=3.25*inch;ww=hh*w/h
 q=Paragraph(f'<b>Figure {i+1:02d}.</b> {escape(item["question"])}',styles['Question'])
 img=Image(str(f),width=ww,height=hh)
 meaning=Paragraph(f'<b>Interpretation:</b> {escape(item["interpretation"])}',styles['Meaning'])
 story += [KeepTogether([q,img,Spacer(1,.04*inch),meaning]),Spacer(1,.15*inch)]
 if (i%2)==1 and i<len(figs)-1:story.append(PageBreak())
def decorate(can,doc):
 can.setFont('Helvetica',8);can.setFillColor(colors.HexColor('#6b737d'));can.drawRightString(doc.pagesize[0]-42,30,'CS5113 • Figure evidence • %s'%doc.page)
SimpleDocTemplate(str(p),pagesize=(595.27,841.89),leftMargin=45,rightMargin=45,topMargin=47,bottomMargin=50,title='CPU Visual Evidence Atlas').build(story,onFirstPage=decorate,onLaterPages=decorate)
print(p,p.stat().st_size)
