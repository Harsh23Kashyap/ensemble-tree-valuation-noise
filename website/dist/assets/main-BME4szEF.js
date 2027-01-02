(function(){const r=document.createElement("link").relList;if(r&&r.supports&&r.supports("modulepreload"))return;for(const o of document.querySelectorAll('link[rel="modulepreload"]'))n(o);new MutationObserver(o=>{for(const c of o)if(c.type==="childList")for(const d of c.addedNodes)d.tagName==="LINK"&&d.rel==="modulepreload"&&n(d)}).observe(document,{childList:!0,subtree:!0});function s(o){const c={};return o.integrity&&(c.integrity=o.integrity),o.referrerPolicy&&(c.referrerPolicy=o.referrerPolicy),o.crossOrigin==="use-credentials"?c.credentials="include":o.crossOrigin==="anonymous"?c.credentials="omit":c.credentials="same-origin",c}function n(o){if(o.ep)return;o.ep=!0;const c=s(o);fetch(o.href,c)}})();async function B(){const e=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!e.ok)throw new Error(`HTTP ${e.status}`);const r=await e.json();if(r.schema!==1||!Array.isArray(r.claims))throw new Error("unexpected data shape");return r}function j(e,r){try{const s=localStorage.getItem(e);if(!s)return r;const n=JSON.parse(s);return typeof n=="object"&&n!==null?{...r,...n}:r}catch{return r}}function U(e,r){try{localStorage.setItem(e,JSON.stringify(r))}catch{}}const A=window.matchMedia("(prefers-reduced-motion: reduce)");class z{constructor(r,s,n,o){this.steps=r,this.intervalMs=s,this.onStep=n,this.onState=o,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if(A.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(r){this.step=Math.max(0,Math.min(r,this.steps-1)),this.onStep(this.step)}stop(r){window.clearInterval(this.timer),this.timer=void 0,this.onState(r)}}function I(e,r,s,n){const o={schema:1,package_version:s.package_version,data_sha256:s.data_sha256,claim_ids:n,exported_at:new Date().toISOString(),...r},c=new Blob([JSON.stringify(o,null,1)],{type:"application/json"}),d=document.createElement("a");d.href=URL.createObjectURL(c),d.download=e,d.click(),URL.revokeObjectURL(d.href)}const M="ensemble-games-prefs",w=["0.0","0.1","0.2","0.5"],y={seed:1e3,r:"0.5"},v=document.querySelector("#status"),k=document.querySelector("#error"),L=document.querySelector("#app"),O=e=>e.replace(/[&<>"]/g,r=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"})[r]),m=e=>e.toFixed(3),E=e=>e.toFixed(4),T=e=>e.toFixed(1);function P(e){return Array.isArray(e.rows)&&typeof e.summary=="object"&&e.summary!==null&&w.every(r=>r in e.summary)}function h(e,r){const s=e.claims.find(n=>n.id===r);return s?O(s.text):""}function D(e,r){const x=e.rows.map(l=>l.auroc_neg_brier-l.auroc_troupe),S=Math.min(-.4,Math.floor(Math.min(...x)*5)/5),b=Math.max(.6,Math.ceil(Math.max(...x)*5)/5),u=l=>16+(b-l)/(b-S)*240,t=568/w.length,a=l=>56+t*l+t/2;let p='<svg viewBox="0 0 640 300" role="img" aria-labelledby="chart-title chart-desc" class="strip">';p+='<title id="chart-title">AUROC difference D by noise ratio</title><desc id="chart-desc">For each noise ratio, one dot per repetition of D, the AUROC of the negative Brier score minus the AUROC of the Troupe value, with the mean and its 97.5% interval. Above zero the Brier score separated corrupted trees better; below zero the Troupe value did. The selected repetition is marked.</desc>';for(let l=S;l<=b+1e-9;l+=.2){const i=Math.round(l*10)/10;p+=`<line class="${i===0?"zero":"grid"}" x1="56" x2="624" y1="${u(i)}" y2="${u(i)}"/><text class="tick" x="48" y="${u(i)+4}" text-anchor="end">${i.toFixed(1)}</text>`}return w.forEach((l,i)=>{const $=e.rows.filter(f=>T(f.r)===l);$.forEach((f,g)=>{const C=g*37%60/60-.5;p+=`<circle class="dot" cx="${(a(i)+C*t*.5).toFixed(1)}" cy="${u(f.auroc_neg_brier-f.auroc_troupe).toFixed(1)}" r="3"/>`});const _=e.summary[l];if(p+=`<line class="ci" x1="${a(i)+t*.32}" x2="${a(i)+t*.32}" y1="${u(_.ci97_5[0])}" y2="${u(_.ci97_5[1])}"/>`,p+=`<line class="mean" x1="${a(i)+t*.26}" x2="${a(i)+t*.38}" y1="${u(_.D_mean)}" y2="${u(_.D_mean)}"/>`,p+=`<text class="tick" x="${a(i)}" y="276" text-anchor="middle">${l}</text>`,l===r.r){const f=$.find(g=>g.seed===r.seed);if(f){const g=u(f.auroc_neg_brier-f.auroc_troupe),C=a(i)-t*.36;p+=`<path class="tag" d="M${C-7} ${g-7} h10 l6 7 l-6 7 h-10 z"/><line class="tag-lead" x1="${C+9}" x2="${a(i)-t*.26}" y1="${g}" y2="${g}"/>`}}}),p+=`<text class="axis" x="${56+568/2}" y="294" text-anchor="middle">Noise ratio</text>`,p+"</svg>"}function F(e){const r=e.summary,s=e.rows.find(o=>o.seed===y.seed&&T(o.r)===y.r),n=[...new Set(e.rows.map(o=>o.seed))].sort((o,c)=>o-c);L.innerHTML=`
  <section class="hero" aria-labelledby="question">
    <div class="hero-paper">
      <p class="kicker">An independent study of Rozemberczki and Sarkar, CIKM</p>
      <h1 id="question">Which score spots corrupted trees at low and high noise?</h1>
      <p><strong>Troupe value performed better at 10% corruption, and Brier score performed better at 50% in the same benchmark.</strong></p>
      <h2>What the paper showed</h2>
      <p>The Shapley Value of Classifiers in Ensemble Games treats an ensemble as a voting game and gives each member model a Shapley-style score, the Troupe value. In its Figure 5, on Reddit thread graphs, trees whose probabilities were mixed with uniform noise received lower Troupe values than clean trees, and the gap grew with the noise ratio.</p>
      <p>We asked a narrower question: as a detector of the corrupted trees, does the Troupe value beat the simplest per-tree score that uses the same probabilities and labels?</p>
    </div>
    <div class="hero-verdict panel" role="group" aria-labelledby="verdict-title">
      <h2 id="verdict-title">Our test on Reddit graphs, 10 of 20 trees corrupted</h2>
      <h3>At noise ratio 0.5: the Brier score was ahead</h3>
      <p>${h(e,"C1")}</p>
      <h3>At noise ratio 0.1: the Troupe value was ahead</h3>
      <p>${h(e,"C2")}</p>
      <p class="note">Control: the per-tree Brier score, negated so higher means cleaner. It needs no game. Label: actual local execution, with a separate validator and a clean rerun.</p>
      <p class="example"><span class="tag-label">Saved example</span> Repetition seed ${s.seed} at noise ratio ${y.r}: AUROC ${m(s.auroc_troupe)} for the Troupe value and ${m(s.auroc_neg_brier)} for the negative Brier score.</p>
      <p><a class="action" href="#cases" id="go-cases">Inspect a repetition</a></p>
    </div>
  </section>

  <section id="paper" aria-labelledby="paper-title">
    <h2 id="paper-title">The paper: a value for each model in an ensemble</h2>
    <p>Each test point becomes a small voting game. Every tree brings its probability for the true class, divided by the number of trees, and a coalition of trees wins when those shares add up to at least a threshold gamma. A tree's Troupe value is its approximate Shapley value in these games, averaged over the points the forest classifies correctly. The paper uses this to rank models, prune ensembles and, in Section 5.4, to show that corrupted trees get lower values.</p>
    <details id="paper-details">
      <summary>How the corrupted forest is built</summary>
      <p>${h(e,"C9")} A corrupted tree's probability is mixed with a uniform random draw: (1 minus r) times its own probability plus r times the draw, where r is the noise ratio.</p>
    </details>
  </section>

  <section id="reproduction" aria-labelledby="repro-title">
    <h2 id="repro-title">Reproduction of Figure 5 on Reddit, noise ratio 0.5</h2>
    <h3>Ordering: base trees above corrupted trees</h3>
    <p>${h(e,"C6")}</p>
    <h3>Size of the gap: a difference in setup</h3>
    <p>${h(e,"C7")}</p>
  </section>

  <section id="extension" aria-labelledby="ext-title">
    <h2 id="ext-title">Extension: which score separates corrupted trees, by noise ratio</h2>
    <p>D is the AUROC of the negative Brier score minus the AUROC of the Troupe value over the 20 trees of one forest, clean trees as the positive class. Above the zero line the Brier score did better.</p>
    <figure class="figure">
      <div class="scroll-region" role="region" aria-label="Chart of D by noise ratio" tabindex="0" id="chart">${D(e,{seed:y.seed,r:y.r})}</div>
      <figcaption>One dot per repetition, ${r["0.5"].n} per ratio. Short bar: mean. Vertical bar: 97.5% interval. Orange tag: the repetition selected below. Ratios are evenly spaced on the axis, not to scale.</figcaption>
    </figure>
    <h3>At noise ratio 0.5: mean AUROC of each score</h3>
    <p>${h(e,"C3")}</p>
    <h3>No corruption, and noise ratio 0.2</h3>
    <p>${h(e,"C4")}</p>
    <h3>Mechanism check at noise ratios 0.5 and 0.1</h3>
    <p>${h(e,"C5")}</p>
  </section>

  <section id="cases" aria-labelledby="cases-title" class="panel app-view">
    <h2 id="cases-title">Inspect one repetition</h2>
    <p>Pick a noise ratio and a repetition. Every value below is that repetition's row in the validated results file.</p>
    <div class="controls">
      <fieldset class="ratios">
        <legend>Noise ratio</legend>
        ${w.map(o=>`<label class="ratio"><input type="radio" name="ratio" value="${o}" data-ratio="${o}"><span>${o}</span></label>`).join("")}
      </fieldset>
      <label class="seed-field">Repetition (seed)
        <select id="case-seed">${n.map(o=>`<option value="${o}">${o}</option>`).join("")}</select>
      </label>
      <div class="play">
        <button type="button" id="play">Step through ratios</button>
        <button type="button" id="pause">Pause</button>
        <span id="playstate" aria-live="polite">paused</span>
      </div>
    </div>
    <div class="case stack-grid">
      <div>
        <h3 id="case-title"></h3>
        <p id="case-verdict" class="verdict"></p>
        <dl class="pair-list" id="case-values"></dl>
      </div>
      <div>
        <h3 id="cohort-title"></h3>
        <dl class="pair-list" id="cohort-values"></dl>
        <p><button type="button" id="export">Export case card</button></p>
        <p class="note">The case card carries the data hash and claim ids. Check it with <code>python3 website/tools/check_export.py &lt;file&gt;</code>.</p>
      </div>
    </div>
  </section>

  <section aria-labelledby="more-title" class="disclosures">
    <h2 id="more-title">Methods, evidence and sources</h2>
    <details>
      <summary>Methods and limits</summary>
      <p>${h(e,"C9")}</p>
      <ul>
        <li>One dataset (Reddit), one corruption type, one gamma, one forest size.</li>
        <li>Repetitions share part of their graphs, so the intervals treat them as more independent than they are and may be slightly narrow.</li>
        <li>The paper's Troupe library did not install on our Python version; the solver was rewritten from its source and tested against it.</li>
      </ul>
    </details>
    <details>
      <summary>Evidence and checks</summary>
      <p>${h(e,"C8")}</p>
      <p>Data file hash: <code class="hash">${O(e.data_sha256)}</code></p>
    </details>
    <details>
      <summary>Sources and licenses</summary>
      <ul>
        <li>Paper: Rozemberczki and Sarkar, The Shapley Value of Classifiers in Ensemble Games, CIKM, <a href="https://arxiv.org/abs/2101.02153v2">arXiv 2101.02153v2</a>.</li>
        <li>Troupe solver reference: <a href="https://github.com/benedekrozemberczki/shapley">shapley library</a>, MIT license.</li>
        <li>Reddit thread graphs: <a href="https://github.com/benedekrozemberczki/karateclub">Karate Club repository</a>, GPL-3.0.</li>
        <li>Design review list: unslop by Damir Sokolovsky, CC BY 4.0.</li>
      </ul>
    </details>
    <details>
      <summary>Not run</summary>
      <p>${h(e,"C10")}</p>
    </details>
  </section>`,N(e)}function N(e){const r=j(M,{r:y.r,seed:y.seed}),s={r:w.includes(String(r.r))?String(r.r):y.r,seed:Number(r.seed)};e.rows.some(t=>t.seed===s.seed)||(s.seed=y.seed);const n=document.querySelector("#case-seed"),o=document.querySelector("#chart"),c=()=>e.rows.find(t=>t.seed===s.seed&&T(t.r)===s.r),d=()=>{const t=c(),a=e.summary[s.r],p=t.auroc_neg_brier-t.auroc_troupe;document.querySelectorAll("input[name=ratio]").forEach(i=>{i.checked=i.value===s.r}),n.value=String(s.seed),document.querySelector("#case-title").textContent=`Seed ${t.seed} at noise ratio ${s.r}`,document.querySelector("#case-verdict").textContent=p>0?`Brier score ahead in this repetition, D = ${m(p)}`:p<0?`Troupe value ahead in this repetition, D = ${m(p)}`:"Tie in this repetition, D = 0",document.querySelector("#case-values").innerHTML=[["AUROC, Troupe value",m(t.auroc_troupe)],["AUROC, negative Brier",m(t.auroc_neg_brier)],["AUROC, accuracy",m(t.auroc_accuracy)],["Mean Troupe value, base trees",E(t.base_mean)],["Mean Troupe value, corrupted trees",E(t.adv_mean)],["Mechanism ratio",t.mechanism_ratio.toFixed(2)]].map(([i,$])=>`<dt>${i}</dt><dd class="num">${$}</dd>`).join(""),document.querySelector("#cohort-title").textContent=`All ${a.n} repetitions at noise ratio ${s.r}`;const l=e.rows.filter(i=>T(i.r)===s.r&&i.auroc_neg_brier-i.auroc_troupe<p).length;document.querySelector("#cohort-values").innerHTML=[["Mean D",m(a.D_mean)],["97.5% interval",`${m(a.ci97_5[0])} to ${m(a.ci97_5[1])}`],["D positive",`${a.n_pos} of ${a.n}`],["D negative",`${a.n_neg} of ${a.n}`],["This repetition",`above ${l} of ${a.n}`]].map(([i,$])=>`<dt>${i}</dt><dd class="num">${$}</dd>`).join(""),o.innerHTML=D(e,s),U(M,s)};document.querySelectorAll("input[name=ratio]").forEach(t=>t.addEventListener("change",()=>{s.r=t.value,d()})),document.querySelectorAll("[data-ratio]").forEach(t=>t.addEventListener("click",()=>{s.r=t.dataset.ratio,d()})),n.addEventListener("change",()=>{s.seed=Number(n.value),d()});const R=document.querySelector("#play"),x=document.querySelector("#pause"),S=document.querySelector("#playstate"),b=new z(w.length,900,t=>{s.r=w[t],d()},t=>{S.textContent=t}),u=()=>{const t=A.matches;R.hidden=t,x.hidden=t,S.hidden=t};u(),A.addEventListener("change",u),R.addEventListener("click",()=>{b.jump(0),b.play()}),x.addEventListener("click",()=>b.pause()),document.querySelector("#export").addEventListener("click",()=>{const t=c(),a=e.summary[s.r];I(`ensemble-games-case-seed${t.seed}-r${s.r}.json`,{rows_sha256:e.rows_sha256,case:{...t,D:t.auroc_neg_brier-t.auroc_troupe},cohort:{n:a.n,D_mean:a.D_mean,ci97_5:a.ci97_5,n_pos:a.n_pos,n_neg:a.n_neg},note:"D is AUROC(negative Brier) minus AUROC(Troupe value) over the 20 trees of one forest; source row from the validated results file."},e,["C1","C2","C3","C4","C9"])}),d()}async function q(){v.setAttribute("aria-busy","true"),v.textContent="Loading saved results",v.hidden=!1,k.hidden=!0;try{const e=await B();if(!P(e))throw new Error("unexpected data shape");F(e),L.hidden=!1,L.setAttribute("data-ready",""),v.setAttribute("aria-busy","false"),v.textContent="Saved results loaded",v.hidden=!0}catch{v.setAttribute("aria-busy","false"),v.textContent="",k.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{q()});q();
