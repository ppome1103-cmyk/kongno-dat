import React from 'react';import {createRoot} from 'react-dom/client';import {flushSync} from 'react-dom';import {Player} from '@remotion/player';import {App} from './index';const ref=React.createRef<any>();
const mount=document.getElementById('mount')!;
flushSync(()=>createRoot(mount).render(<Player ref={ref} component={App} durationInFrames={840} compositionWidth={1080} compositionHeight={1920} fps={30} controls={false} style={{width:1080,height:1920}}/>));
(window as any).draw=(f:number)=>{flushSync(()=>ref.current.seekTo(f));return ref.current.getCurrentFrame()};(window as any).ready=true;
