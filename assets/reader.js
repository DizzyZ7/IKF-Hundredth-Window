"use strict";
const $=id=>document.getElementById(id);
let font=20,theme="night";
try{font=Math.max(17,Math.min(27,Number(localStorage.getItem("ikf-reader-font"))||20));theme=localStorage.getItem("ikf-reader-theme")==="light"?"light":"night";}catch{}
function prefs(){
 document.documentElement.style.setProperty("--font-size",font+"px");
 document.body.dataset.theme=theme;
 $("theme-toggle").textContent=theme==="night"?"Светлая страница":"Темная страница";
 $("theme-toggle").setAttribute("aria-pressed",String(theme==="light"));
}
$("font-down").addEventListener("click",()=>{font=Math.max(17,font-1);try{localStorage.setItem("ikf-reader-font",String(font));}catch{}prefs()});
$("font-up").addEventListener("click",()=>{font=Math.min(27,font+1);try{localStorage.setItem("ikf-reader-font",String(font));}catch{}prefs()});
$("theme-toggle").addEventListener("click",()=>{theme=theme==="night"?"light":"night";try{localStorage.setItem("ikf-reader-theme",theme);}catch{}prefs()});
function progress(){const total=document.documentElement.scrollHeight-window.innerHeight;$("reading-progress").style.width=(total>0?Math.max(0,Math.min(100,window.scrollY/total*100)):0)+"%";}
window.addEventListener("scroll",progress,{passive:true});window.addEventListener("resize",progress,{passive:true});
prefs();
progress();
