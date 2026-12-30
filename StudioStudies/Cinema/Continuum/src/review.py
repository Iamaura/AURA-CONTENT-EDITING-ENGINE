from pathlib import Path
p=Path('Cinema/Continuum')
a=Path('Cinema/Catalog.html').read_text().split('<main>')[0].replace('Engine · 01','Engine · Continuum').replace('Study 01','Continuum')
a+="""
<main><aside>
<video controls playsinline preload="auto" src="Continuum.mp4"></video>
<div class=bar><button onclick="step(-1)">− 1 frame</button><span id=counter>000 / 252</span><button onclick="step(1)">+ 1 frame</button></div>
<div class=bar><button onclick="play(.5)">½ speed</button><button onclick="play(1)">Real time</button><button onclick="range(0,252)">Full cut</button></div>
</aside><section>
<small>ONE TAKE &nbsp; / &nbsp; TWO CUTS</small>
<h2 id=label>Continuum</h2>
<div class=bar><button onclick="switchTo(0)" id=newer class=sel>Continuum</button><button onclick="switchTo(1)" id=older>Previous Ice</button></div>
<p>Switch cuts at the same point in the performance. Choose a passage below to loop it with a few frames on either side.</p>
<nav id=cues></nav>
<p>Private review &nbsp;·&nbsp; Simulated engagement &nbsp;·&nbsp; Fictional currency</p>
</section></main>
<footer><a href="Continuum.mp4">Play MP4</a><a href="proof/transitions.jpg">Inspect cuts</a><a href="README.md">Source notes</a></footer>
<script>
const v=document.querySelector('video'), el=id=>document.getElementById(id);
let start=0,end=252,selected=0;
const clips=[[0,60,'From the booth to the post'],[60,113,'Post folds into the die'],[94,116,'Bounce and exit'],[113,152,'Through the crystal'],[152,180,'Slow Dance cover'],[175,202,'Torn page to film gate'],[193,238,'The counter takes over'],[230,252,'Engraving back to skin']];
function play(speed){v.playbackRate=speed;v.play()}
function step(delta){v.pause();v.currentTime=(Math.max(0,Math.min(251,Math.floor(v.currentTime*30)+delta))+.1)/30}
function range(lo,hi){start=Math.max(0,lo-3);end=Math.min(252,hi+3);v.currentTime=start/30;v.play();[...el('cues').children].forEach((b,i)=>b.classList.toggle('sel',clips[i][0]===lo&&clips[i][1]===hi))}
function switchTo(i){
 if(i===selected)return;
 const t=v.currentTime,rate=v.playbackRate,playing=!v.paused;
 selected=i;v.pause();el('label').textContent=i?'Previous Ice':'Continuum';
 el('newer').classList.toggle('sel',!i);el('older').classList.toggle('sel',!!i);
 v.onloadedmetadata=()=>{v.currentTime=t;v.playbackRate=rate;if(playing)v.play()};
 v.src=i?'../Ice/World-Shift-Ice.mp4':'Continuum.mp4';v.load()
}
clips.forEach(([lo,hi,t])=>{let b=document.createElement('button');b.innerHTML='<time>'+(lo/30).toFixed(2)+' s</time>'+t;b.onclick=()=>range(lo,hi);el('cues').appendChild(b)});
function tick(){
 if(!v.paused&&!v.seeking&&v.currentTime>=end/30)v.currentTime=start/30;
 el('counter').textContent=String(Math.min(251,Math.floor(v.currentTime*30))).padStart(3,'0')+' / 252';requestAnimationFrame(tick)
}
v.onended=()=>{v.currentTime=start/30;v.play()};tick()
</script></html>
"""
(p/'Review.html').write_text(a)
