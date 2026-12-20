"""Generate a six-page synthetic benchmark; not production or training data."""
from pathlib import Path
from io import BytesIO
from PIL import Image,ImageDraw,ImageFont
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader

ROOT=Path(__file__).resolve().parent

def font(size):
    try: return ImageFont.truetype('DejaVuSans.ttf',size)
    except OSError: return ImageFont.load_default()

def create(path=ROOT/'benchmark.pdf'):
    c=canvas.Canvas(str(path),pagesize=A4); w,h=A4
    def title(t):
        c.setFillColorRGB(.08,.19,.29); c.setFont('Helvetica-Bold',18); c.drawString(48,h-50,t); c.setStrokeColorRGB(.12,.5,.55);c.line(48,h-62,w-48,h-62); c.setFillColorRGB(0,0,0)
    def lines(x,y,ls):
        c.setFont('Helvetica',12)
        for s in ls: c.drawString(x,y,s);y-=24
    def table(rows,x=48,y=700,widths=(140,140,140)):
        rh=38
        for i,row in enumerate(rows):
            xx=x
            for j,(v,ww) in enumerate(zip(row,widths)):
                c.setFillColorRGB(.88,.95,.95) if i==0 else c.setFillColorRGB(1,1,1)
                c.rect(xx,y-rh,ww,rh,fill=1,stroke=1);c.setFillColorRGB(0,0,0);c.setFont('Helvetica-Bold' if i==0 else 'Helvetica',12);c.drawString(xx+8,y-23,str(v));xx+=ww
            y-=rh
    def picture(im,x,y,ww,hh): c.drawImage(ImageReader(im),x,y,ww,hh)
    title('Northstar Operations | Annual brief')
    lines(48,745,['Reporting year: 2025','Headquarters: Pune','Project owner: Asha Mehta','Reporting currency: INR'])
    lines(315,745,['Audit status: Complete','Launch month: March','Support window: 24 hours','Target margin: 15%'])
    c.showPage()
    title('Quarterly performance | 1 of 2')
    lines(48,745,['Financial table (values in INR lakhs).'])
    table([['Quarter','Revenue','Expense'],['Q1','12','8'],['Q2','18','11']]);c.showPage()
    title('Quarterly performance | 2 of 2')
    table([['Quarter','Revenue','Expense'],['Q3','20','13'],['Q4','24','15']])
    # Two-tier table header with a genuinely merged group cell.
    c.setFont('Helvetica',12);c.drawString(48,530,'Production targets (units).')
    x,y,rh=48,510,38
    def cell(xx,yy,ww,hh,text,head=False):
        c.setFillColorRGB(.88,.95,.95) if head else c.setFillColorRGB(1,1,1)
        c.rect(xx,yy-hh,ww,hh,fill=1,stroke=1);c.setFillColorRGB(0,0,0);c.setFont('Helvetica-Bold' if head else 'Helvetica',12);c.drawString(xx+8,yy-23,text)
    cell(x,y,140,rh*2,'Line',True);cell(x+140,y,280,rh,'Output',True)
    cell(x+140,y-rh,140,rh,'Planned',True);cell(x+280,y-rh,140,rh,'Actual',True)
    for i,row in enumerate([['Line A','50','46'],['Line B','65','67']]):
        for j,v in enumerate(row):cell(x+140*j,y-2*rh-i*rh,140,rh,v)
    c.showPage()
    title('Regional shipments | raster chart')
    im=Image.new('RGB',(1100,650),'white');d=ImageDraw.Draw(im)
    d.text((45,20),'Regional shipments (units)',font=font(38),fill='black')
    for i,(name,num) in enumerate([('North',80),('South',120),('East',60),('West',100)]):
        yy=105+i*125;d.text((35,yy+12),name,font=font(38),fill='black');d.rectangle((240,yy,240+num*5,yy+65),fill='#287e8f');d.text((255+num*5,yy+12),str(num),font=font(38),fill='black')
    picture(im,38,390,520,307);c.showPage()
    title('System diagram | raster image')
    im=Image.new('RGB',(1120,380),'white');d=ImageDraw.Draw(im)
    for x,label in [(35,'Capture'),(430,'Validate'),(825,'Archive')]:
        d.rounded_rectangle((x,100,x+260,225),radius=18,outline='#1b4d65',width=5,fill='#e3f1f1');d.text((x+34,139),label,font=font(38),fill='black')
    for a,b in [(295,430),(690,825)]:
        d.line((a,162,b-15,162),fill='black',width=7);d.polygon([(b-10,162),(b-32,146),(b-32,178)],fill='black')
    picture(im,35,495,525,178);c.showPage()
    # Entire page raster: no extractable native text.
    im=Image.new('RGB',(1200,1697),'white');d=ImageDraw.Draw(im)
    d.text((100,110),'Maintenance register',font=font(55),fill='black')
    for i,s in enumerate(['Inspection date: 16 June 2025','Inspector: Ravi Shah','Backup capacity: 40','Primary capacity: 160','Equipment status: Operational']):
        d.text((100,260+i*110),s,font=font(43),fill='black')
    picture(im,0,0,w,h);c.showPage();c.save();return path
if __name__=='__main__':print(create())
