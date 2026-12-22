// 그림을 다 맞추면 그림 조각을 움직여요. 모든 움직임이 한 바퀴(T초)에 딱 맞게 되풀이해서 이음매가 없어요. 좌표는 모두 1050x700 그림 기준이에요.
// 3장 기차: 배경·조각은 img/ui/train/ (만드는 법: design/train/README.md)
// 1·2·4·5장: 배경·조각은 img/ui/scene/, 움직임 값은 scenes-data.js (만드는 법: design/scenes/README.md)
(()=>{
const TAU=Math.PI*2, sin=x=>Math.sin(x*TAU), mod=(a,b)=>((a%b)+b)%b;
const load=n=>new Promise((ok,no)=>{ const i=new Image(); i.onload=()=>ok(i); i.onerror=no; i.src='img/ui/'+n+'.webp'; });
// 연기: 가장자리가 흐린 점을 촘촘히 겹쳐 한 덩어리로 보이게 해요. 그늘을 먼저 다 깔고 흰 연기를 얹어요
const soft=(c,mid)=>{ const k=document.createElement('canvas'); k.width=k.height=64; const g=k.getContext('2d'), q=g.createRadialGradient(32,32,0,32,32,32); q.addColorStop(0,`rgba(${c},1)`); q.addColorStop(mid,`rgba(${c},.8)`); q.addColorStop(1,`rgba(${c},0)`); g.fillStyle=q; g.fillRect(0,0,64,64); return k; };
const SHADE=soft('176,184,208',.45), WHITE=soft('255,255,255',.5), WARM=soft('255,205,110',.3);
const dot=(g,im,x,y,r,a)=>{ if(r<=0||a<=0) return; g.globalAlpha=Math.min(1,a); g.drawImage(im,x-r,y-r,r*2,r*2); };
const smoke=(g,ps)=>{ for(const [x,y,r,a] of ps) dot(g,SHADE,x+r*.1,y+r*.2,r*1.12,a*.75); for(const [x,y,r,a] of ps) dot(g,WHITE,x-r*.08,y-r*.12,r,a); g.globalAlpha=1; };
const PATH=[-112.6,131.4,-105.8,133.7,-99,135.9,-92.2,138.2,-85.3,140.4,-78.5,142.7,-71.7,144.9,-64.9,147.2,-58.1,149.4,-51.3,151.7,-44.5,153.9,-37.7,156.2,-30.9,158.4,-24.1,160.7,-17.3,162.9,-10.5,165.2,-3.7,167.4,3.1,169.7,9.9,171.9,16.7,174.2,23.5,176.5,30.3,178.7,37.1,181,43.9,183.3,50.7,185.5,57.4,187.8,64.2,190.1,71,192.3,77.8,194.6,84.7,196.9,91.5,199.2,98.4,201.5,105.3,203.8,112.3,206.1,119.2,208.4,126.2,210.7,133.1,213.1,140.1,215.5,147,217.9,153.9,220.4,160.7,222.9,167.6,225.5,174.4,228.1,181.2,230.7,187.8,233.5,194.3,236.4,200.5,239.4,206.5,242.6,212.3,245.9,217.8,249.3,222.9,252.9,227.5,256.7,231.4,260.7,234.4,265,236.5,269.4,237.7,273.9,237.9,278.4,237.3,283,235.6,287.5,233.1,292,229.8,296.4,225.9,300.6,221.5,304.8,216.8,308.9,211.7,312.9,206.4,316.9,200.7,320.8,194.7,324.6,188.5,328.3,182.1,331.9,175.7,335.6,169.4,339.4,163.2,343.2,157,347.1,150.8,351,144.7,354.9,138.6,358.9,132.7,363,127.1,367.2,121.7,371.5,116.5,375.9,111.6,380.4,106.8,385,102.4,389.7,98.2,394.5,94.3,399.4,90.8,404.3,87.6,409.4,84.7,414.5,82.1,419.7,79.8,425,77.8,430.3,76.2,435.7,75,441.1,74.2,446.6,73.8,452.1,73.7,457.7,74.1,463.3,74.8,468.9,76,474.5,77.7,480.2,80,485.8,82.8,491.4,86.3,496.9,90.4,502.3,95,507.7,100,513,105.6,518.2,111.7,523.3,118.2,528.3,125.3,533.1,132.9,537.8,140.9,542.4,149.1,546.8,157.6,551.2,166.4,555.5,175.4,559.7,184.6,563.8,194.1,567.7,203.7,571.7,213.4,575.6,223.3,579.4,233.2,583.3,243.3,587.1,253.4,590.9,263.5,594.7,273.6,598.6,283.5,602.6,293.3,606.8,302.8,611.1,312.3,615.4,321.8,619.9,331.5,624.2,341.5,628.4,351.7,632.5,362.3,636.4,373,640.3,383.9,644,395.1,647.6,406.6,650.9,418.4,654,430.6,656.8,443.1,659.3,455.8,661.5,468.7,663.4,481.8,664.9,495,666,508.4,666.5,521.8,666.5,535.2,665.8,548.4,664.6,561.4,662.9,574.2,660.7,586.7,658.3,598.9,655.5,610.7,652.4,622.2,649,633.3,645.4,644,641.4,654.3,637.3,664.5,633.1,674.4,628.9,684.2,624.5,693.8,620.2,703.3,615.7,712.7,611.3,721.8,606.8,730.8,602.2,739.7,597.6,748.6,593.1,757.3,588.5,766,583.9,774.6,579.3,783.2,574.8,791.6,570.2,800,565.6,808.4,561.1,816.7,556.6,825,552.1,833.4,547.6,841.7,543.2,850.1,538.8,858.4,534.5,866.8,530.2,875.2,525.9,883.5,521.6,891.8,517.4,900,513.2,908.2,508.9,916.2,504.7,924.2,500.4,932.1,496.2,940,491.9,947.8,487.7,955.6,483.4,963.3,479.2,971.1,475.1,978.8,470.9,986.4,466.8,994.1,462.6,1001.7,458.5,1009.3,454.4,1016.8,450.4,1024.3,446.3,1031.8,442.2,1039.2,438.2,1046.7,434.2,1054,430.2,1061.4,426.2,1068.7,422.3,1076,418.3,1083.3,414.4,1090.5,410.5,1097.7,406.6,1104.9,402.7,1112,398.8,1119.1,395,1126.2,391.1,1133.3,387.3,1140.3,383.5,1147.3,379.7,1154.2,376,1161.2,372.2,1168.1,368.5]; // 두 레일 가운데, 기차 단위 12마다 한 점(x,y 차례로)
const CELL={engine: [228, 228, 56.0, 86.98], car1: [176, 178, 44.0, 71.98], car2: [176, 174, 44.0, 69.98], car3: [176, 178, 44.0, 71.98], car4: [176, 170, 44.0, 67.98]}; // 한 칸 너비, 높이, 바퀴가 닿는 가운데 점
// 기차를 가리는 앞쪽 모양: 왼쪽 굴 돌·언덕, 오른쪽 굴 돌·언덕
const FRONT=[[86,220,86,172,87,158,92,140,102,128,112,121,112,90,-45,90,-45,220],[982,438,980,423,975,410,967,397,957,388,943,382,937,360,1127,360,1127,510,992,510,992,503,979,498,980,477,981,453]];
const CARS=[['engine',0,24],['car1',91,21],['car2',171,21],['car3',251,21],['car4',331,21]]; // 이름, 기관차 뒤로 떨어진 거리, 가운데에서 바퀴까지
const STEP=12, LEN=(PATH.length/2-1)*STEP, SPEED=135, FROM=250; // FROM: 기관차가 굴 속에서 출발하는 자리. 마지막 칸이 굴에 숨은 뒤 선로 끝까지 2초쯤 비어 있어요
const TRIP=(LEN+331-FROM)/SPEED, PUFF=9, LIFE=1.9;
const scaleAt=y=>.68+.44*Math.min(1,Math.max(0,(y-190)/470)); // 멀리 있으면 작게
const at=s=>{ const f=Math.min(LEN-.01,Math.max(0,s))/STEP, i=Math.floor(f)*2, t=f%1; return [PATH[i]+(PATH[i+2]-PATH[i])*t, PATH[i+1]+(PATH[i+3]-PATH[i+1])*t]; };
const pose=(s,b)=>{ const p=at(s+b), q=at(s-b), x=(p[0]+q[0])/2, y=(p[1]+q[1])/2; return {x,y,k:scaleAt(y),h:Math.atan2((p[1]-q[1])*2,p[0]-q[0])}; }; // 땅은 세로로 절반 눌려 보여요
function drawTrain(g,z,im,t){
  const tt=t%TRIP, s0=FROM+tt*SPEED;
  const cars=CARS.map(([n,d,b])=>({n,s:s0-d,b})).filter(v=>v.s>0&&v.s<LEN).map(v=>({...v,...pose(v.s,v.b)})).sort((a,b)=>a.y-b.y);
  for(const v of cars){ // 바닥 그늘
    g.setTransform(z,0,0,z*.5,v.x*z,v.y*z); g.rotate(v.h); g.fillStyle='rgba(70,52,40,.2)'; const l=(v.n==='engine'?50:38)*v.k, d=23*v.k; g.beginPath(); g.roundRect(-l,-d,l*2,d*2,8); g.fill(); }
  for(const v of cars){
    const [cw,ch,ax,ay]=CELL[v.n], i=Math.min(47,Math.max(0,Math.round((v.h*180/Math.PI+52)/4))), r=(i*4-52)*Math.PI/180;
    // 그림은 4도마다 하나라서, 남는 각도는 살짝 돌려 메워요
    const a=Math.atan2(Math.sin(v.h)*.5,Math.cos(v.h))-Math.atan2(Math.sin(r)*.5,Math.cos(r));
    g.setTransform(z*v.k,0,0,z*v.k,v.x*z,v.y*z); g.rotate(a); g.drawImage(im[v.n],i%8*cw,Math.floor(i/8)*ch,cw,ch,-ax,-ay,cw/2,ch/2);
  }
  g.setTransform(z,0,0,z,0,0); g.globalCompositeOperation='destination-out'; g.fillStyle='#000';
  for(const f of FRONT){ g.beginPath(); for(let i=0;i<f.length;i+=2) g.lineTo(f[i],f[i+1]); g.fill(); }
  g.globalCompositeOperation='source-over';
  // 연기: 지나온 굴뚝 자리에서 피어올라 커졌다가 작아져요. 굴 밖에서 나온 것만
  const puffs=[];
  for(let n=Math.floor(s0/PUFF);n*PUFF>s0-LIFE*SPEED;n--){
    const v=pose(n*PUFF,24), x=v.x+28*Math.cos(v.h)*v.k, y=v.y+(14*Math.sin(v.h)-64)*v.k, a=(s0-n*PUFF)/SPEED/LIFE;
    if(x<112||x>925||a<0) continue;
    puffs.push([x-a*16+Math.sin(n*2.3)*5*a, y-a*36+Math.cos(n*3.7)*4*a, v.k*(5+15*Math.sqrt(a)), Math.min(1,a*9)*Math.pow(1-a,1.1)*.95]);
  }
  smoke(g,puffs);
  g.setTransform(z,0,0,z,854.7*z,68.1*z); g.rotate(t*.45); g.drawImage(im.rotor,-80,-80,160,160); // 풍차
}

/* ---- 1·2·4·5장 ---- */
const T=24;
// 성 뒤로 지나가는 레고 기차: 성을 사이에 두고 선로 두 줄(오른쪽 선로는 77 위). 각각 [보이는 x 범위, 세로 옮김, 앞에서 가리는 모양]
const LEGO=[[-60,706,0,[[677,140,680,126,690,121,728,121,737,128,737,320,690,258,678,250],[627,172,640,166,648,172,644,190,643,235,636,235,637,190,631,187]]],[897,1110,-77,[[850,100,927,128,927,215,938,228,950,246,950,300,850,330]]]];
const clip=(g,p)=>{ g.beginPath(); for(let i=0;i<p.length;i+=2) g.lineTo(p[i],p[i+1]); g.closePath(); };
function lego(g,im,D,t){
  const by=n=>D.p.find(p=>p.id===n), s=t*56-225, cars=[['grn',-200,-110],['blue',-150,-82.5],['yel',-100,-55],['grn',-50,-27.5],['blue',0,0],['loco',0,0]];
  LEGO.forEach(([x0,x1,up,front],i)=>{
    g.save(); g.beginPath(); g.rect(x0,0,x1-x0,700); g.clip();
    for(const [n,dx,dy] of cars){ const p=by(n), x=s+dx, y=s*.55+dy+up+Math.sin(t*9+dx)*.35; g.drawImage(im,...p.q,p.x+x,p.y+y,p.q[2],p.q[3]); }
    g.globalCompositeOperation='destination-out'; g.fillStyle='#000'; for(const f of front){ clip(g,f); g.fill(); }
    g.restore();
  });
  const ps=[]; // 굴뚝(539,30)이 보일 때 나온 연기만
  for(let n=Math.floor(t*7);n>t*7-14&&n>=0;n--){ const a=(t*7-n)/14, q=(n/7)*56-225, x=539+q, up=x>800?-77:0; if(x>684&&x<935||x>1080) continue;
    ps.push([x-a*20+Math.sin(n*2.3)*4*a,30+q*.55+up-a*34+Math.cos(n*3.7)*3*a,4+12*Math.sqrt(a),Math.min(1,a*9)*Math.pow(1-a,1.1)*.95]); }
  return ps;
}
// 조각 하나의 자세: 제자리를 기준으로 옮기고 돌리고 늘여요
function pose1(g,p,u){
  const [,,w,h]=p.q, px=p.px??p.x+w/2, py=p.py??p.y+h; let dx=0,dy=0,r=0,sx=1,sy=1,cy=py;
  if(p.m==='b'){ const k=(1-Math.cos((p.n*u+p.f)*TAU))/2*p.a; sy=1+k; sx=1+k*.3; }
  else if(p.m==='f'){ dx=p.ax*sin(p.n*u+p.f); dy=p.ay*sin(p.n2*u+p.f*1.7); r=p.r*sin(p.n*u+p.f+.2); if(p.fl){ cy=p.y+h/2; const k=1-p.fl[1]*(.5+.5*sin(p.fl[0]*u+p.f)); if(p.fl[2]) sx=k; else sy=k; } }
  else if(p.m==='h') for(const a of p.at){ const q=mod(u-a,1)*T/.75; if(q<1){ const k=q<.16?0:q>.84?0:Math.sin((q-.16)/.68*Math.PI); dy-=k*p.h; const s=q<.16?Math.sin(q/.16*Math.PI):q>.84?Math.sin((q-.84)/.16*Math.PI):0; sy=1-.07*s+.03*k; sx=1+.05*s-.02*k; } }
  else if(p.m==='t'){ const k=.5+.5*sin(p.n*u+p.f); cy=p.y+h/2; sx=sy=.55+.6*k; g.globalAlpha*=.25+.75*k; }
  else if(p.m==='fire'){ sy=1.05+.1*sin(p.n*u)+.06*sin(p.n*1.5*u+.3); }
  g.translate(px+dx,cy+dy); g.rotate(r*Math.PI/180); g.scale(sx,sy); g.translate(-px,-cy);
}
function piece(g,im,p,u,D){
  const [ax,ay,w,h]=p.q; g.save();
  if(p.up) pose1(g,D.p.find(q=>q.id===p.up),u);
  pose1(g,p,u);
  if(p.m==='w'||p.m==='r') for(let i=0;i<w;i+=2){ // 깃발과 가랜드: 세로로 잘게 나눠 물결치게
    const k=i/w, e=p.m==='r'?Math.sin(k*Math.PI):p.R?1-k:k, d=e*p.a*sin(p.n*u+p.f-(p.R?1-k:k)*(p.m==='r'?.5:.9)), c=Math.min(2.6,w-i); g.drawImage(im,ax+i,ay,c,h,p.x+i,p.y+d,c,h); }
  else g.drawImage(im,ax,ay,w,h,p.x,p.y,w,h);
  g.restore();
}
const NATIVE={d1:1,d2:-1,fi2:-1}; // 그림 속에서 바라보는 쪽
function jump(g,im,D,t,[n,x,y,dir,f,hi]){ // 물 위로 뛰어올랐다가 물속으로
  const p=D.p.find(q=>q.id===n), L=1.5, q=mod(t-f*T,T)/L, w=hi*1.5, [ax,ay,pw,ph]=p.q;
  if(q<1){ const k=q*2-1; g.save(); g.beginPath(); g.rect(x-200,y-300,400,300); g.clip();
    g.translate(x+dir*w/2*k,y+ph*.55-(hi+ph*.55)*(1-k*k)); g.rotate(dir*Math.atan(k*2*(hi+ph*.5)/w)*.85); g.scale(dir*NATIVE[n],1); g.drawImage(im,ax,ay,pw,ph,-pw/2,-ph/2,pw,ph); g.restore(); }
  for(const [a,e] of [[.08,-1],[.9,1]]){ const s=(q-a)*L/.9; if(s<0||s>1) continue; const X=x+dir*w/2*e*.9; // 물보라
    g.globalAlpha=(1-s)*.9; g.strokeStyle='#fff'; g.lineWidth=2; g.beginPath(); g.ellipse(X,y+1,5+15*s,2+4*s,0,0,TAU); g.stroke();
    g.fillStyle='#fff'; for(let i=0;i<9;i++){ const v=(i-4)*5+Math.sin(i*5)*4, h=9+9*mod(i*.618,1); g.beginPath(); g.ellipse(X+v*(.3+s),y-Math.sin(Math.min(1,s*1.15)*Math.PI)*h,1.1+mod(i*.38,1),1.6+1.4*mod(i*.38,1),v*.03,0,TAU); g.fill(); } g.globalAlpha=1; }
}
const D4=(x,y,r)=>{ const p=new Path2D(); for(let i=0;i<8;i++){ const a=i*Math.PI/4, q=i%2?r*.24:r; p.lineTo(x+Math.sin(a)*q*(i%4===2?.75:1),y-Math.cos(a)*q); } p.closePath(); return p; };
// 굴뚝 연기·김: 한 바퀴에 N개를 고르게 내보내요. [x, y, 크기, 어긋남, 딸린 배]
const plume=(t,x,y,k,f,N,life,a0)=>{ const o=[], q=t/T*N+f; for(let n=Math.floor(q);n>q-life*N/T;n--){ const a=(q-n)/(life*N/T), h=mod(n,N); o.push([x+k*(26*a*a+Math.sin(h*2.4)*5*a),y-k*(44*a)+Math.cos(h*3.9)*2*a,k*(4+13*Math.sqrt(a)),Math.min(1,a*7)*Math.pow(1-a,1.2)*a0]); } return o; };
function drawScene(g,z,im,t,D){
  t=mod(t,T); const u=t/T, at=im.art, ps=[];
  g.setTransform(z,0,0,z,0,0);
  for(const [a,b,c,d,e,f,h,i] of D.fall||[]) for(let k=0;k<16;k++){ // 폭포
    const s=mod(k*.37+u*(18+k%3*4),1), v=(k%8+.5)/8, x=(a+(c-a)*v)*(1-s)+(h+(e-h)*v)*s, y=b+(f-b)*s; g.globalAlpha=Math.sin(s*Math.PI)*.75; g.strokeStyle='#fff'; g.lineWidth=1.4; g.lineCap='round'; g.beginPath(); g.moveTo(x,y); g.lineTo(x,Math.min(f,y+9)); g.stroke(); }
  (D.glint||[]).forEach(([x,y,l],i)=>{ // 물결 반짝임. 길이가 음수면 비스듬한 물길
    const n=5+i%3, a=mod(n*u+i*.37,1), s=Math.sin(a*Math.PI), sl=l<0?-.56:0, w=Math.abs(l), X=x+(a-.5)*12, Y=y+(a-.5)*12*sl; g.globalAlpha=s*.85; g.strokeStyle='#fff'; g.lineWidth=1.7; g.lineCap='round'; g.beginPath(); g.moveTo(X-w/2*s,Y-w/2*s*sl); g.quadraticCurveTo(X,Y-(sl?0:2.5),X+w/2*s,Y+w/2*s*sl); g.stroke(); });
  g.globalAlpha=1;
  const trail=D.p.some(p=>p.m==='train')?lego(g,at,D,t):null;
  for(const j of D.jump||[]) jump(g,at,D,t,j);
  const jumps=new Set((D.jump||[]).map(j=>j[0]));
  for(const p of D.p) if(p.m&&p.m!=='train'&&!jumps.has(p.id)) piece(g,at,p,u,D);
  for(const [n,x,y] of D.spin||[]){ const p=D.p.find(q=>q.id===n), [ax,ay,w,h]=p.q; g.save(); g.translate(x,y); g.rotate(u*TAU*2); g.drawImage(at,ax,ay,w,h,-w/2,-h/2,w,h); g.restore(); }
  if(trail) smoke(g,trail);
  for(const [x,y,rx,ry,c] of D.blink||[]) if([.11,.4,.43,.78].some(b=>mod(u-b,1)<.007)){ g.fillStyle=c; g.beginPath(); g.ellipse(x,y,rx,ry,0,0,TAU); g.fill(); g.strokeStyle='#4A3020'; g.lineWidth=1.8; g.lineCap='round'; g.beginPath(); g.arc(x,y-1,3.6,.15*Math.PI,.85*Math.PI); g.stroke(); }
  for(const [x,y,X,Y] of D.drop||[]) for(let k=0;k<7;k++){ const s=mod(u*28+k/7,1); g.globalAlpha=Math.sin(s*Math.PI); g.fillStyle='#7CC4E4'; g.beginPath(); g.arc(x+(X-x)*s-k%3*2*s,y-5*Math.sin(s*Math.PI)+(Y-y)*s*s+k%2*2,1.5,0,TAU); g.fill(); }
  g.globalAlpha=1;
  (D.mist||[]).forEach(([x,y,r])=>{ for(let k=0;k<7;k++){ const s=mod(u*14+k/7,1); dot(g,WHITE,x+(k-3)*6,y-5*s,r*(.6+.5*s),Math.sin(s*Math.PI)*.6); } });
  (D.glow||[]).forEach(([x,y,r,n,up],i)=>{ g.save(); if(up) pose1(g,D.p.find(q=>q.id===up),u); dot(g,WARM,x,y,r,.3+.16*sin(n*u+i*.3)+.08*sin(n*3*u)); g.restore(); });
  for(const [x,y,k,f,up] of D.puff||[]){ g.save(); if(up) pose1(g,D.p.find(q=>q.id===up),u); smoke(g,plume(t,x,y,k,f,120,3,.9)); g.restore(); }
  for(const [x,y,k,f] of D.steam||[]) for(const q of plume(t,x,y,k*.75,f,96,2.6,.5)) dot(g,WHITE,...q);
  (D.star||[]).forEach(([x,y,r],i)=>{ const s=Math.max(0,sin((4+i%4)*u+i*.31)); if(s>.02){ g.globalAlpha=s; g.fillStyle='#FFF6CF'; g.strokeStyle='rgba(226,178,92,.7)'; g.lineWidth=.8; const p=D4(x,y,r*(.5+.6*s)); g.fill(p); g.stroke(p); } });
  g.globalAlpha=1;
}
const KIND={train:{T:TRIP,files:{bg:'train/bg',rotor:'train/rotor',...Object.fromEntries(CARS.map(x=>[x[0],'train/'+x[0]]))},draw:drawTrain}};
for(const k in window.SCENES) KIND[k]={T,files:{bg:`scene/${k}-bg`,art:`scene/${k}`},draw:(g,z,im,t)=>drawScene(g,z,im,t,SCENES[k])};
const cache={};
window.picScene=(c,key)=>{
  const K=KIND[key]; let on=false, id=0, last=0, t=0, im;
  const draw=()=>{ const w=Math.round(c.clientWidth*Math.min(2,devicePixelRatio||1)); if(!w) return;
    if(c.width!==w){ c.width=w; c.height=Math.round(w/1.5); }
    const g=c.getContext('2d'), z=w/1050; g.setTransform(z,0,0,z,0,0); g.clearRect(0,0,1050,700); K.draw(g,z,im,t); };
  const tick=now=>{ id=0; if(!on||!c.isConnected) return;
    const dt=Math.min(.1,(now-last)/1000); last=now;
    if(!document.querySelector('.tt-veil')){ t+=dt; draw(); } // 잠깐 멈춤이면 그림도 멈춰요
    id=requestAnimationFrame(tick); };
  const names=Object.keys(K.files);
  (cache[key]??=Promise.all(names.map(n=>load(K.files[n]))).then(a=>Object.fromEntries(names.map((n,i)=>[n,a[i]])))).then(a=>{
    if(!c.isConnected) return; im=a;
    draw(); c.parentElement.style.setProperty('--img',`url(${im.bg.src})`);
    // 화면에 안 보이면 그리지 않아요
    new IntersectionObserver(e=>{ on=e[e.length-1].isIntersecting; if(on&&!id){ last=performance.now(); id=requestAnimationFrame(tick); } }).observe(c);
  }).catch(()=>{ delete cache[key]; }); // 그림을 못 받으면 멈춘 그림 그대로
  c._at=x=>{ on=false; t=x; draw(); }; c._trip=K.T; // 확인용: 정한 때로 멈춰 보기
};
})();
