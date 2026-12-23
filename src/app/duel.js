/* ---------- tactical football duel: 11 v 11, against the computer or two players on one phone ----------
   Points are the energy for every move: passes cost more when long or through defenders, shots by power;
   the defending side spends points to press, close a passing lane or tackle. Out of points → answer questions to recharge. */
var FM=[[50,143],[13,122],[37,127],[63,127],[87,122],[14,100],[38,104],[62,104],[86,100],[37,82],[63,82]],LN=[0,1,1,1,1,2,2,2,2,3,3],DU=null,DQ=null;
function dSelf(tm){return DU.mode==="two"||tm===0}
function dXY(tm,k){var o=DU,b=FM[k],y=b[1],x=b[0];if(tm===o.has&&k)y-=[0,8,22,34][LN[o.car]]+(k===o.car?o.dr:0);
 if(tm!==o.has&&o.prk.indexOf(k)>=0){var c=dXY(o.has,o.car),m=tm?[100-x,150-y]:[x,y];return[m[0]+(c[0]-m[0])*.55,m[1]+(c[1]-m[1])*.55]}
 return tm?[100-x,150-y]:[x,y]}
function dGoal(tm){var c=dXY(tm,DU.car);return Math.hypot(c[0]-50,c[1]-(tm?150:0))}
function dNear(p,r){var n=[];for(var k=0;k<11;k++){var q=dXY(1-DU.has,k),d=Math.hypot(q[0]-p[0],q[1]-p[1]);if(d<r)n.push([d,k])}return n.sort(function(a,b){return a[0]-b[0]})}
function dLane(a,b){var n=[],dx=b[0]-a[0],dy=b[1]-a[1],L=dx*dx+dy*dy||1;for(var k=0;k<11;k++){var q=dXY(1-DU.has,k),u=Math.max(0,Math.min(1,((q[0]-a[0])*dx+(q[1]-a[1])*dy)/L)),d=Math.hypot(a[0]+u*dx-q[0],a[1]+u*dy-q[1]);if(d<8&&u>.1)n.push([d,k])}return n.sort(function(x,y){return x[0]-y[0]})}
function dPassCost(k){var o=DU,a=dXY(o.has,o.car),b=dXY(o.has,k),d=Math.hypot(b[0]-a[0],b[1]-a[1]),r=dLane(a,b).length;return{c:1+Math.floor(d/40)+(r?1:0),d:d,r:r}}
function dLog(s){DU.log.unshift(s);DU.log=DU.log.slice(0,3)}
function dName(tm){return DU.mode==="two"?t(tm?"dP2":"dP1"):t(tm?"dCpu":"dYou")}
function duelStart(mode){var g=S.grade;Engine.load(g).then(function(){if(g!==S.grade)return;
 DU={mode:mode,sc:[0,0],en:[15,15],has:0,car:6,dr:0,r:1,R:20,ph:"def",pr:0,prk:[],blk:-1,beat:0,pick:0,log:[],xp:0,ok:0,end:false,g:g};
 dLog("⚽ "+t("dKick",{n:dName(0)}));screen("duel");dBuild();dDraw();dNext()})}
function dBuild(){var o='<rect x="0" y="0" width="100" height="150" rx="3" class="pf"/>';for(var i=0;i<10;i+=2)o+='<rect x="0" y="'+i*15+'" width="100" height="15" class="ps"/>';
 o+='<g class="pl"><rect x="2" y="2" width="96" height="146" rx="2"/><line x1="2" y1="75" x2="98" y2="75"/><circle cx="50" cy="75" r="11"/><rect x="26" y="2" width="48" height="19"/><rect x="26" y="129" width="48" height="19"/></g><rect x="40" y="0" width="20" height="2.4" class="gl"/><rect x="40" y="147.6" width="20" height="2.4" class="gl"/>';
 for(var tm=0;tm<2;tm++)for(var k=0;k<11;k++)o+='<g class="pp t'+tm+'" id="p'+tm+k+'" data-act="dTap" data-tm="'+tm+'" data-k="'+k+'"><circle r="3.6"/><text y="1.3">'+(k+1)+'</text><text class="cs" y="-5.2"></text></g>';
 $("#dPitch").innerHTML=o+'<g id="dBall"><circle r="1.7"/></g>'}
function dDraw(){var o=DU,me=o.ph==="att"?o.has:1-o.has,mine=dSelf(me)&&!o.end&&!DQ,tgt=o.ph==="att"&&mine,blk=o.pick&&mine;
 for(var tm=0;tm<2;tm++)for(var k=0;k<11;k++){var g=$("#p"+tm+k),p=dXY(tm,k),cs="",cls="pp t"+tm;g.style.transform="translate("+p[0].toFixed(1)+"px,"+p[1].toFixed(1)+"px)";
  if(tm===o.has&&k===o.car)cls+=" car";if(tm===o.has&&k===o.blk)cls+=" mk";if(tm!==o.has&&o.prk.indexOf(k)>=0)cls+=" pr";
  if(tgt&&tm===o.has&&k!==o.car){var pc=dPassCost(k);cs=num(pc.c);cls+=" tg"+(pc.c>o.en[me]?" no":"")}if(blk&&tm===o.has&&k!==o.car){cls+=" tg";cs="✋"}
  g.setAttribute("class",cls);g.lastChild.textContent=cs}
 var b=dXY(o.has,o.car);$("#dBall").style.transform="translate("+(b[0]+2.2).toFixed(1)+"px,"+(b[1]-2.2).toFixed(1)+"px)";
 $("#dScore").textContent=num(o.sc[0])+" – "+num(o.sc[1]);$("#dRound").textContent=t("dRound",{r:num(Math.min(o.r,o.R)),n:num(o.R)});
 [0,1].forEach(function(tm){var s=$("#dS"+tm);s.querySelector("b").textContent=dName(tm);s.querySelector(".en").textContent="⚡"+num(o.en[tm]);s.classList.toggle("on",me===tm&&!o.end);s.classList.toggle("atk",o.has===tm)});
 $("#dLog").textContent=o.log.join("  ·  ");var A=$("#dActs");A.textContent="";var who=dName(me);
 if(o.end){$("#dMsg").textContent=t("dEnd");return}
 if(!mine){$("#dMsg").textContent=t("dWait",{n:who});return}
 var bt=function(lb,act,cost,data){var x=el("button","btn"+(act==="dCharge"?" ghost":""),lb+(cost!=null?" ("+num(cost)+")":""));x.dataset.act=act;Object.keys(data||{}).forEach(function(k){x.dataset[k]=data[k]});if(cost!=null&&cost>o.en[me])x.disabled=true;A.appendChild(x)};
 if(o.pick){$("#dMsg").textContent=t("dPickBlk",{n:who});bt(t("cancel"),"dDef",null,{d:"unpick"});return}
 if(o.ph==="att"){$("#dMsg").textContent=t("dAtt",{n:who,d:num(Math.round(dGoal(o.has)))});bt("🏃 "+t("dDrib"),"dDrib",1);bt("🥅 "+t("dShot"),"dShot",2,{p:0});bt("💥 "+t("dShotS"),"dShot",4,{p:1})}
 else{$("#dMsg").textContent=t("dDefM",{n:who});bt("🛡 "+t("dPress"),"dDef",2,{d:"press"});bt("🚧 "+t("dBlock"),"dDef",2,{d:"block"});bt("🦶 "+t("dTackle"),"dDef",3,{d:"tackle"});bt("⏸ "+t("dHold"),"dDef",0,{d:"hold"})}
 if(o.en[me]<26)bt("⚡ "+t("dCharge"),"dCharge")}
function dActor(){return DU.ph==="att"?DU.has:1-DU.has}
function dNext(){var o=DU;if(o.end)return;dDraw();var me=dActor();
 if(!dSelf(me)){setTimeout(function(){if(DU===o&&!o.end&&!$("#duel").hidden)dCpu()},reduced?60:750);return}
 if(o.ph==="att"&&o.en[me]<1)dCharge()}
function dTurnover(k){var o=DU;o.has=1-o.has;o.car=k;o.dr=0}
function dRoundEnd(){var o=DU;o.r++;o.ph="def";o.pr=0;o.prk=[];o.blk=-1;o.beat=0;o.pick=0;
 if(o.r>o.R||o.sc[0]>=3||o.sc[1]>=3){dFinish();return}dNext()}
function dDef(d,k){var o=DU,me=1-o.has;if(o.ph!=="def"||o.end)return;if(d==="unpick"){o.pick=0;dDraw();return}
 if(d==="block"&&k==null){if(o.en[me]<2)return;o.pick=1;dDraw();return}
 var cost={press:2,block:2,tackle:3,hold:0}[d];if(cost==null||o.en[me]<cost)return;o.en[me]-=cost;o.pick=0;SFX.play("tap");
 if(d==="press"){o.pr=1;o.prk=dNear(dXY(o.has,o.car),999).slice(0,2).map(function(x){return x[1]});dLog("🛡 "+t("dLogPress",{n:dName(me)}))}
 if(d==="block"){o.blk=k;dLog("🚧 "+t("dLogBlock",{n:dName(me),k:num(k+1)}))}
 if(d==="hold")dLog("⏸ "+t("dLogHold",{n:dName(me)}));
 if(d==="tackle"){var c=dXY(o.has,o.car),nr=dNear(c,14),p=.22+.12*Math.min(3,nr.length)+(o.pr?.1:0);
  if(Math.random()<p){dTurnover(nr.length?nr[0][1]:5);dLog("🦶 "+t("dLogTackle",{n:dName(me)}));SFX.play("correct");dRoundEnd();return}
  o.beat=1;dLog("💨 "+t("dLogMiss",{n:dName(me)}))}
 o.ph="att";dNext()}
function dPass(k){var o=DU,me=o.has;if(o.ph!=="att"||o.end||k===o.car)return;var pc=dPassCost(k);if(o.en[me]<pc.c)return;o.en[me]-=pc.c;
 var p=k===o.blk?.15:.95-.12*pc.r-pc.d*.002-(o.pr?.15:0)+(o.beat?.05:0),a=dXY(me,o.car),b=dXY(me,k);
 if(Math.random()<p){o.car=k;o.dr=0;dLog("➡️ "+t("dLogPass",{n:dName(me),k:num(k+1)}));SFX.play("tap")}
 else{var ln=dLane(a,b),j=ln.length?ln[0][1]:dNear(b,999)[0][1];dTurnover(j);dLog("✋ "+t("dLogInt",{n:dName(1-me)}));SFX.play("wrong")}dRoundEnd()}
function dDrib(){var o=DU,me=o.has;if(o.ph!=="att"||o.end||o.en[me]<1)return;o.en[me]--;var c=dXY(me,o.car),p=.82-.1*dNear(c,10).length-(o.pr?.2:0)+(o.beat?.1:0);
 if(Math.random()<p){o.dr=Math.min(44,o.dr+13);dLog("🏃 "+t("dLogDrib",{n:dName(me)}))}else{dTurnover(dNear(c,999)[0][1]);dLog("✋ "+t("dLogLost",{n:dName(me)}));SFX.play("wrong")}dRoundEnd()}
function dShot(strong){var o=DU,me=o.has,cost=strong?4:2;if(o.ph!=="att"||o.end||o.en[me]<cost)return;o.en[me]-=cost;var d=dGoal(me),p=(d<20?.6:d<35?.42:d<55?.22:.07)+(strong?.13:0)-(o.pr?.1:0)+(o.beat?.06:0);
 if(Math.random()<p){o.sc[me]++;dLog("⚽ "+t("dLogGoal",{n:dName(me),a:num(o.sc[0]),b:num(o.sc[1])}));SFX.play("streak");SFX.vibrate(40);o.has=1-me;o.car=6;o.dr=0}
 else{dTurnover(0);dLog("🧤 "+t("dLogSave",{n:dName(1-me)}));SFX.play("wrong")}dRoundEnd()}
function dCpu(){var o=DU,me=dActor();if(o.ph==="def"){var gd=dGoal(o.has),r=Math.random();
  if(o.en[me]>=3&&gd<48&&r<.55)return dDef("tackle");if(o.en[me]>=2&&r<.5)return dDef("press");
  if(o.en[me]>=2&&r<.75){var best=-1,bv=-1e9;for(var k=1;k<11;k++)if(k!==o.car){var v=-dXY(o.has,k)[1]*(o.has?-1:1);if(v>bv){bv=v;best=k}}return dDef("block",best)}
  if(o.en[me]<2&&o.en[me]<o.en[1-me])return dCpuCharge(function(){dDef("hold")});return dDef("hold")}
 if(o.en[me]<1)return dCpuCharge(dCpu);var g=dGoal(me);if(g<34&&o.en[me]>=2)return dShot(o.en[me]>=8&&g>16?1:0);
 var bk=-1,bs=-1e9,cy=dXY(me,o.car)[1];for(var j=0;j<11;j++)if(j!==o.car){var pc=dPassCost(j);if(pc.c>o.en[me])continue;var gain=(dXY(me,j)[1]-cy)*(me?1:-1),sc=gain-pc.r*14-pc.c*3-(j===o.blk?99:0);if(sc>bs){bs=sc;bk=j}}
 if(bk>=0&&bs>4)return dPass(bk);if(o.en[me]>=1&&g>30)return dDrib();if(bk>=0)return dPass(bk);dDrib()}
function dCpuCharge(then){var o=DU,me=dActor(),n=0;for(var i=0;i<3;i++)if(Math.random()<.65)n++;o.en[me]=Math.min(30,o.en[me]+4*n);dLog("⚡ "+t("dLogCharge",{n:dName(me),p:num(4*n)}));dDraw();setTimeout(function(){if(DU===o&&!o.end)then()},reduced?60:700)}
/* recharge: three quick questions of this student's own grade, +4 energy for each right answer; 7 seconds each (time runs out = a wrong answer) */
var DQT=7000;
function dCharge(){var o=DU;if(!o||o.end||DQ)return;var me=dActor();if(!dSelf(me))return;
 var pool=Engine.poolFor(o.g).filter(function(q){var s=split(q.q);return s[0].length<=70&&s[1].length<=80&&q.o.every(function(x){return String(x).length<=40})});
 DQ={tm:me,qs:shuf(pool).slice(0,3),i:0,got:0};dDraw();dQ()}
function dQ(){var b=$("#dQ"),q=DQ.qs[DQ.i];if(!q||q.g!==S.grade){dQEnd();return}b.textContent="";b.hidden=false;var s=split(q.q);
 b.appendChild(el("small","muted",t("dQHead",{n:dName(DQ.tm),i:num(DQ.i+1)})));b.appendChild(el("p","prompt",s[0]));if(s[1]){var st=rich(el("p","stem"),s[1]);st.lang="ar";st.dir="rtl";b.appendChild(st)}
 var os=el("div","opts");q.o.forEach(function(x,i){var o=el("button","opt glass"+(isAr(x)?" ar":""));o.dataset.act="dAns";o.dataset.i=i;o.appendChild(el("span","k",LET[LANG][i]));o.appendChild(el("span","tx",x));os.appendChild(o)});b.appendChild(os);
 var tb=el("div","dqt"),ti=el("i"),tn=el("b",null,"⏱ "+num(DQT/1000));tb.appendChild(ti);tb.appendChild(tn);b.insertBefore(tb,b.children[1]);
 var last=Date.now(),id=0;DQ.dl=last+DQT;DQ.tk=id=setInterval(function(){var now=Date.now();if(!DQ||DQ.tk!==id||$("#duel").hidden){clearInterval(id);return}
  if(document.hidden||!$("#dlg").hidden)DQ.dl+=now-last;last=now;if(DQ.wait)return;var left=DQ.dl-now;tn.textContent="⏱ "+num(Math.max(0,Math.ceil(left/1000)));ti.style.transform="scaleX("+Math.max(0,left/DQT).toFixed(3)+")";tb.classList.toggle("lo",left<3500);
  if(left<=0){clearInterval(id);toast("⏱ "+t("dTimeUp"));dAns(-1)}},100)}
function dAns(i){if(!DQ||DQ.wait)return;clearInterval(DQ.tk);var q=DQ.qs[DQ.i],ok=i===q.a,p=gp(q.g),x=p[q.id]||[0,0],w=gw(q.g),k=w.indexOf(q.id);x[ok?0:1]++;p[q.id]=x;if(ok){if(k>=0)w.splice(k,1)}else if(k<0)w.push(q.id);
 DQ.wait=1;if(ok){DQ.got++;DU.ok++;DU.xp+=5}document.querySelectorAll("#dQ .opt").forEach(function(b,j){b.disabled=true;if(j===q.a)b.classList.add("ok");else if(j===i)b.classList.add("bad")});
 SFX.play(ok?"correct":"wrong");save();setTimeout(function(){if(!DQ)return;DQ.wait=0;DQ.i++;if(DQ.i>=DQ.qs.length)dQEnd();else dQ()},ok?650:1300)}
function dQEnd(){var o=DU,d=DQ;if(d)clearInterval(d.tk);DQ=null;$("#dQ").hidden=true;if(!o)return;o.en[d.tm]=Math.min(30,o.en[d.tm]+4*d.got);dLog("⚡ "+t("dLogCharge",{n:dName(d.tm),p:num(4*d.got)}));dNext()}
function dFinish(){var o=DU;o.end=true;var w=o.sc[0]>o.sc[1]?0:o.sc[1]>o.sc[0]?1:-1,bonus=o.mode==="cpu"?(w===0?20:w<0?5:0):0,xp=o.xp+bonus;
 if(o.mode==="cpu"){var R=S.duel=S.duel||{w:0,d:0,l:0};R[w===0?"w":w<0?"d":"l"]++}
 if(xp){var tk=dayKey(Date.now());S.xp=(S.xp||0)+xp;S.day=S.day||{};S.day[tk]=(S.day[tk]||0)+xp}if(o.ok)S.mbxD=Date.now();save();dDraw();SFX.play(w===0||o.mode==="two"?"streak":"end");
 var msg=(w<0?t("dDraw"):t("dWin",{n:dName(w)}))+" "+num(o.sc[0])+" – "+num(o.sc[1])+" · "+t("dXp",{x:num(xp),q:num(o.ok)});
 dialog(t("dFull"),msg,[{label:t("dAgain"),val:1,primary:true},{label:t("home"),val:0}]).then(function(v){if(v)duelStart(o.mode);else{DU=null;showMain()}})}
function duelMenu(){dialog("⚽ "+t("duel"),t("duelRules"),[{label:"🤖 "+t("dVsCpu"),val:"cpu",primary:true},{label:"👥 "+t("dTwo"),val:"two"},{label:t("cancel"),val:0}]).then(function(v){if(v)duelStart(v)})}
function duelQuit(){dialog(t("quitQ"),t("dQuitMsg"),[{label:t("yesQuit"),val:1,primary:true},{label:t("stay"),val:0}]).then(function(v){if(v){if(DQ)clearInterval(DQ.tk);DU=null;DQ=null;$("#dQ").hidden=true;showMain()}})}
