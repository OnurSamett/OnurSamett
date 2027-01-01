"""Onur's original pixel studio. Public GitHub + city-level weather only."""
import argparse, math, os, random, json, urllib.request, urllib.parse
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
USERNAME = "OnurSamett"
W, H, SCALE = 640, 360, 2
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
CACHE = ROOT / "assets" / "studio" / "studio-data.json"
FONTS = {}
def font(n, b=False):
    key=(n,b)
    if key not in FONTS:
        FONTS[key] = ImageFont.truetype(BOLD if b else MONO,n)
    return FONTS[key]
def fetch(url, github=False):
    headers={"User-Agent":"Onur-Pixel-Studio/1.0","Accept":"application/json"}
    # No token is sent. Only public resources are read.
    if github: headers.update({"Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28"})
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=12) as r:
        return json.load(r)
def safe(s,n=90):
    return " ".join(str(s).split())[:n]
def live_data():
    data={"weather":None,"commits":[],"languages":[],"repo_count":None,"updated":None}
    try:
        old=json.loads(CACHE.read_text())
        if not old.get("preview"): data.update(old)
    except (OSError,ValueError): pass
    data["preview"]=False
    updated=False
    base="https://api.github.com"
    try:
        repos=fetch(f"{base}/users/{USERNAME}/repos?per_page=100&type=owner",True)
        if isinstance(repos,list):
            own=[r for r in repos if not r.get("private") and r.get("name","").lower()!=USERNAME.lower()]
            data["repo_count"]=len(own)
            data["repos"]={r["name"]: {"description":safe(r.get("description") or "",150),"language":r.get("language"),"stars":r.get("stargazers_count"),"forks":r.get("forks_count")} for r in own}
            data["languages"]=[name for name,_ in Counter(r.get("language") for r in own if r.get("language")).most_common(6)]
            updated=True
    except Exception as e: print("Public repo data unavailable:",type(e).__name__)
    try:
        events=fetch(f"{base}/users/{USERNAME}/events/public?per_page=100", True)
        commits=[]; seen=set()
        for event in events:
            if event.get("type")!="PushEvent": continue
            repo=event.get("repo",{}).get("name","")
            payload=event.get("payload",{})
            if not repo or repo.split("/")[-1].lower()==USERNAME.lower(): continue
            sha=payload.get("head")
            if not sha or (repo,sha) in seen: continue
            seen.add((repo,sha))
            try:
                path="/".join(urllib.parse.quote(i,safe="") for i in repo.split("/"))
                commit=fetch(f"{base}/repos/{path}/commits/{urllib.parse.quote(sha,safe='')}",True)
                message=commit.get("commit",{}).get("message","").splitlines()[0]
            except Exception: message="Push to "+safe(payload.get("ref","").removeprefix("refs/heads/"),24)
            commits.append({"repo":safe(repo.split("/")[-1],32),"message":safe(message,80),"sha":safe(sha,7)})
            if len(commits)>=8: break
        data["commits"]=commits
        data["github_updated"]=datetime.now(timezone.utc).strftime("%d %b %H:%M UTC")
        updated=True
    except Exception as e: print("Public activity unavailable:",type(e).__name__)
    try:
        url="https://api.open-meteo.com/v1/forecast?latitude=39.9334&longitude=32.8597&current=temperature_2m,weather_code,is_day&timezone=Europe%2FIstanbul"
        current=fetch(url)["current"]
        data["weather"]={"temp":round(current["temperature_2m"]),"code":int(current["weather_code"]),"day":bool(current["is_day"]),"time":current["time"]}
        updated=True
    except Exception as e: print("Weather unavailable:",type(e).__name__)
    if updated: data["updated"]=datetime.now(timezone.utc).strftime("%d %b %H:%M UTC")
    CACHE.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n")
    return data
def preview_data():
    return {"preview":True,"weather":None,"languages":["JavaScript","Python","Kotlin","HTML"],"commits":[],"repo_count":None,"updated":None}
