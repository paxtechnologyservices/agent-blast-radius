import json, os, subprocess
from PIL import Image, ImageDraw, ImageFont
R="results"
b=json.load(open(f"{R}/sentry-live-before.json"))[0]
a=json.load(open(f"{R}/sentry-live-after.json"))[0]
W,H=1000,600
BG=(13,17,23); BAR=(22,27,34); FG=(220,226,234); DIM=(130,140,155)
GREEN=(86,211,100); RED=(255,107,107); GOLD=(240,180,0); BLUE=(121,184,255); PROMPT=(86,211,100)
FP="/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
FB="/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
font=ImageFont.truetype(FP,17); bold=ImageFont.truetype(FB,17); small=ImageFont.truetype(FP,14)
LH=24; X0=26; Y0=56

def frame(lines, cursor=True):
    im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
    d.rectangle([0,0,W,38],fill=BAR)
    for i,c in enumerate([(255,95,86),(255,189,46),(39,201,63)]):
        d.ellipse([16+i*22,13,28+i*22,25],fill=c)
    t="PTS repo triage agent: before vs after, traced with Sentry"
    d.text((W/2,19),t,font=small,fill=DIM,anchor="mm")
    y=Y0
    for segs in lines:
        x=X0
        for text,color,isbold in segs:
            f=bold if isbold else font
            d.text((x,y),text,font=f,fill=color); x+=d.textlength(text,font=f)
        y+=LH
    if cursor and lines:
        last=lines[-1]; x=X0+sum(d.textlength(s[0],font=bold if s[2] else font) for s in last)
        if last and last[0][0].startswith("$"):
            d.rectangle([x+2,y-LH+3,x+12,y-3],fill=FG)
    return im

frames=[]  # (image, duration_ms)
def add(lines, ms, cursor=True):
    frames.append((frame(lines,cursor), ms))

def tool_seg(line):
    line=line.strip()
    if "failed" in line:
        return [("  "+line, RED, False)]
    name,_,rest=line.partition(" -> ")
    return [("  "+name+" -> ", FG, False), (rest, GREEN, False)]

def stats_lines(s):
    return [
      [(f"model calls: {s['model_calls']}  tool calls: ",FG,False),(str(s['tool_calls']),FG,True),
       ("  tool errors: ",FG,False),(str(s['tool_errors']),RED if s['tool_errors'] else GREEN,True)],
      [(f"tokens: {s['input_tokens']:,} in + {s['output_tokens']:,} out = ",FG,False),(f"{s['total_tokens']:,}",GOLD,True)],
      [(f"time: {s['seconds']:.1f}s  trace: ",FG,False),(s['trace_id'],BLUE,False)],
    ]

L=[]
add(L,700)
cmd1="python -m triage_agent --mode before"
for i in range(0,len(cmd1)+1,2):
    add([[("$",PROMPT,True),(" "+cmd1[:i],FG,False)]],60)
L=[[("$",PROMPT,True),(" "+cmd1,FG,False)]]
add(L,900)
L=L+[[("=== mode: before ===",GOLD,True)]]
add(L,400,False)
for ln in b["steps_log"]:
    L=L+[tool_seg(ln)]; add(L,650 if "failed" not in ln else 500,False)
L=L+[[]]+stats_lines(b)
add(L,3200,False)
L=L+[[("report: [triage report omitted]",DIM,False)],[]]
add(L,500,False)
cmd2="python -m triage_agent --mode after"
base=list(L)
for i in range(0,len(cmd2)+1,2):
    add(base+[[("$",PROMPT,True),(" "+cmd2[:i],FG,False)]],60)
L=base+[[("$",PROMPT,True),(" "+cmd2,FG,False)]]
add(L,900)
L=L+[[("=== mode: after ===",GOLD,True)]]
add(L,400,False)
for ln in a["steps_log"]:
    L=L+[tool_seg(ln)]; add(L,600,False)
L=L+[[]]+stats_lines(a)
add(L,3200,False)

# comparison screen
C=[[("=== before vs after (live runs sent to Sentry) ===",GOLD,True)],[]]
rows=[("", "before","after"),
      ("input tokens", f"{b['input_tokens']:,}", f"{a['input_tokens']:,}"),
      ("output tokens", f"{b['output_tokens']:,}", f"{a['output_tokens']:,}"),
      ("total tokens", f"{b['total_tokens']:,}", f"{a['total_tokens']:,}"),
      ("tool calls", str(b['tool_calls']), str(a['tool_calls'])),
      ("tool errors", str(b['tool_errors']), str(a['tool_errors'])),
      ("run time", f"{b['seconds']:.1f}s", f"{a['seconds']:.1f}s")]
for i,(k,v1,v2) in enumerate(rows):
    if i==0:
        C.append([(f"  {k:<16}{v1:>10}{v2:>10}",DIM,True)])
    else:
        C.append([(f"  {k:<16}",FG,False),(f"{v1:>10}",RED if k in('input tokens','tool errors','run time','total tokens') else FG,True),(f"{v2:>10}",GREEN,True)])
C+= [[],[("  before trace: ",DIM,False),(b['trace_id'],BLUE,False)],
     [("  after trace:  ",DIM,False),(a['trace_id'],BLUE,False)],[],
     [("  Fixes: short, redacted tool output; inspect_hooks reads settings.json;",FG,False)],
     [("         no blind retries of a failed tool call.",FG,False)],[],
     [("$",PROMPT,True),(" ",FG,False)]]
add(C,6500)

os.makedirs("/tmp/sentrygif",exist_ok=True)
for f in os.listdir("/tmp/sentrygif"): os.remove("/tmp/sentrygif/"+f)
lst=[]
for i,(im,ms) in enumerate(frames):
    p=f"/tmp/sentrygif/f{i:03d}.png"; im.save(p)
    lst.append(f"file '{p}'\nduration {ms/1000:.3f}")
lst.append(f"file '{p}'")
open("/tmp/sentrygif/list.txt","w").write("\n".join(lst))
subprocess.run("ffmpeg -y -loglevel error -f concat -safe 0 -i /tmp/sentrygif/list.txt -vf 'fps=10,split[a][b];[a]palettegen=max_colors=64:stats_mode=full[p];[b][p]paletteuse=dither=none:diff_mode=rectangle' -loop 0 demo-before-after.gif",shell=True,check=True)
print("frames",len(frames),"seconds",sum(ms for _,ms in frames)/1000)
