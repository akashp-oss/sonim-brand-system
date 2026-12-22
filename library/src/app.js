/* Library app shell: zoom, guides, edit, save, Figma import view, hover copy tools, nav. */
(function(){
  const IMG = JSON.parse(document.getElementById('img-data').textContent);
  const $ = (s,r=document)=>r.querySelector(s), $$=(s,r=document)=>[...r.querySelectorAll(s)];
  const MARG = __MARGINS__;
  const isFigma = ()=>document.body.classList.contains('figma');
  /* white paper pages embedded from whitepaper/src: mark their text blocks as text layers (edit, Copy SVG, audit) */
  $$('.wpdoc *').forEach(e=>{ if(!e.closest('.tx') && !e.closest('svg') && [...e.childNodes].some(n=>n.nodeType===3 && n.data.trim())) e.classList.add('tx'); });
  function loadImages(){ $$('.ab img[data-img]').forEach(i=>{ const k=i.dataset.img; if(IMG[k] && !i.dataset.custom) i.src=IMG[k]; }); }
  loadImages();

  /* ---------- zoom ---------- */
  let mode = 'fit';
  function layout(){
    const avail = Math.max(240, $('.canvas').clientWidth - parseFloat(getComputedStyle($('.canvas')).paddingLeft)*2);
    $$('.frame').forEach(f=>{
      const ab=$('.ab',f), wr=$('.ab-wrap',f), w=ab.offsetWidth, h=ab.offsetHeight;
      let s = isFigma() ? 1 : mode==='fit' ? Math.min(1, 560/h, avail/w) : Math.min(+mode, mode==='1' ? 1 : avail/w);
      ab.style.transform = s===1?'':`scale(${s})`;
      wr.style.width = w*s+'px'; wr.style.height = h*s+'px';
      f.classList.toggle('tiny', w*s < 250 || h*s < 70);
    });
  }
  window.addEventListener('resize', layout); layout();
  $$('[data-zoom]').forEach(b=>b.onclick=()=>{ mode=b.dataset.zoom; $$('[data-zoom]').forEach(x=>x.classList.toggle('on',x===b)); layout(); });

  /* ---------- guides ---------- */
  let guides=false;
  function drawGuides(){
    $$('.guide').forEach(g=>g.remove()); if(!guides) return;
    $$('.frame').forEach(f=>{
      const ab=$('.ab',f), fmt=f.dataset.fmt, m=MARG[fmt]; const w=ab.offsetWidth,h=ab.offsetHeight;
      if(m && w>2*m && h>2*m){ const g=document.createElement('div'); g.className='guide margin'; Object.assign(g.style,{left:m+'px',top:m+'px',width:(w-2*m)+'px',height:(h-2*m)+'px'}); ab.appendChild(g); }
      if(fmt==='story'){ [[0,250],[h-340,340]].forEach(([t,hh])=>{ const g=document.createElement('div'); g.className='guide safe'; Object.assign(g.style,{left:0,top:t+'px',width:w+'px',height:hh+'px'}); ab.appendChild(g); }); }
    });
  }
  function setGuides(on){ guides=on; $('#btn-guides').classList.toggle('on',on); drawGuides(); }
  $('#btn-guides').onclick=()=>setGuides(!guides);

  /* ---------- edit text + replace images ---------- */
  let editing=false;
  function setEdit(on, quiet){ editing=on; $('#btn-edit').classList.toggle('on',on); document.body.classList.toggle('editing',on);
    $$('.ab .tx').forEach(t=>{ if(on) t.setAttribute('contenteditable','true'); else t.removeAttribute('contenteditable'); });
    if(!quiet) toast(on?'Click any text to edit it. Double-click an image to replace it.':'Editing off'); }
  $('#btn-edit').onclick=()=>setEdit(!editing);
  const picker=document.createElement('input'); picker.type='file'; picker.accept='image/*'; let target=null;
  picker.onchange=()=>{ const f=picker.files[0]; if(!f||!target) return; const r=new FileReader(); r.onload=()=>{ target.src=r.result; target.dataset.custom='1'; toast('Image replaced'); }; r.readAsDataURL(f); picker.value=''; };
  document.addEventListener('dblclick',e=>{ if(!editing) return; const i=e.target.closest('.ab img'); if(i){ target=i; picker.click(); } });

  /* ---------- Figma import view (bar: pick a set to show only it, Exit or Esc to leave) ---------- */
  function showOnly(sid){ $$('.lib-section').forEach(sec=>sec.style.display = !sid || sec.id==='sec-'+sid ? '' : 'none');
    $$('.fchip').forEach(c=>c.classList.toggle('on', c.dataset.only===(sid||''))); window.scrollTo(0,0); }
  function setFigma(on){ document.body.classList.toggle('figma',on); $('#btn-figma').classList.toggle('on',on);
    if(on){ setGuides(false); closeNav(); } else showOnly('');
    layout(); toast(on?'Figma import view. Pick a set, run your HTML to Figma plugin. Esc to exit.':'Figma import view off'); }
  $('#btn-figma').onclick=()=>setFigma(!isFigma());
  $('#btn-exit-figma').onclick=()=>setFigma(false);
  $$('.fchip').forEach(c=>c.onclick=()=>showOnly(c.dataset.only));
  { const m=location.href.match(/[?&#]figma(?:=([a-z]+))?\b/); if(m){ setFigma(true); if(m[1]) showOnly(m[1]); } }
  document.addEventListener('keydown',e=>{ if(e.key==='Escape'){ if(isFigma()) setFigma(false); closeNav(); } });

  /* ---------- save a self-contained copy ---------- */
  $('#btn-save').onclick=async()=>{
    const wasEdit=editing, wasGuides=guides; if(editing) setEdit(false,true); if(guides) setGuides(false);
    try{
      const doc=document.documentElement.cloneNode(true);
      doc.querySelectorAll('.ab img[data-img]').forEach(i=>{ if(!i.dataset.custom) i.removeAttribute('src'); });
      doc.querySelectorAll('.frame-tools').forEach(t=>t.remove());
      doc.querySelectorAll('.ab').forEach(a=>a.style.transform=''); doc.querySelector('body').className='';
      const blob=new Blob(['<!doctype html>\n'+doc.outerHTML],{type:'text/html'}); const name='Sonim_Brand_Template_Library_edited.html';
      if(window.showSaveFilePicker){
        try{ const h=await showSaveFilePicker({suggestedName:name,types:[{description:'HTML',accept:{'text/html':['.html']}}]}); const w=await h.createWritable(); await w.write(blob); await w.close(); toast('Saved '+h.name); return; }
        catch(err){ if(err.name==='AbortError') return; }
      }
      download(blob, name); toast('Saved to Downloads');
    } finally { if(wasEdit) setEdit(true,true); if(wasGuides) setGuides(true); }
  };

  /* ---------- hover tool: copy SVG ---------- */
  function download(blob, name){ const a=document.createElement('a'); a.href=URL.createObjectURL(blob); a.download=name; document.body.appendChild(a); a.click(); a.remove(); setTimeout(()=>URL.revokeObjectURL(a.href), 4000); }
  async function copyText(text){
    try{ await navigator.clipboard.writeText(text); return true; }
    catch(e){ const t=document.createElement('textarea'); t.value=text; t.style.cssText='position:fixed;left:-9999px;top:0'; document.body.appendChild(t); t.select();
      let ok=false; try{ ok=document.execCommand('copy'); }catch(_){} t.remove(); return ok; }
  }
  function prep(){ if(editing) setEdit(false,true); const g=guides; if(g) setGuides(false); return ()=>{ if(g) setGuides(true); }; }
  const ACTIONS = {
    svg: async (ab,f)=>{ const done=prep(); try{ const svg=sonimExport.toSVG(ab);
      if(await copyText(svg)) return 'SVG copied. In Figma press Ctrl/Cmd + V.';
      download(new Blob([svg],{type:'image/svg+xml'}), 'Sonim_'+f.id+'.svg'); return 'Clipboard blocked by the browser, so the SVG was downloaded instead.'; } finally{ done(); } },
    word: async (ab,f)=>{ const done=prep(); try{
      const cls=[...$('.wpdoc',ab).classList].find(c=>/^wp-/.test(c));
      const frames=$$('.frame').filter(x=>{ const w=$('.wpdoc',x); return w && w.classList.contains(cls); });
      const title=($('.frame-meta b',f).textContent||'Sonim white paper').split(' · ')[0];
      const sets=[...new Set(frames.map(x=>x.closest('.docset')).filter(Boolean))], shown=sets.filter(d=>!d.classList.contains('show-all'));
      shown.forEach(d=>d.classList.add('show-all'));   // collapsed pages are hidden; show them while their photos are measured
      let blob; try{ blob=await sonimWord.toWord(frames.map(x=>$('.wpdoc .page',x)||$('.wpdoc',x)), title); } finally{ shown.forEach(d=>d.classList.remove('show-all')); }
      download(blob, 'Sonim_'+title.replace(/[^A-Za-z0-9]+/g,'_').replace(/_$/,'')+'.docx'); return 'Word file downloaded: '+frames.length+' pages of text, headings and photos.'; } finally{ done(); } },
    figma: async (ab,f)=>{ const done=prep(); try{ const json=sonimFigma.toFigma(ab);
      if(await copyText(json)) return 'Copied. In Figma run the Sonim plugin and press Ctrl/Cmd + V in its window.';
      download(new Blob([json],{type:'application/json'}), 'Sonim_'+f.id+'.figma.json'); return 'Clipboard blocked, so the file was downloaded. Open it and paste its text into the plugin.'; } finally{ done(); } },
  };
  $$('.frame').forEach(f=>{
    const tools=document.createElement('div'); tools.className='frame-tools';
    tools.innerHTML='<button class="tool" data-act="figma" title="Editable layers: one text box per paragraph, auto layout, separate photos. Paste with the Sonim Figma plugin.">Copy for Figma</button><button class="tool" data-act="svg" title="Flat SVG: paste straight into Figma (one text layer per line)">Copy SVG</button>';
    if($('.wpdoc',f)) tools.insertAdjacentHTML('beforeend','<button class="tool" data-act="word" title="Download the whole document as an editable Word file (text, headings, photos)">Word</button>');
    $('.ab-wrap',f).appendChild(tools);
    tools.addEventListener('click',async e=>{ const b=e.target.closest('[data-act]'); if(!b) return; e.stopPropagation();
      b.disabled=true; try{ toast(await ACTIONS[b.dataset.act]($('.ab',f),f)); b.classList.add('done'); setTimeout(()=>b.classList.remove('done'),1400); }
      catch(err){ console.error(err); toast('Export failed: '+err.message); } finally{ b.disabled=false; } });
  });

  /* ---------- brand colour chips: click to copy HEX ---------- */
  $$('[data-hex]').forEach(c=>c.onclick=async()=>{ await copyText(c.dataset.hex); toast(c.dataset.hex+' copied'); });

  /* ---------- nav: highlight + mobile drawer ---------- */
  const secs=$$('.lib-section'); const io=new IntersectionObserver(es=>es.forEach(en=>{ if(en.isIntersecting){ $$('.nav-item').forEach(n=>n.classList.toggle('on',n.dataset.sec===en.target.id.slice(4))); } }),{rootMargin:'-40% 0px -55% 0px'});
  secs.forEach(s=>io.observe(s));
  function closeNav(){ document.body.classList.remove('nav-open'); }
  $('#btn-menu').onclick=()=>document.body.classList.toggle('nav-open');
  $('.scrim').onclick=closeNav; $$('.nav-item').forEach(n=>n.addEventListener('click',closeNav));

  function toast(t){ const el=$('#toast'); el.textContent=t; el.classList.add('show'); clearTimeout(toast.t); toast.t=setTimeout(()=>el.classList.remove('show'),2600); }

  /* ---------- versioned document sets: version dropdown, cover only / all pages ---------- */
  $$('.docset').forEach(ds=>{
    const sel=$('select',ds), btn=$('.docset-toggle',ds), cnt=$('.docset-count',ds), frames=$$('.frame',ds);
    const nver=new Set(frames.map(f=>f.dataset.ver)).size;
    function upd(){ const v=sel?sel.value:frames[0].dataset.ver, open=ds.classList.contains('open'); let n=0;
      frames.forEach(f=>{ const cur=f.dataset.ver===v; if(cur) n++; f.classList.toggle('cur',cur); f.classList.toggle('vis',cur&&(open||f.dataset.page==='1')); });
      cnt.textContent=n+' pages · '+nver+(nver>1?' versions':' version');
      btn.textContent=open?'Show cover only':'Show all '+n+' pages'; if(typeof layout==='function') layout(); }
    if(sel) sel.addEventListener('change',upd);
    btn.addEventListener('click',()=>{ ds.classList.toggle('open'); upd(); });
    frames.forEach(f=>f.addEventListener('click',e=>{ if(ds.classList.contains('open')||editing||e.target.closest('.frame-tools')) return; ds.classList.add('open'); upd(); }));
    upd();
  });

  /* ---------- search + device filter (top of the canvas); "/" focuses search, Esc clears it ---------- */
  (function(){ const q=$('#q'); if(!q) return; let dev='';
    function apply(){
      const words=q.value.toLowerCase().trim().split(/\s+/).filter(Boolean); let n=0, total=0;
      $$('.frame').forEach(f=>{ total++; const ok=(!dev || (f.dataset.devices||'').split('|').includes(dev)) && words.every(w=>(f.dataset.q||'').includes(w));
        f.classList.toggle('filtered',!ok); if(ok) n++; });
      $$('.lib-section').forEach(sec=>{ const k=$$('.frame:not(.filtered)',sec).length; sec.classList.toggle('filtered',!k);
        const a=$(`.nav-item[data-sec="${sec.id.slice(4)}"]`); if(a){ a.classList.toggle('filtered',!k); $('em',a).textContent=k; } });
      $('#found').textContent = (words.length||dev) ? `${n} of ${total} templates` : `${total} templates`;
      document.body.classList.toggle('no-results', !n); document.body.classList.toggle('searching', !!(words.length||dev)); layout(); }
    q.addEventListener('input',apply);
    q.addEventListener('keydown',e=>{ if(e.key==='Escape'){ q.value=''; apply(); q.blur(); } });
    $$('.dchip').forEach(b=>b.onclick=()=>{ dev=b.dataset.dev; $$('.dchip').forEach(x=>x.classList.toggle('on',x===b)); apply(); });
    document.addEventListener('keydown',e=>{ if(e.key==='/' && document.activeElement!==q && !e.target.isContentEditable && !/INPUT|TEXTAREA/.test(e.target.tagName)){ e.preventDefault(); q.focus(); } });
    apply();
  })();
  window.lib={layout,setFigma};
})();
