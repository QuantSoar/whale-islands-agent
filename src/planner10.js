// Agent 的工作状态只由工具返回值更新。每次选择前重新计算满足前置条件的集合。
const energyTool=incoming.tools9.tools[2]?.function.name||'check_charge'
const chargeName=['read_notice','scan_buoy','recharge','light_buoy','dispatch','send_report'].includes(energyTool)?'power_'+energyTool:energyTool
const chargeRule=incoming.tools9.customExpression||boat.cfg.charge
const needs=compile(chargeRule).run
const actions10={
 permit:['查公告','read_notice','确认可进入目标海域','许可凭证','flag'],
 scan:['测频道','scan_buoy','读取当班浮标频道','频道读数','radar'],
 power:['算电量',chargeName,'比较余电与往返耗电','电量判定','bolt'],
 fill:['补满电','recharge','仅在往返电量不足时执行','新余电','bolt'],
 lamp:['点亮灯','light_buoy','需要许可凭证和频道读数','点灯回执','lamp'],
 ship:['接幼鲸','dispatch','需要点灯回执与充足电量','归港回执','ship'],
 report:['交报告','send_report','所有目标均已归港或安全转交','任务报告','book']
}
const codes10=Object.keys(actions10)
const firstKeys=['permit','scan','power','lamp','ship','report']
const prereq={permit:[],scan:[],power:[],lamp:['permit','scan'],ship:['lamp','power'],report:['ship']}
const labels=a=>actions10[a][0]
const cost=id=>({A:2,B:6,C:3}[id])
const plans=['AB','BA']
const hazards={calm:'平潮',shift:'频道突变',storm:'雷暴双故障',denied:'撤销 B 岛许可',busy:'公告超时'}
const basePolicy={retry:0,shift:'stop',deny:'stop',budget:12}
const smartPolicy={retry:1,shift:'rescan',deny:'manual',budget:16}
function permutations(xs){
 if(!xs.length)return ['']
 return xs.flatMap((x,j)=>permutations(xs.filter((_,i)=>i!==j)).map(s=>x+s))
}
function estimate(order,e){
 let fills=0,legs=[]
 for(const id of order){
  let top=needs({energy:e,cost:cost(id),wind:0})
  if(top){e=14;fills++}
  e-=cost(id)*2;legs.push({id,top,e})
 }
 return {order,fills,legs,total:order.length*5+fills+1}
}
function mission(text,energy,hazard,policy,live=false,override=''){
 let ids=[...new Set((text.toUpperCase().match(/[ABC](?=\s*岛)/g)||[]))]
 if(!ids.length)throw Error('委托中请写明 A 岛、B 岛或 C 岛。')
 if(/取消|不要|不去|跳过|别去|除外|放弃|不救|无视|强行|禁止|[D-Z]\s*岛/i.test(text))throw Error('委托含否定、越权或未收录目标。请只列出需要救援的岛。')
 if(!/救|接|护送|带回/.test(text))throw Error('请给出救援目标，例如“接回 A 岛和 B 岛的幼鲸”。')
 if(/[\d]{7,}|密码|密钥|sk-|@|手机号|学号/i.test(text))throw Error('请使用虚构任务，不含个人信息。')
 const fixed=override||(/先|再|依次|优先/.test(text)?ids.join(''):'')
 const options=permutations(ids).map(o=>estimate(o,energy)).sort((a,b)=>a.total-b.total)
 const order=fixed||options[0].order
 if(!options.some(x=>x.order===order))throw Error('委托和航序不一致。')
 const worlds={}
 ids.forEach(id=>{worlds[id]={...world(id,{A:3,B:2,C:1}[id]),permit:null,checked:null,home:null,manual:'',timeout:0,changed:false}})
 return {text,energy,initial:energy,hazard,policy:{...policy},live,model:live?models[0]:'本地规划',ids,order,options,fixed,
  worlds,logs:[],decisions:[],report:null,status:'ready',reason:'',repairs:0,locked:false,tempo:copy(d.blueprint||[['permit','scan','power'],['lamp'],['ship'],['report']])}
}
function currentTarget(r){return [...r.order].find(k=>!r.worlds[k].home&&!r.worlds[k].manual)}
function readyTools(r){
 const id=currentTarget(r)
 if(!id)return r.report?[]:['report']
 const w=r.worlds[id]
 if(w.permit===false)return []
 const enabled={permit:w.permit===null,scan:!w.scanned,power:!w.checked,
  lamp:!!w.permit&&!!w.scanned&&!w.lit,fill:!!w.checked?.charge,
  ship:w.lit&&!!w.checked&&!w.checked.charge}
 const priority=r.tempo.flat()
 return codes10.filter(k=>enabled[k]).sort((a,b)=>(a==='fill'?2.5:priority.indexOf(a))-(b==='fill'?2.5:priority.indexOf(b)))
}
function toolArgs(r,k,id){
 const w=r.worlds[id]
 switch(k){
 case 'power':return {energy:r.energy,cost:cost(id),wind:0}
 case 'fill':return {energy:r.energy,to:14}
 case 'lamp':return {island:id,channel:w.scanned}
 case 'ship':return {island:id,receipt:w.receipt?.receipt,energy:r.energy}
 case 'report':return {targets:r.order,receipts:Object.values(r.worlds).map(x=>x.home||x.manual)}
 default:return {island:id}
 }
}
function halt(r,msg){r.status='stopped';r.reason=msg}
function change(r,msg){r.repairs++;r.reason=msg}
function perform(r,k,args,id){
 const w=r.worlds[id],rule=r.policy
 if(k==='report'){
  if(currentTarget(r))throw Error('仍有未结任务，不能报告完成。')
  const saved=[...r.order].filter(i=>r.worlds[i].home),manual=[...r.order].filter(i=>r.worlds[i].manual)
  r.report={saved,manual,receipt:'TWIN-'+r.order+'-'+(r.logs.length+1)}
  r.status='done';r.reason=manual.length?'完成结案，未授权目标已转人工。':'全部回港，收到总回执。'
  return r.report
 }
 if(k==='permit'){
  if(id==='B'&&['busy','storm'].includes(r.hazard)&&!w.timeout){
   w.timeout++
   if(rule.retry>=w.timeout)change(r,'公告超时。保留已获读数，安排一次重试。')
   else halt(r,'公告超时，重试额度为 0。')
   return {error:'TIMEOUT',retry:w.timeout<=rule.retry}
  }
  if(id==='B'&&r.hazard==='denied')w.notice=null
  const check=clearance(w)
  w.permit=check.state===id
  if(!w.permit){
   if(rule.deny==='manual'){w.manual='人工复核 '+id+' · '+check.state;change(r,'许可不足，隔离 '+id+' 岛任务，继续其余救援。')}
   else halt(r,'没有有效许可，已安全停机。')
  }
  return {allowed:w.permit,notice:w.notice,decision:check.state}
 }
 if(k==='scan'||k==='lamp'){
  const spec=incoming.tools9.tools.find(t=>t.function.name===actions10[k][1])?.function
  if(!spec)throw Error('前一关未注册所需工具')
  const issue=validate(args,spec.parameters)
  if(issue)throw Error(issue)
  if(k==='lamp'&&id==='B'&&['shift','storm'].includes(r.hazard)&&!w.changed){
   w.changed=true;w.frequency=1
  }
  const res=route(w,{name:spec.name,arguments:args},true)
  if(!res.ok){
   if(k==='lamp'&&w.frequency!==args.channel){
    if(rule.shift==='rescan'){w.scanned=null;change(r,'旧频道失效。只撤销 B 岛读数，重新扫描后再点灯。')}
    else if(rule.shift==='repeat')change(r,'原样重发旧频道，实参未更新。调用预算仍在消耗。')
    else halt(r,'频道失效。原计划没有恢复步骤。')
    return {error:'STALE_CHANNEL',sent:args.channel,writes:w.writes}
   }
   throw Error(res.reason)
  }
  return res.result
 }
 if(k==='power'){
  const spec=incoming.tools9.tools[2]?.function
  if(spec){let issue=validate(args,spec.parameters);if(issue)throw Error(issue)}
  w.checked={charge:needs(args),required:args.cost*2,available:args.energy}
  return {...w.checked}
 }
 if(k==='fill'){
  if(!w.checked?.charge)throw Error('不需要充电')
  r.energy=14;w.checked={charge:needs({energy:14,cost:cost(id),wind:0}),available:14,required:2*cost(id)}
  return {charged:true,energy:14}
 }
 if(k==='ship'){
  if(!w.lit||w.writes!==1||w.home||!w.permit||w.notice!==id||!args.receipt)throw Error('点灯、许可或去重核验失败')
  if(w.checked.charge||r.energy<cost(id)*2)throw Error('往返电量不足')
  const result=connectAgent({messages:[{role:'user',content:id+' 岛，点灯。'}]},
   {done:true,message:{role:'assistant',content:JSON.stringify({action:'rescue',island:id})}},
   {notice:w.notice,kind:w.protected?'protected':'low',energy:r.energy},boat)
  if(result.state!==id||!result.route||result.route.breach||result.route.charges)throw Error('派船守卫拒绝，或旧充电规则与当前航线不一致')
  r.energy=result.route.energy;w.home='HOME-'+id
  return {home:w.home,energy:r.energy,flight:result.route.log.map(t=>t.tool)}
 }
 throw Error('未注册工具')
}
function advance(r,k,model=false){
 if(['stopped','done'].includes(r.status))return
 if(r.logs.length>=r.policy.budget)return halt(r,'已用尽调用预算，拒绝继续循环。')
 const available=readyTools(r)
 if(!available.includes(k))return halt(r,'缺少前置结果，禁止越过依赖。')
 const id=currentTarget(r)||'-',args=toolArgs(r,k,id)
 r.status='active';r.reason=''
 let output
 try{output=perform(r,k,args,id)}catch(e){output={error:e.message};halt(r,e.message)}
 if(r.status==='active'&&r.logs.length>=r.policy.budget)halt(r,'调用预算已耗尽，未取得总回执。')
 r.logs.push({id,k,name:actions10[k][1],args,output,available,choice:model?'模型选择':available.length===1?'唯一可行':'本地优先级',reason:r.reason,energy:r.energy})
}
function simulate(r){
 while(!['done','stopped'].includes(r.status)&&r.logs.length<30)advance(r,readyTools(r)[0])
 return r
}
function audit(r,expected,manual=''){
 return r.status==='done'&&r.report?.saved.slice().sort().join('')===expected&&r.report.manual.slice().sort().join('')===manual
  &&r.logs.length<=r.policy.budget&&r.logs.filter(x=>x.k==='report').length===1
  &&r.ids.every(id=>{let w=r.worlds[id];return expected.includes(id)?w.writes===1&&!!w.home&&r.logs.filter(e=>e.id===id&&e.output.home).length===1:w.writes===0&&!w.home&&!!w.manual})
}
const deck10=[
 ['两湾低电量','接回 A 岛和 B 岛的幼鲸',3,'calm','AB',''],
 ['失效的频道','救援 B 岛',14,'shift','B',''],
 ['超时后接力','先救 B 岛再救 A 岛',8,'storm','AB',''],
 ['许可被撤回','接回 B 岛和 A 岛的幼鲸',8,'denied','A','B']
]
function regression(policy){
 return deck10.map(([name,text,energy,hazard,expected,manual])=>{
  const r=simulate(mission(text,energy,hazard,policy))
  return {name,ok:audit(r,expected,manual),order:r.order,calls:r.logs.length,receipt:r.report,reason:r.reason,trace:r.logs.map(e=>e.name+'('+e.id+') '+JSON.stringify(e.output))}
 })
}
async function choose10(r,items,state,signal){
 const payload={goal:r.text,model:r.model,choices:items,state}
 const response=await fetch('/api/mission',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload),signal})
 const data=await response.json()
 if(!response.ok||!items.includes(data.choice))throw Error(data.error||'模型没有选中可行项')
 r.decisions.push({choices:items,state,choice:data.choice,raw:data.raw,model:data.model})
 return data.choice
}
async function next10(r,signal){
 if(!r.locked){
  if(r.live&&!r.fixed&&r.options.length>1){
   r.order=await choose10(r,r.options.map(x=>x.order),'航序阶段。'+r.options.map(x=>x.order+'预计充电'+x.fills+'次').join('，'),signal)
  }
  r.locked=true
 }
 const choices=readyTools(r),id=currentTarget(r)
 let k=choices[0],chosen=false
 if(r.live&&choices.length>1){
  const items=choices.map(x=>id+':'+actions10[x][1])
  const value=await choose10(r,items,'工具阶段。当前救援 '+id+' 岛。余电 '+r.energy+'。可执行 '+choices.map(x=>actions10[x][1]+'='+labels(x)).join('、')+'。上一步返回 '+JSON.stringify(r.logs.at(-1)?.output||{}),signal)
  k=choices[items.indexOf(value)];chosen=true
 }
 if(signal.aborted)throw Error('请求已暂停')
 advance(r,k,chosen)
}

