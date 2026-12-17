"use strict";
const actions=document.querySelector(".standalone-profile .profile-actions");
if(actions){
 const share=document.createElement("button");
 share.type="button";
 share.className="cta cta-quiet";
 share.textContent="Поделиться досье";
 const feedback=document.createElement("p");
 feedback.className="share-feedback";
 feedback.setAttribute("role","status");
 share.addEventListener("click",async()=>{
   const url=new URL(location.pathname+"#profile-view",location.href).href;
   try{
     await navigator.clipboard.writeText(url);
     feedback.textContent="Ссылка на досье скопирована.";
   }catch{
     feedback.textContent=url;
   }
 });
 actions.append(share);
 actions.after(feedback);
}
