const finalTemplate=/*FINAL_TEMPLATE*/
const relayData=/*RELAY_DATA*/
const chapters=['归航计划','深海来信','雾海工坊']
let classTab=0
function fullProfile(){
 const p=templateProfile()
 for(const r of Object.values(p.work))r.seal=p.versions.find(v=>v.id===r.seal)
 p.name='十二关样例'
 const reflections=['函数名和参数都要验。重复收到点灯消息时只写一次。','双湾共用一块电池，必须等到工具回执才能更新余电。','上次的频道可以复用，许可需要每次核对。','把换频令和放行条件分别引用，缺一条就暂停。']
 relayData.forEach((base,j)=>{
  const db=JSON.parse(JSON.stringify(base)),i=8+j,prev=p.versions.at(-1),slot='level'+i+'-'+prev.id,a=assess(i,db)
  const v={i,id:'S'+num(i),parent:prev.id,slot,chain:prev.chain.concat([a.obj]),proof:a.proof,time:'教学样例'}
  p.work[slot]={db,seal:v,xp:a.xp,extra:a.extra}
  p.versions.push(v);p.notes[i]=reflections[j]
 })
 return p
}
function showExample(i=0){example=fullProfile();teaching=true;walk(i)}
function practice(i){
 const p=fullProfile()
 p.versions=p.versions.slice(0,i)
 p.work=Object.fromEntries(p.versions.map(v=>[v.slot,p.work[v.slot]]))
 p.notes.fill('',i);p.events=[];p.name='临时带练'
 example=p;teaching=true;openGame(i)
}
function walk(i){
 if(!example||!has(i))return showExample(i)
 chosen=i;homePort()
 const v=has(i),t=follow[i]
 pop('星帆号 · 十二关接力',`<div class="relayBoard">
 <small>临时教学样例　·　点关卡看交接，退出演示后回到个人航图。</small>
 ${chapters.map((title,j)=>`<div class="switchRows"><b>${title}</b>${levels.slice(j*4,j*4+4).map(([name],k)=>{let ix=j*4+k;return act('walk'+ix,num(ix),'',i===ix?'active':'')}).join('')}</div>`).join('')}
 <div class="strip"><small>${num(i)}　${levels[i][0]}　 ·　${v.parent} → ${v.id}　 ·　${row(i).xp} XP</small><h2>${t[0]}</h2><p>${t[1]}</p>
 <details><summary>查看装配与验收证据</summary><p>${esc(describe(i,v.chain[i]))}</p><small>${esc(v.proof)}</small>${i===7?act('checkpoint','对照海试记录','eye','small'):''}</details></div>
 <b>${t[2]}</b>
 ${i===11?primary('finale','启动联航实验'):primary('walk'+(i+1),'下一站 · '+levels[i+1][0])}
 <div class="switchRows">${act('practice'+i,'从本关练起','play','small')}${act('view1','版本链','branch','small')}${act('demo','退出演示','','link')}</div></div>`)
}
function relayPanel(teacher=false){
 const done=has(11)&&!teacher
 return `<section class="relayPanel"><div><small>${teacher?'课堂演示 · 三个模块':done?(example?'临时样例':teaching?'演示档':'完成十二关')+' · '+idText(11):'十二关接力 · '+(example?'临时样例':teaching?'教学演示':'个人航程')}</small><h2>${teacher?'一艘星帆号，十二次交接':done?'最后一封鲸歌':'下一站 · '+levels[current()][0]}</h2><p>${teacher?'先看版本接力，再让学生预测撤回换频令后是否还会点灯。':done?'用已交接的作品试跑四种海况，对照每次决策的证据。':levels[current()][3]}</p>${done?trialStrip():''}</div><div class="switchRows">${teacher?act('showcase','十二关接力','play','small'):done?act('saveFinal','导出作品','save','small'):act('start'+current(),'继续闯关','play','small')}${act(teacher?'trial':'finale',done?(teaching?'试跑演示作品':'运行我的星帆号'):'样例联航','ship','active')}</div></section>`
}
function readyFinal(resume=false){
 const v=has(11)
 const cap={trials:resume?profile().trials?.[v.id]:undefined,chain:v.chain,ids:levels.map((_,i)=>has(i)?.id||'教学样例'),title:(example?'临时教学样例':teaching?'演示作品':'个人作品')+' · '+v.id}
 return finalTemplate.replace('/*CAPSULE*/',()=>JSON.stringify(cap).replaceAll('<','\\u003c'))
}
function openFinale(force=false){
 if(force||!has(11)){example=fullProfile();teaching=true}
 cancelAnimationFrame(anim);artBox?.disconnect();closePop();active=-1
 clearTimeout(flash);$('toast').className='';chosen=11;$('port').hidden=true;$('cab').hidden=false
 $('rail').innerHTML=act('home','航图','back','ghost')+'<strong>十二关 · 联航实验</strong>'+act('view1','我的 Agent','ship','ghost')+act('view2','学习档案','badge','ghost')+act('manual11','手册','book','ghost')+act('saveFinal','导出作品','save','helpBtn')+(teaching?act('demo','退出演示','back','ghost'):'')
 const f=document.createElement('iframe')
 f.id='game';f.title='最后一封鲸歌';$('mount').replaceChildren(f);f.srcdoc=readyFinal(true);window.scrollTo(0,0)
}
function expeditionAction(a){
 if(a==='helpCenter')manualPage(chosen)
 else if(a.startsWith('practice'))practice(Number(a.slice(8)))
 else if(a.startsWith('classTab')){classTab=Number(a.slice(8));paint()}
 else if(a==='finale'||a==='trial')openFinale(a==='trial')
 else if(a==='saveFinal')pop('导出星帆号 · '+idText(11),`<p>${example?'本次导出临时样例。':''}作品包含十二关交接参数、提示词、任务回执和知识片段。分享前请核对内容，勿含个人信息或密钥。</p><p>下载后双击 HTML 可离线试跑四种海况。实验记录在联航页单独导出。</p>${primary('getFinal','下载可运行的 HTML')}`)
 else if(a==='getFinal'){
  const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([readyFinal()],{type:'text/html;charset=utf-8'}));a.download='星帆号_'+idText(11)+'_联航实验.html';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2500);closePop()
 }else return false
 return true
}

const trialLabels=['蓝潮救援','夜班换词','换频令撤回','通行权撤销']
const trialResults={home:'接鲸归港',ask:'仅作咨询',manual:'转交人工',hold:'等待补证'}
function trialEntries(){
 const id=has(11)?.id
 return id?Object.entries(profile().trials?.[id]||{}):[]
}
function trialSummary(){
 const rows=trialEntries()
 return rows.length?'联航 '+rows.length+'/4，最近预测命中 '+rows.filter(([,r])=>r.guess===r.status).length+' 次。'+rows.map(([i,r])=>trialLabels[i]+' '+trialResults[r.guess]+' → '+trialResults[r.status]+'（写入 '+r.writes+' 次）').join('，'):''
}
function trialStrip(){
 const rows=trialEntries()
 return !rows.length?'':`<div class="summaryTrials">联航记录 ${rows.length}/4　${rows.map(([i,r])=>`<span>${trialLabels[i]} · ${trialResults[r.status]}</span>`).join('')}</div>`
}
function recordTrial(win,i,guess,status,writes){
 if(active!==-1||win!==$('game')?.contentWindow||!has(11)||!Number.isInteger(i)||!trialLabels[i]||!Object.hasOwn(trialResults,guess)||!Object.hasOwn(trialResults,status)||!Number.isInteger(writes))return
 const p=profile(),id=has(11).id
 p.trials??={};const rows=p.trials[id]??={}
 rows[i]={guess,status,writes}
 note(id+' · '+trialLabels[i]+' → '+trialResults[status]+' · 点灯 '+writes+' 次')
}
