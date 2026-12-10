import React from 'react';import sim from './simulation.json';import {AbsoluteFill,Composition,registerRoot,useCurrentFrame,useVideoConfig,spring} from 'remotion';
const kr='"Noto Sans CJK KR",sans-serif',num='"DejaVu Sans Mono",monospace',ink='#39344c',vio='#705ba3',salmon='#cf6a58',gray='#777081';
const s:[[number,string,string,string,string,string],...[number,string,string,string,string,string][]]=[
[0,'23명이 모이면','생일이 겹칠까?','23명','생일 문제','사람 한 명을 점 하나로 그렸어.'],
[2.5,'나와 생일이','같은 사람은?','나 1명','질문 A','주황색 점을 나라고 해 보자.'],
[4.9,'내가 비교할','상대는 22명.','22쌍','비교 대상','나머지끼리 생일이 같아도 여기서는 제외.'],
[7.2,'나와 겹칠 확률','고작 5.86%.','5.86%','질문 A의 답','나와 22명 모두 달라야 할 확률의 반대.'],
[8.5,'그런데 질문을','조금만 바꾸면?','아무 2명','질문 B','이번에는 나를 포함하지 않아도 돼.'],
[11.0,'옆 사람끼리도','비교해 보자.','22 + 21 + …','비교할 쌍','두 사람을 잇는 선 하나가 한 쌍이야.'],
[13.4,'23명 사이에는','253쌍이 있다.','253쌍','23 × 22 ÷ 2','같은 두 사람을 두 번 세지 않아.'],
[16.0,'모두 생일이 다른','경우부터 센다.','모두 다름','반대로 계산','253번 독립적으로 추첨하는 건 아니야.'],
[18.4,'한 명씩 늘면','남은 날짜가 준다.','364 / 365','둘째가 다를 확률','첫째는 아무 날이어도 된다.'],
[19.6,'셋째가 고를','남은 날짜는?','363 / 365','셋째가 다를 확률','앞의 둘과 모두 다른 날이어야 해.'],
[20.8,'스물셋째까지','계속 곱하면','… × 343/365','마지막 순서','각자가 앞사람 전부와 달라야 해.'],
[22.0,'모두 다를 확률','49.27%.','49.27%','서로 다른 생일','이제 나머지 경우를 보면 된다.'],
[23.4,'한 쌍 이상 겹칠 확률','50.73%.','50.73%','질문 B의 답','100%에서 모두 다를 확률을 빼면 돼.'],
[24.8,'같은 23명,','서로 다른 질문.','5.86%  /  50.73%','나와 겹침      /      아무 둘이 겹침','어느 두 사람을 세느냐가 달랐다.'],
[26.3,'365일이 똑같이','가능하다면.','5.86%  /  50.73%','나와 겹침      /      아무 둘이 겹침','각자의 생일은 독립, 윤일은 제외했어.']
];const xy=(x:number,y:number):React.CSSProperties=>({position:'absolute',left:x,top:y});
function Scene(){const f=useCurrentFrame(),{fps}=useVideoConfig(),t=f/fps;const ix=s.findLastIndex(r=>r[0]<=t),z=s[ix],dt=t-z[0],p=spring({frame:dt*fps,fps,config:{damping:21,stiffness:190,mass:.58}}),pairCount=(()=>{const n=Math.min(1,Math.max(0,(t-9.1)/5.55)),b=n*n*(3-2*n)*23;return Array.from({length:22},(_,i)=>b>=i+1?22-i:0).reduce((a,b)=>a+b,0)})();return <AbsoluteFill style={{background:'transparent',fontFamily:kr,color:ink}}>
{t>=4.6&&t<8.5&&(()=>{const n=1+Math.floor((t-4.6)*5.8)%22;const angle=Math.PI/2-2*Math.PI*n/23;const x=492+272.4*Math.cos(angle),y=950.4-217.2*Math.sin(angle);return <svg viewBox="0 0 1080 1920" style={{position:'absolute',inset:0,width:1080,height:1920}}><line x1="492" y1="733.2" x2={x} y2={y} stroke="#b84d39" strokeWidth="6" opacity=".87"/><circle cx={x} cy={y} r="18" fill="none" stroke="#af4f3c" strokeWidth="4"/></svg>})()}
{t>=13.43&&t<15.90&&(()=>{const z=t-13.43,n=1+Math.floor(z/.76)*4,frac=(z/.76)%1;const at=(i:number)=>[492+272.4*Math.cos(Math.PI/2-2*Math.PI*i/23),950.4-217.2*Math.sin(Math.PI/2-2*Math.PI*i/23)];const [ax,ay]=at(n),[bx,by]=at(n+9);return <svg viewBox="0 0 1080 1920" style={{position:'absolute',inset:0,width:1080,height:1920}}><line x1={ax} y1={ay} x2={bx} y2={by} stroke="#f2eee9" strokeWidth="15"/><line x1={ax} y1={ay} x2={bx} y2={by} stroke="#c45a43" strokeWidth="8"/><circle cx={ax} cy={ay} r="16" fill="#cc6350" stroke="#f2eee9" strokeWidth="4"/><circle cx={bx} cy={by} r="16" fill="#cc6350" stroke="#f2eee9" strokeWidth="4"/><circle cx={ax+(bx-ax)*frac} cy={ay+(by-ay)*frac} r="14" fill="#f5c665" stroke="#794332" strokeWidth="4"/></svg>})()}
{t>=16.95&&t<22.0&&(()=>{const n=Math.floor((t-16.95)*4.5)%23;const x=492+120*(-2.24+(n%8)*.632),y=950.4-120*(1.12-Math.floor(n/8)*.88);return <svg viewBox="0 0 1080 1920" style={{position:'absolute',inset:0,width:1080,height:1920}}><rect x={x-24} y={y-24} width="48" height="48" rx="12" fill="#dfa99c" fillOpacity=".35" stroke="#ae5949" strokeWidth="4"/></svg>})()}
<div style={{...xy(0,0),width:24,height:1920,background:vio}}/><div style={{...xy(77,144),fontFamily:num,letterSpacing:4,color:gray,fontSize:22}}>PROBABILITY　/　Nº 04</div><div style={{...xy(113,273),fontWeight:700,fontSize:29,color:vio,letterSpacing:3}}>확률 노트　·　{t<8.5?'질문 ①':'질문 ②'}</div>
<div key={ix} style={{...xy(108,341),lineHeight:1.13,letterSpacing:-5,fontSize:z[1].length>11?68:74,fontWeight:900,transform:'translateX('+((ix===0?0:1-p)*27)+'px)'}}>{z[1]}<br/>{z[2]}</div>
<div style={{...xy(112,563),width:713,height:2,background:'#bfb1d1'}}/><div style={{...xy(116,595),fontSize:30,color:gray,fontWeight:700,letterSpacing:2}}>{z[4]}</div><div style={{...xy(112,629),fontFamily:num,fontWeight:900,fontSize:ix>=13?57:z[3].length>10?50:66,letterSpacing:-3,color:ix===3||ix>=12?salmon:vio}}>{z[3]}</div>
<div style={{...xy(118,1192),fontSize:31,fontWeight:800,color:ink,letterSpacing:-1.4}}>{z[5]}</div>
{ix===0&&<div style={{...xy(369,809),width:250,textAlign:'center',fontSize:99,fontWeight:900,color:vio,opacity:.33+.36*Math.abs(Math.sin(t*1.7)),fontFamily:num}}>23</div>}
{t>=23.4&&t<26.3&&<div style={{...xy(236,1072),color:'#913f34',background:'#f8eee8',border:'2px solid #db9f8b',padding:'5px 14px',fontSize:27,fontWeight:900}}>한 반 예시   ·   5번과 14번, 둘 다 8월 30일</div>}
{t>=26.3&&<div style={{...xy(267,861),width:432,textAlign:'center',background:'#f2eee9f2',padding:'9px',border:'2px solid #ac9db9',fontSize:29,fontWeight:900,color:vio}}>1,000반 모의실험<br/><strong style={{fontSize:53}}>겹친 반 {sim.matching_groups}개</strong></div>}
{ix>=4&&ix<7&&<div style={{...xy(611,1116),padding:'4px 15px',background:'#ece4f2',color:vio,fontFamily:num,fontSize:31,fontWeight:900}}>{pairCount} / 253</div>}
{ix===3&&<div style={{...xy(158,1112),fontFamily:num,fontSize:29,color:ink}}>1 − (364/365)²²</div>}{ix===11&&<div style={{...xy(124,1112),fontFamily:num,fontSize:26,color:ink}}>1 × 364/365 × … × 343/365</div>}
<div style={{...xy(122,1360),width:670,height:7,background:'#e1d9e1'}}><div style={{width:((t+1)/29*100)+'%',height:'100%',background:vio}}/></div><div style={{...xy(122,1390),fontSize:20,fontFamily:num,color:'#8a8292'}}>BIRTHDAY PARADOX　 /　 365DAY MODEL</div>
</AbsoluteFill>}
export {Scene};registerRoot(()=> <Composition id="Birthday04" component={Scene} durationInFrames={840} fps={30} width={1080} height={1920}/>);
