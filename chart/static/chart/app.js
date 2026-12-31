"use strict";
document.querySelectorAll("form[data-confirm]").forEach(form=>form.addEventListener("submit",e=>{if(!confirm(form.dataset.confirm))e.preventDefault()}));
const editor=document.querySelector("form[data-autosave]");
if(editor){
 const status=editor.querySelector("[data-save-state]"), rev=editor.elements.revision;
 let timer, dirty=false, inFlight=null, changed=0, leaving=false, blocked=false, pendingSubmission=false;
 const show=(message,error=false)=>{status.textContent=message;status.classList.toggle("error",error)};
 async function save(){
  if(inFlight||!dirty||blocked||leaving)return inFlight;
  const stamp=changed, data=new FormData(editor);data.set("action","save");
  show("Saving…");
  inFlight=(async()=>{
   try{
    const res=await fetch(editor.action,{method:"POST",body:data,headers:{"X-Chart-Autosave":"1"},credentials:"same-origin"});
    const result=await res.json();if(!res.ok){if(res.status===409)blocked=true;throw new Error(result.error||"Save failed");}
    rev.value=result.revision;dirty=stamp!==changed; show(dirty?"Unsaved changes":"Saved "+result.saved);
   }catch(e){show(e.message+" — changes not saved.",true);}
   finally{inFlight=null;if(dirty&&stamp!==changed&&!blocked&&!pendingSubmission){clearTimeout(timer);timer=setTimeout(save,700)}}
  })();
  return inFlight;
 }
 editor.addEventListener("input",()=>{dirty=true;changed++;show("Unsaved changes");clearTimeout(timer);timer=setTimeout(save,850)});
 editor.addEventListener("submit",async e=>{
  if(leaving)return;
  e.preventDefault();if(pendingSubmission)return;
  const submitter=e.submitter;
  if(submitter?.value==="sign"&&!confirm("Sign this record? A later change requires an addendum."))return;
  pendingSubmission=true;clearTimeout(timer);
  if(inFlight)await inFlight;
  if(blocked){pendingSubmission=false;show("Reload this record before saving; another tab changed it.",true);return;}
  // Native submit preserves current fields and latest server-confirmed revision.
  const action=document.createElement("input");action.type="hidden";action.name="action";action.value=submitter?.value||"save";editor.append(action);
  leaving=true;editor.submit();
 });
 window.addEventListener("beforeunload",e=>{if(!leaving&&(dirty||inFlight)){e.preventDefault();e.returnValue=""}});
}
