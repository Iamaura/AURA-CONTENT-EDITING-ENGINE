import {spawn} from 'node:child_process'
import {mkdtempSync,readFileSync,rmSync} from 'node:fs'
import {pathToFileURL} from 'node:url'
const dir=mkdtempSync('/private/tmp/worldshift-')
const chrome=spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',['--headless=new','--no-first-run','--disable-background-networking','--disable-sync','--disable-gpu','--remote-debugging-port=0','--user-data-dir='+dir,pathToFileURL(process.cwd()+'/Review.html').href],{stdio:'ignore'})
const wait=ms=>new Promise(r=>setTimeout(r,ms))
try{
 let page
 for(let i=0;i<60&&!page;i++){await wait(160);try{const port=readFileSync(dir+'/DevToolsActivePort','utf8').split('\n')[0];page=(await (await fetch('http://127.0.0.1:'+port+'/json/list')).json()).find(e=>e.url.includes('/Review.html'))}catch{}}
 const s=new WebSocket(page.webSocketDebuggerUrl)
 await new Promise(r=>s.onopen=r)
 let id=0
 async function read(expression){
 return await new Promise((r,reject)=>{s.onmessage=e=>{const res=JSON.parse(e.data);if(res.id===id){if(res.result?.exceptionDetails)reject(res.result.exceptionDetails.text);else r(res.result.result.value)}};s.send(JSON.stringify({id:++id,method:'Runtime.evaluate',params:{expression,userGesture:true,returnByValue:true}}))})}
 await wait(550)
 console.log(await read('[v.duration,v.videoWidth,v.videoHeight,clips.length]'))
 await read("el('cues').children[1].click()");await wait(1300)
 console.log('Post loop',await read('[v.currentTime,v.paused,start,end]'))
 await read('v.pause();switchTo(1)');await wait(500)
 console.log('Continuum previous',await read('[selected,v.currentTime,v.duration,v.error?.message]'))
 await read('switchTo(0)');await wait(550)
 console.log('Focus',await read('[selected,v.currentTime,v.duration,v.error?.message]'))
 s.close()
}finally{chrome.kill();await wait(500);rmSync(dir,{force:true,recursive:true,maxRetries:2})}
