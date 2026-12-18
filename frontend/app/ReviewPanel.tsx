"use client";
import { feedbackCopy } from "./feedbackCopy";
import { useLabels } from "./UiLanguage";
import {useEffect,useRef,useState,type ReactNode,type RefObject} from 'react';
import {isComposingKey} from './inputEvents';
import {revealSceneInViewport} from './sceneViewport';
export function ReviewPanel({open,onClose,label,children,disabled=false,returnFocusTo,title,progress,minimizeLabel}:{
 progress?:ReactNode;minimizeLabel?:string;
 title?:string;disabled?:boolean;open:boolean;onClose:()=>void;label:string;children:ReactNode;returnFocusTo?:RefObject<HTMLElement|null>;
}){
  const feedbackText = useLabels(feedbackCopy);
 const latest=useRef({open,onClose});latest.current={open,onClose};
 const marker=useRef<HTMLSpanElement>(null);const [stageVisible,setStageVisible]=useState(false);
 const [mobile,setMobile]=useState(false);const mode=useRef(mobile);mode.current=mobile;
 const dialog=useRef<HTMLDialogElement>(null);const composing=useRef(false);
 const resizeFocus=useRef<HTMLElement|null>(null);
 const preferredReturn=useRef<HTMLElement|null>(null);
 function dismiss(){preferredReturn.current=returnFocusTo?.current??null;onClose();}
 useEffect(()=>{const stage=marker.current?.closest<HTMLElement>('[data-workspace-stage]');const workspace=marker.current?.closest('[data-desktop-stage]');
  const update=()=>{const tourOpen=!!document.querySelector('.tour-layer[open]');if(tourOpen&&latest.current.open)latest.current.onClose();setStageVisible(!tourOpen&&(!stage||getComputedStyle(stage).display!=='none'))};update();
  const observer=new MutationObserver(update);if(workspace)observer.observe(workspace,{attributes:true,attributeFilter:['data-desktop-stage']});const dialogs=new MutationObserver(update);dialogs.observe(document.body,{childList:true,subtree:true,attributes:true,attributeFilter:['open']});return()=>{observer.disconnect();dialogs.disconnect()};},[]);
 useEffect(()=>{const media=matchMedia('(max-width:1000px)');const update=()=>setMobile(media.matches);update();media.addEventListener('change',update);return()=>media.removeEventListener('change',update)},[]);
 useEffect(()=>{
  const node=dialog.current;if(!node||!open||!stageVisible)return;
  const opener=document.activeElement;
  if(mobile)node.showModal();else node.open=true; // Non-modal desktop panel must not steal editor focus.
  if(resizeFocus.current?.isConnected&&resizeFocus.current.getClientRects().length)resizeFocus.current.focus({preventScroll:true});
  resizeFocus.current=null;
  return()=>{
   const switching=mode.current!==mobile;
   if(switching&&latest.current.open&&node.contains(document.activeElement))resizeFocus.current=document.activeElement as HTMLElement;
   const preferred=preferredReturn.current;
   preferredReturn.current=null;
   const readingPosition=window.scrollY;
   node.close();
   if(!switching&&(mobile||preferred)){
    const origin=preferred??opener;
    const mini=node.parentElement?.querySelector<HTMLButtonElement>('.scene-progress-mini[data-active=true]');
    // Native dialog close refocuses the original trigger, which can be several screens above the scene.
    if(mini && window.scrollY!==readingPosition)window.scrollTo({top:readingPosition,behavior:'instant'});
    const target=mini ?? (!node.closest('[inert]')&&origin instanceof HTMLElement&&origin!==document.body&&origin.isConnected&&origin.getClientRects().length&&!origin.closest('[inert]')?origin:document.getElementById('workspace-operation'));
    const afterClose=document.activeElement;
    requestAnimationFrame(()=>{
     if(document.activeElement!==afterClose||document.querySelector('dialog:modal')||!target?.isConnected||!target.getClientRects().length)return;
     if(preferred && !mini)revealSceneInViewport(target);
     target.focus({preventScroll:true});
    });
   }
  };
 },[mobile,open,stageVisible]);
 // Keep one host across breakpoints: reparenting a portal remounts uncontrolled draft state.
 return <><span hidden ref={marker}/>{!open&&progress}<dialog ref={dialog} className={mobile?'review-sheet':'review-side-panel'} aria-label={label}
  onCompositionStartCapture={()=>{composing.current=true}} onCompositionEndCapture={()=>{composing.current=false}}
  onKeyDownCapture={event=>{if(event.key==='Escape'&&(composing.current||isComposingKey(event))){event.preventDefault();event.stopPropagation()}}}
  onKeyDown={event=>{if(event.key==='Escape'&&!mobile&&!event.defaultPrevented){event.preventDefault();event.stopPropagation();dismiss()}}}
  onCancel={event=>{event.preventDefault();if(!composing.current)dismiss()}}>
  {title ? <div className="assistance-title">
    <h3>{title}</h3>
    <button type="button" className="secondary review-panel-close" aria-label={progress && disabled ? minimizeLabel : feedbackText("Đóng panel góp ý")} onClick={dismiss}>{progress && disabled ? "⌄" : "×"}</button>
  </div> : <button type="button" className="secondary review-panel-close" onClick={dismiss}>{feedbackText("Đóng panel góp ý")}</button>}
  {open&&progress}
  <div className="review-panel-body"><fieldset disabled={disabled} className="review-panel-fields">{children}</fieldset></div>
 </dialog></>;
}
