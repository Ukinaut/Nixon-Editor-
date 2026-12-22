from motor import *
from PIL import ImageDraw, ImageFont, ImageColor
import numpy as np
W,H=1080,1920
def font(n,bold=True):
    path=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'
    for f in (['OpenSans-Bold.ttf','arialbd.ttf'] if bold else ['OpenSans-Regular.ttf','arial.ttf']):
        if (path/f).exists():return ImageFont.truetype(str(path/f),n)
    return ImageFont.truetype('DejaVuSans.ttf',n)
def fit(text,n,width):
    while font(n).getlength(text)>width and n>22:n-=2
    return font(n)
def timecode(t):
    m,s=divmod(round(t*1000),60000)
    return f'00:{m:02}:{s//1000:02},{s%1000:03}'
def overlays(folder,cfg,variant,base,output):
    navy=cfg['fondo'];aqua=cfg['acento']
    icon=Image.open(folder/'logo.png').convert('RGBA')
    mask=icon.crop((0,0,780,icon.height)).getchannel('A');mask=mask.crop(mask.getbbox());mask.thumbnail((84,68))
    total=sum(x[2] for x in cfg['planos'])
    cues=[[0,2,1360,cfg['variantes'][variant]],*cfg['titulos'],[total-5,total,0,'¿Encaja en tu vehículo?']]
    events=[];srt=[];cursor=0
    def canvas():return Image.new('RGBA',(W,H))
    def shade(im,y0,y1,reverse=False):
        layer=Image.new('RGBA',(W,y1-y0),navy)
        x=np.linspace(0,1,y1-y0)
        if reverse:x=x[::-1]
        layer.putalpha(Image.fromarray((235*np.minimum(1,x*1.65)**1.25).astype('uint8')[:,None]).resize(layer.size))
        im.alpha_composite(layer,(0,y0))
    def label(im,x,y):
        im.paste('white',(x,y,x+mask.width,y+mask.height),mask)
        ImageDraw.Draw(im).text((x+mask.width+14,y+mask.height//2),cfg['marca'],font=font(46),anchor='lm')
    def send(im,t):
        if t<=0:return
        dest=base/f'card{len(events)}.png'
        im.save(dest,compress_level=2)
        events.append(f"file '{dest.name}'\noption framerate 30\nduration {t:.6f}\n")
    for i,(start,end,y,txt) in enumerate(cues):
        if start<cursor-.001 or end<=start:raise ValueError(txt)
        send(canvas(),start-cursor)
        im=canvas();draw=ImageDraw.Draw(im)
        if i==0:
            shade(im,1010,1480);draw.rectangle((0,1480,1080,1920),fill=navy+'EB')
            draw.text((98,1250),cfg['marca']+'   /   '+cfg['producto'],font=font(37),fill=aqua)
            for j,line in enumerate(txt.splitlines()):
                draw.text((90,1365+106*j),line,font=fit(line,102,850),anchor='lm',fill='white' if not j else aqua)
        elif i==len(cues)-1:
            shade(im,0,1250,True)
            label(im,90,207)
            draw.text((92,338),cfg['producto'],fill=aqua,font=font(39),anchor='lm')
            draw.text((85,445),txt,font=fit(txt,79,892),anchor='lm')
            draw.text((92,541),'Escribinos la marca y el modelo.',font=font(49,False),anchor='lm')
            phone='WhatsApp   '+cfg['telefono']
            draw.rounded_rectangle((90,619,905,729),radius=55,fill=aqua)
            draw.text((497,670),phone,fill=navy,font=fit(phone,48,760),anchor='mm')
            draw.text((93,795),cfg['web'],font=font(43),anchor='lm')
            draw.rounded_rectangle((81,1080,873,1212),23,fill=navy+'ED')
            draw.multiline_text((110,1090),cfg['aviso'],font=font(37),spacing=5)
        else:
            lines=txt.splitlines()
            ft=fit(max(lines,key=lambda l:font(60).getlength(l)),63,805)
            w=max(ft.getlength(l) for l in lines)
            mid=514
            draw.rounded_rectangle((mid-w/2-34,y-56,mid+w/2+34,y+57+76*(len(lines)-1)),24,fill=navy+'F2')
            for j,l in enumerate(lines):
                draw.text((mid,y-4+76*j),l,font=ft,anchor='mm',fill=aqua if j or i in [4,7,10] else 'white')
            if start==5.6:label(im,389,240)
        send(im,end-start)
        cursor=end
        if i==len(cues)-1:txt+='\nWhatsApp '+cfg['telefono']
        srt.append(f'{i+1}\n{timecode(start)} --> {timecode(end)}\n{txt}\n')
    output.write_text('\n'.join(srt),encoding='utf-8')
    path=base/'cards.ffconcat'
    path.write_text(''.join(events)+events[-1],encoding='utf8')
    starts='+'.join(f'if(between(t,{s},{s+.14}),24*(1-(t-{s})/0.14)^2,0)' for s,*_ in cues)
    return path,starts


