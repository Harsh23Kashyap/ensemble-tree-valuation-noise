import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface Row { seed: number; r: number; auroc_troupe: number; auroc_neg_brier: number; auroc_accuracy: number; base_mean: number; adv_mean: number; mechanism_ratio: number }
interface Summary { n: number; D_mean: number; ci97_5: [number, number]; n_pos: number; n_neg: number; mechanism_ratio_mean: number }
type Data = StudyData & { rows: Row[]; summary: Record<string, Summary>; rows_sha256: string };

const PREFS_KEY = "ensemble-games-prefs";
const RATIOS = ["0.0", "0.1", "0.2", "0.5"];
const EXAMPLE = { seed: 1000, r: "0.5" };

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const esc = (s: string) => s.replace(/[&<>"]/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[ch]!);
const f3 = (x: number) => x.toFixed(3);
const f4 = (x: number) => x.toFixed(4);
const key = (r: number) => r.toFixed(1);

function isData(d: StudyData): d is Data {
  return Array.isArray(d.rows) && typeof d.summary === "object" && d.summary !== null && RATIOS.every((r) => r in (d.summary as object));
}

function claimText(data: Data, id: string): string {
  const c = data.claims.find((x) => x.id === id);
  return c ? esc(c.text) : "";
}

function chart(data: Data, sel: { seed: number; r: string }): string {
  const W = 640, H = 300, L = 56, R = 16, T = 16, B = 44;
  const ds = data.rows.map((x) => x.auroc_neg_brier - x.auroc_troupe);
  const lo = Math.min(-0.4, Math.floor(Math.min(...ds) * 5) / 5), hi = Math.max(0.6, Math.ceil(Math.max(...ds) * 5) / 5);
  const y = (v: number) => T + (hi - v) / (hi - lo) * (H - T - B);
  const colW = (W - L - R) / RATIOS.length;
  const x0 = (i: number) => L + colW * i + colW / 2;
  let out = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-labelledby="chart-title chart-desc" class="strip">`;
  out += `<title id="chart-title">AUROC difference D by noise ratio</title><desc id="chart-desc">For each noise ratio, one dot per repetition of D, the AUROC of the negative Brier score minus the AUROC of the Troupe value, with the mean and its 97.5% interval. Above zero the Brier score separated corrupted trees better; below zero the Troupe value did. The selected repetition is marked.</desc>`;
  for (let t = lo; t <= hi + 1e-9; t += 0.2) {
    const v = Math.round(t * 10) / 10;
    out += `<line class="${v === 0 ? "zero" : "grid"}" x1="${L}" x2="${W - R}" y1="${y(v)}" y2="${y(v)}"/><text class="tick" x="${L - 8}" y="${y(v) + 4}" text-anchor="end">${v.toFixed(1)}</text>`;
  }
  RATIOS.forEach((r, i) => {
    const rows = data.rows.filter((x) => key(x.r) === r);
    rows.forEach((x, j) => {
      const jitter = ((j * 37) % 60) / 60 - 0.5;
      out += `<circle class="dot" cx="${(x0(i) + jitter * colW * 0.5).toFixed(1)}" cy="${y(x.auroc_neg_brier - x.auroc_troupe).toFixed(1)}" r="3"/>`;
    });
    const s = data.summary[r];
    out += `<line class="ci" x1="${x0(i) + colW * 0.32}" x2="${x0(i) + colW * 0.32}" y1="${y(s.ci97_5[0])}" y2="${y(s.ci97_5[1])}"/>`;
    out += `<line class="mean" x1="${x0(i) + colW * 0.26}" x2="${x0(i) + colW * 0.38}" y1="${y(s.D_mean)}" y2="${y(s.D_mean)}"/>`;
    out += `<text class="tick" x="${x0(i)}" y="${H - B + 20}" text-anchor="middle">${r}</text>`;
    if (r === sel.r) {
      const row = rows.find((x) => x.seed === sel.seed);
      if (row) {
        const cy = y(row.auroc_neg_brier - row.auroc_troupe), cx = x0(i) - colW * 0.36;
        out += `<path class="tag" d="M${cx - 7} ${cy - 7} h10 l6 7 l-6 7 h-10 z"/><line class="tag-lead" x1="${cx + 9}" x2="${x0(i) - colW * 0.26}" y1="${cy}" y2="${cy}"/>`;
      }
    }
  });
  out += `<text class="axis" x="${L + (W - L - R) / 2}" y="${H - 6}" text-anchor="middle">Noise ratio</text>`;
  return out + "</svg>";
}

function render(data: Data): void {
  const s = data.summary;
  const ex = data.rows.find((x) => x.seed === EXAMPLE.seed && key(x.r) === EXAMPLE.r)!;
  const seeds = [...new Set(data.rows.map((x) => x.seed))].sort((a, b) => a - b);
  app.innerHTML = `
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
      <p>${claimText(data, "C1")}</p>
      <h3>At noise ratio 0.1: the Troupe value was ahead</h3>
      <p>${claimText(data, "C2")}</p>
      <p class="note">Control: the per-tree Brier score, negated so higher means cleaner. It needs no game. Label: actual local execution, with a separate validator and a clean rerun.</p>
      <p class="example"><span class="tag-label">Saved example</span> Repetition seed ${ex.seed} at noise ratio ${EXAMPLE.r}: AUROC ${f3(ex.auroc_troupe)} for the Troupe value and ${f3(ex.auroc_neg_brier)} for the negative Brier score.</p>
      <p><a class="action" href="#cases" id="go-cases">Inspect a repetition</a></p>
    </div>
  </section>

  <section id="paper" aria-labelledby="paper-title">
    <h2 id="paper-title">The paper: a value for each model in an ensemble</h2>
    <p>Each test point becomes a small voting game. Every tree brings its probability for the true class, divided by the number of trees, and a coalition of trees wins when those shares add up to at least a threshold gamma. A tree's Troupe value is its approximate Shapley value in these games, averaged over the points the forest classifies correctly. The paper uses this to rank models, prune ensembles and, in Section 5.4, to show that corrupted trees get lower values.</p>
    <details id="paper-details">
      <summary>How the corrupted forest is built</summary>
      <p>${claimText(data, "C9")} A corrupted tree's probability is mixed with a uniform random draw: (1 minus r) times its own probability plus r times the draw, where r is the noise ratio.</p>
    </details>
  </section>

  <section id="reproduction" aria-labelledby="repro-title">
    <h2 id="repro-title">Reproduction of Figure 5 on Reddit, noise ratio 0.5</h2>
    <h3>Ordering: base trees above corrupted trees</h3>
    <p>${claimText(data, "C6")}</p>
    <h3>Size of the gap: a difference in setup</h3>
    <p>${claimText(data, "C7")}</p>
  </section>

  <section id="extension" aria-labelledby="ext-title">
    <h2 id="ext-title">Extension: which score separates corrupted trees, by noise ratio</h2>
    <p>D is the AUROC of the negative Brier score minus the AUROC of the Troupe value over the 20 trees of one forest, clean trees as the positive class. Above the zero line the Brier score did better.</p>
    <figure class="figure">
      <div class="scroll-region" role="region" aria-label="Chart of D by noise ratio" tabindex="0" id="chart">${chart(data, { seed: EXAMPLE.seed, r: EXAMPLE.r })}</div>
      <figcaption>One dot per repetition, ${s["0.5"].n} per ratio. Short bar: mean. Vertical bar: 97.5% interval. Orange tag: the repetition selected below. Ratios are evenly spaced on the axis, not to scale.</figcaption>
    </figure>
    <h3>At noise ratio 0.5: mean AUROC of each score</h3>
    <p>${claimText(data, "C3")}</p>
    <h3>No corruption, and noise ratio 0.2</h3>
    <p>${claimText(data, "C4")}</p>
    <h3>Mechanism check at noise ratios 0.5 and 0.1</h3>
    <p>${claimText(data, "C5")}</p>
  </section>

  <section id="cases" aria-labelledby="cases-title" class="panel app-view">
    <h2 id="cases-title">Inspect one repetition</h2>
    <p>Pick a noise ratio and a repetition. Every value below is that repetition's row in the validated results file.</p>
    <div class="controls">
      <fieldset class="ratios">
        <legend>Noise ratio</legend>
        ${RATIOS.map((r) => `<label class="ratio"><input type="radio" name="ratio" value="${r}" data-ratio="${r}"><span>${r}</span></label>`).join("")}
      </fieldset>
      <label class="seed-field">Repetition (seed)
        <select id="case-seed">${seeds.map((x) => `<option value="${x}">${x}</option>`).join("")}</select>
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
      <p>${claimText(data, "C9")}</p>
      <ul>
        <li>One dataset (Reddit), one corruption type, one gamma, one forest size.</li>
        <li>Repetitions share part of their graphs, so the intervals treat them as more independent than they are and may be slightly narrow.</li>
        <li>The paper's Troupe library did not install on our Python version; the solver was rewritten from its source and tested against it.</li>
      </ul>
    </details>
    <details>
      <summary>Evidence and checks</summary>
      <p>${claimText(data, "C8")}</p>
      <p>Data file hash: <code class="hash">${esc(data.data_sha256)}</code></p>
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
      <p>${claimText(data, "C10")}</p>
    </details>
  </section>`;
  wire(data);
}

function wire(data: Data): void {
  const prefs = readPrefs(PREFS_KEY, { r: EXAMPLE.r, seed: EXAMPLE.seed });
  const sel = { r: RATIOS.includes(String(prefs.r)) ? String(prefs.r) : EXAMPLE.r, seed: Number(prefs.seed) };
  if (!data.rows.some((x) => x.seed === sel.seed)) sel.seed = EXAMPLE.seed;
  const seedSel = document.querySelector<HTMLSelectElement>("#case-seed")!;
  const chartBox = document.querySelector<HTMLElement>("#chart")!;
  const current = () => data.rows.find((x) => x.seed === sel.seed && key(x.r) === sel.r)!;

  const update = () => {
    const row = current();
    const s = data.summary[sel.r];
    const D = row.auroc_neg_brier - row.auroc_troupe;
    document.querySelectorAll<HTMLInputElement>("input[name=ratio]").forEach((i) => { i.checked = i.value === sel.r; });
    seedSel.value = String(sel.seed);
    document.querySelector("#case-title")!.textContent = `Seed ${row.seed} at noise ratio ${sel.r}`;
    document.querySelector("#case-verdict")!.textContent = D > 0 ? `Brier score ahead in this repetition, D = ${f3(D)}` : D < 0 ? `Troupe value ahead in this repetition, D = ${f3(D)}` : "Tie in this repetition, D = 0";
    document.querySelector("#case-values")!.innerHTML = [
      ["AUROC, Troupe value", f3(row.auroc_troupe)],
      ["AUROC, negative Brier", f3(row.auroc_neg_brier)],
      ["AUROC, accuracy", f3(row.auroc_accuracy)],
      ["Mean Troupe value, base trees", f4(row.base_mean)],
      ["Mean Troupe value, corrupted trees", f4(row.adv_mean)],
      ["Mechanism ratio", row.mechanism_ratio.toFixed(2)],
    ].map(([k, v]) => `<dt>${k}</dt><dd class="num">${v}</dd>`).join("");
    document.querySelector("#cohort-title")!.textContent = `All ${s.n} repetitions at noise ratio ${sel.r}`;
    const rank = data.rows.filter((x) => key(x.r) === sel.r && x.auroc_neg_brier - x.auroc_troupe < D).length;
    document.querySelector("#cohort-values")!.innerHTML = [
      ["Mean D", f3(s.D_mean)],
      ["97.5% interval", `${f3(s.ci97_5[0])} to ${f3(s.ci97_5[1])}`],
      ["D positive", `${s.n_pos} of ${s.n}`],
      ["D negative", `${s.n_neg} of ${s.n}`],
      ["This repetition", `above ${rank} of ${s.n}`],
    ].map(([k, v]) => `<dt>${k}</dt><dd class="num">${v}</dd>`).join("");
    chartBox.innerHTML = chart(data, sel);
    writePrefs(PREFS_KEY, sel);
  };

  document.querySelectorAll<HTMLInputElement>("input[name=ratio]").forEach((i) => i.addEventListener("change", () => { sel.r = i.value; update(); }));
  document.querySelectorAll<HTMLElement>("[data-ratio]").forEach((i) => i.addEventListener("click", () => { sel.r = i.dataset.ratio!; update(); }));
  seedSel.addEventListener("change", () => { sel.seed = Number(seedSel.value); update(); });

  const playBtn = document.querySelector<HTMLButtonElement>("#play")!;
  const pauseBtn = document.querySelector<HTMLButtonElement>("#pause")!;
  const playState = document.querySelector<HTMLElement>("#playstate")!;
  const pb = new Playback(RATIOS.length, 900, (i) => { sel.r = RATIOS[i]; update(); }, (st) => { playState.textContent = st; });
  const syncMotion = () => { const reduce = reducedMotion.matches; playBtn.hidden = reduce; pauseBtn.hidden = reduce; playState.hidden = reduce; };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);
  playBtn.addEventListener("click", () => { pb.jump(0); pb.play(); });
  pauseBtn.addEventListener("click", () => pb.pause());

  document.querySelector("#export")!.addEventListener("click", () => {
    const row = current();
    const s = data.summary[sel.r];
    downloadJson(`ensemble-games-case-seed${row.seed}-r${sel.r}.json`, {
      rows_sha256: data.rows_sha256,
      case: { ...row, D: row.auroc_neg_brier - row.auroc_troupe },
      cohort: { n: s.n, D_mean: s.D_mean, ci97_5: s.ci97_5, n_pos: s.n_pos, n_neg: s.n_neg },
      note: "D is AUROC(negative Brier) minus AUROC(Troupe value) over the 20 trees of one forest; source row from the validated results file.",
    }, data, ["C1", "C2", "C3", "C4", "C9"]);
  });
  update();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!isData(data)) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
