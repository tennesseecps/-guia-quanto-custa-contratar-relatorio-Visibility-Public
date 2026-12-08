"use strict";
const filters=document.querySelector(".filters"),status=document.getElementById("filter-status");
const changes=[...document.querySelectorAll(".change")];
function filter(group){changes.forEach(c=>{c.hidden=group!=="all"&&c.dataset.group!==group});filters.querySelectorAll("button").forEach(b=>b.setAttribute("aria-pressed",String(b.dataset.group===group)));status.textContent=changes.filter(c=>!c.hidden).length+" intervenções exibidas";}
filters.hidden=false;filters.addEventListener("click",e=>{const b=e.target.closest("button[data-group]");if(b)filter(b.dataset.group)});
document.querySelectorAll("[data-group-link]").forEach(a=>a.addEventListener("click",()=>filter(a.dataset.groupLink)));
document.querySelectorAll('.side a[href^="#etapa-"]').forEach(a=>a.addEventListener("click",()=>filter("all")));
document.querySelectorAll(".view-switch").forEach(group=>group.addEventListener("click",e=>{const b=e.target.closest("button[data-view]");if(!b)return;group.querySelectorAll("button").forEach(x=>x.setAttribute("aria-pressed",String(x===b)));group.closest(".visual").querySelector(".comparison").dataset.mode=b.dataset.view}));
document.querySelectorAll("[data-shot]").forEach(img=>{const figure=img.closest("figure"),link=img.closest("a"),label=figure.querySelector(".shot-status");img.addEventListener("load",()=>{link.hidden=false;label.hidden=true});img.addEventListener("error",()=>{link.hidden=true;label.hidden=false;label.textContent="Captura indisponível nesta execução. Consulte os links e a evidência técnica."});img.src=img.dataset.shot});
const printButton=document.getElementById("print");printButton.hidden=false;printButton.addEventListener("click",()=>window.print());
