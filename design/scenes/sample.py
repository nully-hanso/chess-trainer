# 다섯 장을 한 번에 보는 견본(파일 하나): python3 sample.py -> sample.html
import base64, json, re
R='../../'; js=open(R+'scenes.js').read(); a="i.src='img/ui/'+n+'.webp'"; assert a in js
names=[f'scene/{k}{s}' for k in ('kingdom','brick','chef','yi') for s in ('-bg','')]+['train/'+n for n in ('bg','rotor',*re.findall(r"\['(engine|car\d)'",js))]
IMG={n:'data:image/webp;base64,'+base64.b64encode(open(R+f'img/ui/{n}.webp','rb').read()).decode() for n in names}
CH=[('kingdom','1장'),('brick','2장'),('train','3장'),('chef','4장'),('yi','5장')]
open('sample.html','w').write('''<!DOCTYPE html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>체스 그림 다섯 장 견본</title>
<style>body{margin:0;padding:16px;background:#DCEEF9;font:700 18px -apple-system,sans-serif;color:#3A2E2A}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:16px;max-width:1500px;margin:auto}
button{all:unset;cursor:pointer;display:block}button:focus-visible{outline:4px solid #3E8FF0;outline-offset:4px;border-radius:14px}button.on{grid-column:1/-1}.pic{aspect-ratio:3/2;border-radius:14px;overflow:hidden;background:var(--img) 0/100% 100%}canvas{width:100%;height:100%;display:block}</style>
<p>그림을 누르면 커지고, 다시 누르면 작아져요.</p><main>'''+''.join(f'<button data-k="{k}">{l}<div class="pic"><canvas></canvas></div></button>' for k,l in CH)+'</main>\n<script>const IMG='+json.dumps(IMG)+';</script>\n<script>'+open(R+'scenes-data.js').read()+'</script>\n<script>'+js.replace(a,'i.src=IMG[n]')+'''</script>
<script>document.querySelectorAll('button').forEach(b=>{ picScene(b.querySelector('canvas'),b.dataset.k); b.onclick=()=>{ b.classList.toggle('on'); b.scrollIntoView({block:'nearest'}); }; });</script></html>''')
