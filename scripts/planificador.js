// Ayudas para la vista "Ideas para palabras clave" del Planificador (solo consulta).
// Pegar en la página con una consulta ya abierta (Colombia, español, Google, todo el histórico).
// Uso por lote i:  await __A(i)  -> esperar y repintar (captura) dos veces ->  await __B(i)
// window.__L = contenido de config/lotes.json ; window.__cur = primera keyword de la consulta visible.
window.__sl=ms=>new Promise(r=>setTimeout(r,ms));
window.__S={done:[]};
window.__chips=()=>[...document.querySelectorAll('material-chip.keyword')].filter(c=>c.offsetParent);
window.__txt=()=>[...document.querySelectorAll('div.inline')].filter(x=>x.offsetParent).map(x=>x.innerText.trim());
window.__ed=()=>!__txt().length; // editor abierto = no existe la caja colapsada
window.__sig=()=>[...document.querySelectorAll('.particle-table-row')].slice(0,6).map(r=>r.innerText).join('|').slice(0,300);
window.__open=async()=>{if(__ed())return true;const e=[...document.querySelectorAll('div.inline')].filter(x=>x.offsetParent&&(x.innerText||'').startsWith(__cur)).pop();if(!e)return false;e.click();for(let t=0;t<8&&!__ed();t++)await __sl(400);return __ed();};
window.__fill=async kws=>{for(let g=0;g<30&&__chips().length;g++){__chips()[0].querySelector('.delete-button').click();await __sl(120);}const set=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set;for(const k of kws){const j=[...document.querySelectorAll('input.search-input')].find(x=>x.offsetParent);j.focus();set.call(j,k);j.dispatchEvent(new Event('input',{bubbles:true}));await __sl(80);for(const t of['keydown','keypress','keyup'])j.dispatchEvent(new KeyboardEvent(t,{key:'Enter',code:'Enter',keyCode:13,which:13,charCode:t=='keypress'?13:0,bubbles:true}));await __sl(120);}return __chips().map(c=>c.innerText.trim());};
window.__dl=async()=>{document.querySelector('material-menu.download-menu material-button.trigger-button').click();await __sl(900);const it=[...document.querySelectorAll('material-select-item,[role=menuitem]')].find(e=>e.offsetParent&&(e.innerText||'').trim()=='.csv');if(!it)return 'sin opción csv';it.click();return 'ok';};
window.__A=async i=>{const k=__L[i];if(!await __open())throw new Error('no abre '+i);const f=await __fill(k);if(f.length!=k.length||f.some(x=>/no válid/i.test(x)))throw new Error('chips '+i+JSON.stringify(f));window.__old=__sig();[...document.querySelectorAll('material-button.submit-button')].find(x=>x.offsetParent).click();__cur=k[0];return 'A'+i;};
window.__B=async i=>{const k=__L[i];let ok=false;for(let t=0;t<16&&!ok;t++){ok=!__ed()&&__txt().some(x=>x.startsWith(k[0]))&&!!__sig()&&__sig()!=__old;if(!ok)await __sl(500);}if(!ok)throw new Error('no listo '+i);const r=await __dl();if(r!='ok')throw new Error(r+i);__S.done.push(i);return 'B'+i;};
