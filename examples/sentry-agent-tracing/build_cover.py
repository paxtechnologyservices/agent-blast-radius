import subprocess, os
A="/workspace/revenue/ai-blockchain-guides/assets"
h=f"""<html><head><style>
@font-face{{font-family:SG;src:url(file://{A}/space-grotesk-700.woff2)}}@font-face{{font-family:Inter;src:url(file://{A}/inter-400.woff2)}}@font-face{{font-family:Inter;font-weight:600;src:url(file://{A}/inter-600.woff2)}}
*{{margin:0;box-sizing:border-box}}body{{width:1000px;height:420px;position:relative;background:linear-gradient(150deg,#0B3D91,#082B66 70%);color:#fff;font-family:Inter;overflow:hidden}}
.k{{position:absolute;left:48px;top:50px;background:#F0B400;color:#082B66;font:700 19px SG;letter-spacing:.06em;padding:8px 16px;border-radius:6px}}
h1{{position:absolute;left:48px;top:102px;width:600px;font:700 37px/1.14 SG}}
p{{position:absolute;left:48px;top:236px;width:600px;font-size:20px;color:#C9D6EE;line-height:1.35}}
.stats{{position:absolute;left:48px;top:300px;display:flex;gap:14px}}
.s{{background:rgba(255,255,255,.07);border:1px solid rgba(240,180,0,.55);border-radius:8px;padding:8px 14px;font:600 16px Inter;color:#EEF3FB;white-space:nowrap}}
.s b{{color:#F0B400;font:700 17px SG}}
.logo{{position:absolute;right:40px;top:60px;width:270px}}
.f{{position:absolute;left:0;right:0;bottom:0;height:46px;border-top:4px solid #F0B400;background:#06224f;display:flex;align-items:center;justify-content:space-between;padding:0 48px;font:600 17px Inter;color:#EEF3FB}}.f b{{color:#F0B400;font:700 18px SG}}
</style></head><body><span class="k">SENTRY AGENT TRACING</span><h1>My repo triage agent burned 36k input tokens. Sentry showed me why.</h1>
<p>Before and after traces from a local tool-calling agent, and the two fixes behind the change.</p>
<div class="stats"><div class="s">Input tokens <b>36,426 &rarr; 3,879</b></div><div class="s">Tool errors <b>4 &rarr; 0</b></div><div class="s">Run time <b>151.3 s &rarr; 19.3 s</b></div></div>
<img class="logo" src="file://{A}/pts-logo.png"><div class="f"><b>PTS</b><span>@paxtechservices &nbsp;|&nbsp; paxtechservices.gumroad.com</span></div></body></html>"""
open("cover.html","w").write(h)
subprocess.run(["google-chrome","--headless=new","--no-sandbox","--disable-gpu","--hide-scrollbars","--window-size=1000,420","--screenshot=sentry-challenge-cover.png","file://"+os.path.abspath("cover.html")],check=True,capture_output=True)
