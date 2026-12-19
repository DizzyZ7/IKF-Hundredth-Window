"use strict";
document.getElementById("print-button").addEventListener("click",()=>window.print());
const root=document.getElementById("print-stories");
function make(tag,cls,txt){const e=document.createElement(tag);if(cls)e.className=cls;if(txt!==undefined)e.textContent=txt;return e;}
async function loadAuthors(){
 try{
  const response=await fetch("./data/stories.json?v=20261219-1131",{cache:"no-store"});
  if(!response.ok)throw Error("unavailable");
  const data=await response.json();
  if(!Array.isArray(data)||data.length===0)return;
  const entries=data.filter(s=>s&&typeof s.name==="string"&&typeof s.title==="string"&&typeof s.author==="string");
  if(!entries.length)return;
  root.replaceChildren();
  for(const s of entries){
   const article=make("article"),num=make("span","story-number",Number.isInteger(s.window)?String(s.window).padStart(2,"0"):"—"),info=make("div");
   info.append(make("h3","",s.name),make("small","",(s.author?s.author+" · ":"")+(Number.isInteger(s.window)?"квартира №"+s.window:"Люсхольм")),make("p","",s.title+". "+(s.description||"")));
   if(!s.author&&s.authorUrl){const a=make("a","","Профиль автора на Фикбуке ↗");a.href=s.authorUrl;a.target="_blank";a.rel="noopener noreferrer";info.append(a);}
   article.append(num,info);root.append(article);
  }
 }catch{/* Keep the initial character profile for offline use. */}
}
loadAuthors();
