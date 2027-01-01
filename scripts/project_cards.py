"""Render a small, linked project gallery from official repository artwork and public stats."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter, ImageChops
import json, math

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'assets/projects'; SRC=OUT/'source'
W,H,TOP=1040,360,304
DATA=json.loads((ROOT/'assets/studio/studio-data.json').read_text())
PALETTES={
    'tokenwise':('#0b1a1a','#113832','#a7f0d4'),
    'studio':('#101224','#29264f','#b6aafb'),
    'yaren':('#101b31','#163955','#80d9ff'),
}
def font(size,bold=False):
    linux=Path('/usr/share/fonts/truetype/dejavu')/('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf')
    mac=Path('/System/Library/Fonts/Supplemental')/('Arial Bold.ttf' if bold else 'Arial.ttf')
    return ImageFont.truetype(str(linux if linux.exists() else mac),size)
def rgb(h): return tuple(int(h[i:i+2],16) for i in (1,3,5))
def gradient(a,b):
    A,B=rgb(a),rgb(b); im=Image.new('RGB',(W,TOP))
    d=ImageDraw.Draw(im)
    for x in range(W):
        k=(x/(W-1))**1.2
        d.line((x,0,x,TOP),fill=tuple(round(c*(1-k)+e*k) for c,e in zip(A,B)))
    return im
def txt(d,xy,s,size,color='#f0f4fa',bold=False):
    d.text(xy,s,font=font(size,bold),fill=color,anchor='lt')
def artwork(f,size):
    im=Image.open(SRC/f).convert('RGBA')
    return ImageOps.contain(im,size,Image.Resampling.LANCZOS)
def footer(tile,key,repo,lang,role):
    im=Image.new('RGB',(W,H),'#101620'); im.paste(tile.convert('RGB'),(0,0))
    d=ImageDraw.Draw(im); accent=PALETTES[key][2]
    d.line((0,TOP,W,TOP),fill=accent,width=2)
    d.rounded_rectangle((25,TOP+17,37,TOP+29),radius=4,fill=accent)
    txt(d,(48,TOP+16),lang,19,'#e0e7ed',True)
    entry=DATA.get('repos',{}).get(repo,{})
    def v(field): return str(entry[field]) if entry.get(field) is not None else '—'
    cx,cy=W-298,TOP+26
    pts=[(cx+round((8 if i%2==0 else 3)*math.sin(i*math.pi/5)),cy-round((8 if i%2==0 else 3)*math.cos(i*math.pi/5))) for i in range(10)]
    d.polygon(pts,fill=accent)
    txt(d,(W-283,TOP+17),v('stars')+(' star' if v('stars')=='1' else ' stars'),18,'#d8e1ea')
    txt(d,(W-166,TOP+17),v('forks')+' forks',18,'#d8e1ea')
    txt(d,(250,TOP+17),role,17,'#92a0af')
    return im
def skill_tile(cover):
    # Preserve the exact official mint mascot silhouette; give it the same
    # tilted, dimensional app-icon treatment as the Studio brand artwork.
    raw=Image.open(SRC/'tokenwise-cover.webp').convert('RGB')
    sx,sy=raw.width/1620,raw.height/474
    crop=raw.crop((round(1188*sx),round(96*sy),round(1450*sx),round(380*sy)))
    alpha=Image.new('L',crop.size)
    alpha.putdata([max(0,min(255,round((g-110)*5))) if g>r+10 and g>b+4 else 0 for r,g,b in crop.getdata()])
    alpha=alpha.crop(alpha.getbbox()).resize((119,130),Image.Resampling.LANCZOS)
    S=226
    tile=Image.new('RGBA',(S,S)); mask=Image.new('L',(S,S))
    ImageDraw.Draw(mask).rounded_rectangle((2,2,S-3,S-3),radius=45,fill=255)
    surface=Image.new('RGB',(S,S)); sd=ImageDraw.Draw(surface)
    for y in range(S):
        t=y/(S-1); sd.line((0,y,S,y),fill=(round(29-15*t),round(48-20*t),round(48-19*t)))
    tile.paste(surface,(0,0),mask)
    d=ImageDraw.Draw(tile)
    d.rounded_rectangle((2,2,S-3,S-3),radius=45,outline='#355c56',width=1)
    d.arc((4,4,S-5,S-5),193,272,fill='#526c65',width=2)
    glow=Image.new('RGBA',(S,S)); glowmask=Image.new('L',(S,S));glowmask.paste(alpha,((S-119)//2,(S-130)//2+1))
    glow.paste((74,245,188,180),(0,0,S,S),glowmask.filter(ImageFilter.GaussianBlur(14)))
    tile=Image.alpha_composite(tile,glow)
    mark=Image.new('RGB',alpha.size); md=ImageDraw.Draw(mark)
    colors=[(181,249,217),(126,231,199),(49,201,179)]
    for y in range(mark.height):
        t=y/(mark.height-1); seg=min(1,int(t*2)); u=t*2-seg
        c=tuple(round(colors[seg][i]*(1-u)+colors[seg+1][i]*u) for i in range(3))
        md.line((0,y,mark.width,y),fill=c)
    tile.paste(mark,((S-119)//2,(S-130)//2),alpha)
    icon=tile.rotate(-9,resample=Image.Resampling.BICUBIC,expand=True)
    cx,cy=846,151; pos=(cx-icon.width//2,cy-icon.height//2)
    shadow=Image.new('RGBA',(W,TOP)); shadow.paste((0,8,9,205),(pos[0]+7,pos[1]+13,pos[0]+7+icon.width,pos[1]+13+icon.height),icon.getchannel('A'))
    result=Image.alpha_composite(cover.convert('RGBA'),shadow.filter(ImageFilter.GaussianBlur(11)))
    result.alpha_composite(icon,pos)
    return result.convert('RGB')
def base_cover(key):
    im=Image.open(SRC/(key+'-cover.webp')).convert('RGBA')
    base=gradient(*PALETTES[key][:2]); im=im.resize((W,TOP),Image.Resampling.LANCZOS)
    mask=Image.new('L',(W,TOP),0)
    ImageDraw.Draw(mask).rounded_rectangle((1,1,W-2,TOP-1),radius=27,fill=255)
    base.paste(im,(0,0),mask)
    return skill_tile(base) if key=='tokenwise' else base
def detail(key,eyebrow,title,lines,asset,label):
    a,b,accent=PALETTES[key]; im=gradient(a,b); d=ImageDraw.Draw(im)
    txt(d,(40,36),eyebrow,15,accent,True)
    txt(d,(40,84),title,40,'#f3f6fa',True)
    for i,line in enumerate(lines): txt(d,(42,150+i*29),line,22,'#cad4da')
    d.rounded_rectangle((40,248,250,281),radius=16,outline=accent,width=1)
    txt(d,(55,255),label,16,accent,True)
    d.rounded_rectangle((534,25,1006,279),radius=18,fill='#080f15',outline='#55707b',width=1)
    photo=artwork(asset,(446,228))
    im.paste(photo,(534+(472-photo.width)//2,25+(254-photo.height)//2),photo)
    return im
def yaren(i):
    a,b,accent=PALETTES['yaren']; im=gradient(a,b); d=ImageDraw.Draw(im)
    txt(d,(42,35),'META × YTÜ STARTUP HOUSE HACKATHON',15,accent,True)
    txt(d,(40,80),'Yaren',59,'#f3f6fa',True)
    txt(d,(43,158),'Turkish voice-first Android assistant',22,'#cbd7e7')
    txt(d,(43,190),'Voice interaction and on-device actions',21,'#a7b8ca')
    txt(d,(43,246),'CO-BUILT  /  ANDROID + FASTAPI',16,accent,True)
    cx,cy=790,151
    for j in range(3):
        r=75+32*j+(i%6)*2
        d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=('#2c5872','#244760','#1e3a52')[j],width=1)
    mascot=artwork('yaren.webp',(210,210)); dy=round(6*math.sin(i*math.pi/6))
    im.paste(mascot,(cx-mascot.width//2,cy-mascot.height//2+dy),mascot)
    return im
def save(frames,durations,name):
    pf=[im.quantize(colors=256,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE) for im in frames]
    pf[0].save(OUT/(name+'.gif'),save_all=True,append_images=pf[1:],duration=durations,loop=0,optimize=True,disposal=1)
def project(key,repo,lang,role,details):
    first=base_cover(key)
    slides=[first]+details
    frames=[]; times=[]
    for index,slide in enumerate(slides):
        frames.append(footer(slide,key,repo,lang,role)); times.append(2500 if index==0 else 2150)
        nxt=slides[(index+1)%len(slides)]
        for amount in (0.25,0.5,0.75):
            frames.append(footer(Image.blend(slide,nxt,amount),key,repo,lang,role));times.append(100)
    save(frames,times,key)
    return frames[0], frames[4]
def main():
    project('tokenwise','tokenwise','JavaScript','Open source · AI workflow skill',[
        detail('tokenwise','MODEL ROUTING / REASONING EFFORT','Tokenwise',['Route coding work to suitable','models and reasoning levels.'],'tokenwise-routing.webp','ROUTING EXAMPLE')])
    project('studio','tokenwise-studio','JavaScript','Open source · Desktop workspace',[
        detail('studio','DESKTOP / LOCAL WEB','Tokenwise Studio',['Coordinate agents in one place.','Review changes before merging.'],'studio-review-drawer.webp','REVIEW WORKSPACE'),
        detail('studio','STUDIO / AGENT ROLES','Tokenwise Studio',['Different workers for engineering,','research, review and quick tasks.'],'studio-team.webp','MEET THE TEAM')])
    frames=[footer(yaren(i),'yaren','Yaren','Kotlin / Python','Hackathon project · GitHub fork') for i in range(12)]
    save(frames,[160]*len(frames),'yaren')
    print('Project cards rendered.')
if __name__=='__main__': main()
