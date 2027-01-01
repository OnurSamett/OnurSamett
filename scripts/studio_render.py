"""Original GitHub profile gallery: animated room and tailored portfolio cards."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import math, argparse, random
from studio_data import live_data, preview_data

ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/"assets"/"studio"
MONO="/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
BOLD="/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
SANS="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANSB="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F={}
def font(n,b=False,sans=False):
    k=(n,b,sans)
    if k not in F: F[k]=ImageFont.truetype((SANSB if b else SANS) if sans else (BOLD if b else MONO),n)
    return F[k]
def text(d,x,y,s,n=16,c="#e0ecf6",b=False,sans=False,maxw=None):
    f=font(n,b,sans); s=str(s)
    if maxw and d.textlength(s,font=f)>maxw:
        while s and d.textlength(s+"…",font=f)>maxw: s=s[:-1]
        s+="…"
    d.text((x,y),s,font=f,fill=c,anchor="lt")
def box(d,xy,c,outline=None,w=1):
    d.rectangle(xy,fill=c,outline=outline,width=w)
def dot(d,x,y,r,c):
    d.ellipse((x-r,y-r,x+r,y+r),fill=c)
def rr(d,xy,r,c,outline=None,w=1):
    d.rounded_rectangle(xy,radius=r,fill=c,outline=outline,width=w)
def weather_name(code):
    if code==0:return "CLEAR"
    if code in (1,2):return "PARTLY CLOUDY"
    if code==3:return "OVERCAST"
    if code in (45,48):return "FOG"
    if 51<=code<=67 or 80<=code<=82:return "RAIN"
    if 71<=code<=86:return "SNOW"
    if code>=95:return "THUNDERSTORM"
    return "CURRENT WEATHER"
def fit_image(im,size):
    return im.resize(size,Image.Resampling.LANCZOS)
def gif(frames,path,duration=150):
    # Shared background-based palette. Difference frames avoid repeating the detailed room.
    allcolors=frames[0].convert("P",palette=Image.Palette.ADAPTIVE,colors=256)
    pf=[f.quantize(palette=allcolors,dither=Image.Dither.NONE) for f in frames]
    pf[0].save(path,save_all=True,append_images=pf[1:],duration=duration,loop=0,optimize=True,disposal=1)
def room_frame(bg,data,i):
    im=bg.copy();d=ImageDraw.Draw(im)
    # panel is physically embedded in the scene; coordinates match the original 1672x941 artwork.
    # Avoid overlapping robot in lower-right corner.
    x,y=520,235
    accent="#6ce6d0"; muted="#899cc3"; bright="#e1eaf8"; panel="#0b1831"
    text(d,x,y,"ONUR SAMET ÖZKAN",30,bright,True,maxw=760)
    text(d,x,y+39,"AI SYSTEMS  /  MODEL EFFICIENCY  /  ROBOTICS",15,accent,True,maxw=736)
    d.line((x,y+65,1270,y+65),fill="#31476a",width=2)
    text(d,x,y+76,"RECENT ACTIVITY",15,muted,True)
    weather=data.get("weather")
    if weather:
        temp=f"{weather['temp']}°C"
        weather_label=weather_name(weather["code"])
        code=weather["code"]
    else:
        temp="--°C";weather_label="DATA PENDING";code=-1
    sx=1030
    d.line((1009,315,1009,465),fill="#253754",width=2)
    text(d,sx,318,"ANKARA, TR",16,"#9aaccb",True,maxw=240)
    text(d,sx,341,temp,32,"#f8d3a2",True)
    text(d,sx,382,weather_label,13,muted,maxw=235)
    text(d,sx,405,"LANGUAGES",13,muted,True)
    langs=data.get("languages",[])
    palette=["#77d6c2","#c6a2ed","#e9bd7c","#8c9fea","#ed91a9","#d1da9e"]
    for j,lang in enumerate(langs[:4]):
        bx=sx+(j%2)*105; by=427+(j//2)*22
        dot(d,bx+4,by+6,4,palette[j]);text(d,bx+14,by,lang,12,"#c5cde0",maxw=85)
    if not langs:text(d,sx,428,"Pending",13,muted)
    entries=data.get("commits",[])
    if entries:
        start=((i//18)*2)%len(entries)
        for k in range(min(3,len(entries))):
            en=entries[(start+k)%len(entries)]
            yy=336+k*40
            text(d,x,yy,en["sha"],14,"#ddb97d",True)
            text(d,x+78,yy,en["repo"],14,"#b6a5f1",True,maxw=400)
            text(d,x+4,yy+19,en["message"],15,"#bac8dc",maxw=475)
    else:
        for k,name in enumerate(["Tokenwise","Tokenwise Studio","Yaren"]):
            yy=345+k*27
            text(d,x,yy,">",17,accent,True)
            text(d,x+24,yy,name,17,bright)
        text(d,x,431,"Public activity will load after setup.",13,muted,maxw=476)
    status=data.get("github_updated") or ("PREVIEW · not live" if data.get("preview") else "Activity pending")
    if i%10<7:box(d,(x,465,x+7,478),accent)
    text(d,x+20,466,status,12,muted,maxw=470)
    # Animated rainfall or snowfall confined to window panes. Base is artistic midnight.
    if code in range(51,68) or code in range(71,87) or code>=95:
        rng=random.Random(43)
        for p in range(52):
            fx=rng.randint(38,452);fy=rng.randint(66,458)
            px=38+(fx-38+(i*(1 if code>=71 else 3)))%415
            py=66+(fy-66+i*(5 if code>=71 else 17))%392
            if 249<px<269 or 196<py<216:continue
            if 71<=code<=86:box(d,(px,py,px+2,py+2),"#c1c7dd")
            else:d.line((px,py,px-4,min(py+12,457)),fill="#667dba",width=2)
    else:
        # soft stars that twinkle, not big artificial shapes.
        for j,(px,py) in enumerate([(304,109),(350,83),(421,151),(221,88),(81,144)]):
            if (i//5+j)%5 in [0,1]:
                d.line((px-3,py,px+3,py),fill="#c4daf5",width=1)
                d.line((px,py-3,px,py+3),fill="#c4daf5",width=1)
    # Robot blink: small dark eyelids occupy only original eye pixels.
    if i%42 in (36,37):
        rr(d,(1257,502,1272,509),3,"#071b39")
        rr(d,(1284,502,1299,509),3,"#071b39")
    # Vinyl reflection circles about the spindle to suggest steady rotation.
    th=i*2*math.pi/48
    for j in range(3):
        a=th+j*2*math.pi/3
        x1=1444+int(45*math.cos(a));y1=540+int(8*math.sin(a))
        x2=1444+int(50*math.cos(a));y2=540+int(9*math.sin(a))
        d.line((x1,y1,x2,y2),fill="#8cd9ff",width=2)
    return fit_image(im,(1200,675))
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--preview",action="store_true");args=ap.parse_args()
    data=preview_data() if args.preview else live_data()
    bg=Image.open(ASSETS/"room.webp").convert("RGB")
    assert bg.size==(1672,941)
    frames=[room_frame(bg,data,i) for i in range(72)]
    gif(frames,ASSETS/"studio.gif",140)
    print("Animated room rendered.")
if __name__=="__main__":main()
