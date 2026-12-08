import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

type Arm = "shuffle" | "rename" | "combined";
interface Call { seed?: number; verdict: string; seconds: number; success: boolean }
interface Query { file: string; name: string; project: string; original: Call; arms: Record<Arm, Call[]> }
interface Data extends StudyData { queries: Query[]; source_run: string }

const PREFS_KEY = "mariposa-tape-prefs";
const LEAD_QUERY = "lemma_div_denominator";
const ARM_LABEL: Record<Arm, string> = { shuffle: "Shuffle only", rename: "Rename only", combined: "Shuffle, then rename" };

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

const failures = (cells: Call[]) => cells.filter((c) => !c.success).length;
const label = (q: Query) => `${q.name} (${q.project})`;
const fmt = (x: number) => (x > 0 ? "+" : "") + x.toFixed(1);

function markEl(verdict: string, text: string): HTMLLIElement {
  const li = document.createElement("li");
  li.className = `mark ${verdict === "unsat" || verdict === "timeout" || verdict === "unknown" ? verdict : "pending"}`;
  li.title = text;
  li.setAttribute("aria-label", text);
  return li;
}

function tapeRow(title: string, cells: (Call | null)[], dim = false): HTMLElement {
  const row = document.createElement("div");
  row.className = "tape-row" + (dim ? " dim" : "");
  const shown = cells.filter((c): c is Call => c !== null);
  const lab = document.createElement("div");
  lab.className = "tape-label";
  const b = document.createElement("b");
  b.textContent = title;
  const count = document.createElement("span");
  count.className = "count";
  count.textContent = cells.length === 1 ? (shown[0]?.verdict ?? "") : `${failures(shown)} of ${shown.length} failed`;
  lab.append(b, count);
  const ul = document.createElement("ul");
  ul.className = "marks";
  ul.setAttribute("aria-label", `${title}: ${count.textContent}`);
  cells.forEach((c, i) => {
    const seed = c?.seed ?? (cells.length === 1 ? 0 : i + 1);
    ul.append(c ? markEl(c.verdict, `seed ${seed}: ${c.verdict}, ${c.seconds.toFixed(1)} s`) : markEl("pending", `seed ${seed}: not shown yet`));
  });
  row.append(lab, ul);
  return row;
}

function drawTape(host: HTMLElement, q: Query, upTo = 10, highlight?: Arm[]): void {
  const wrap = document.createElement("div");
  wrap.className = "tape";
  wrap.append(tapeRow("Original query", [q.original]));
  (["shuffle", "rename", "combined"] as Arm[]).forEach((arm) => {
    const cells = q.arms[arm].map((c, i) => (i < upTo ? c : null));
    wrap.append(tapeRow(ARM_LABEL[arm], cells, highlight ? !highlight.includes(arm) : false));
  });
  host.replaceChildren(wrap);
}

function drawLegend(): void {
  const host = $("#legend");
  host.replaceChildren(...[["unsat", "unsat, proof passed"], ["timeout", "timeout, failed"], ["unknown", "unknown, failed"]].map(([v, t]) => {
    const s = document.createElement("span");
    const m = document.createElement("span");
    m.className = `mark ${v}`;
    m.setAttribute("aria-hidden", "true");
    s.append(m, document.createTextNode(t));
    return s;
  }));
}

function claimValue(data: Data, id: string, index: number): number {
  return Number(data.claims.find((c) => c.id === id)!.display_values[index]);
}

function drawChart(data: Data, selected: string): void {
  const W = 640, H = 230, L = 40, R = 600, mid = 142;
  const lo = -0.5, hi = 0.5;
  const x = (v: number) => L + ((v - lo) / (hi - lo)) * (R - L);
  const mean = claimValue(data, "C1", 3), ciLo = claimValue(data, "C1", 5), ciHi = claimValue(data, "C1", 6), margin = claimValue(data, "C2", 3);
  const ds = data.queries.map((q) => ({ q, d: (failures(q.arms.combined) - failures(q.arms.shuffle)) / 10 }));
  const stacks = new Map<string, number>();
  const dots = ds.map(({ q, d }) => {
    const k = d.toFixed(1);
    const n = stacks.get(k) ?? 0;
    stacks.set(k, n + 1);
    const y = mid - 6 - n * 9;
    return `<circle class="dot${q.file === selected ? " on" : ""}" cx="${x(d).toFixed(1)}" cy="${y}" r="4"><title>${label(q)}: d ${fmt(d)}</title></circle>`;
  }).join("");
  const ticks = [-0.4, -0.2, 0, 0.2, 0.4].map((t) => `<line class="axis" x1="${x(t)}" x2="${x(t)}" y1="${mid}" y2="${mid + 6}"/><text x="${x(t)}" y="${mid + 22}" text-anchor="middle">${t === 0 ? "0" : fmt(t)}</text>`).join("");
  $("#chart").innerHTML = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Paired difference d for 24 queries; mean ${mean}, 95% interval ${ciLo} to ${ciHi}, inside the tie margin of plus or minus ${margin}">
    <rect class="band" x="${x(ciLo)}" y="${mid + 30}" width="${x(ciHi) - x(ciLo)}" height="18"/>
    <line class="mean" x1="${x(mean)}" x2="${x(mean)}" y1="${mid + 28}" y2="${mid + 50}"/>
    <line class="margin" x1="${x(-margin)}" x2="${x(-margin)}" y1="8" y2="${mid + 54}"/>
    <line class="margin" x1="${x(margin)}" x2="${x(margin)}" y1="8" y2="${mid + 54}"/>
    <line class="zero" x1="${x(0)}" x2="${x(0)}" y1="8" y2="${mid}"/>
    <line class="axis" x1="${L}" x2="${R}" y1="${mid}" y2="${mid}"/>${ticks}${dots}
    <text x="${x(margin) + 8}" y="${mid + 43}">mean ${mean}, 95% interval</text>
    <text x="${L}" y="${H - 6}">combined fails less</text>
    <text x="${R}" y="${H - 6}" text-anchor="end">combined fails more</text>
  </svg>`;
}

function drawCalls(q: Query): void {
  const rows = [["original", q.original] as const, ...(["shuffle", "rename", "combined"] as Arm[]).flatMap((arm) => q.arms[arm].map((c) => [arm, c] as const))];
  const t = $("#calls");
  t.innerHTML = "<thead><tr><th scope=\"col\">Arm</th><th scope=\"col\">Seed</th><th scope=\"col\">Verdict</th><th scope=\"col\">Seconds</th></tr></thead>";
  const body = document.createElement("tbody");
  for (const [arm, c] of rows) {
    const tr = document.createElement("tr");
    [arm, String(c.seed ?? 0), c.verdict, c.seconds.toFixed(2)].forEach((v, i) => {
      const td = document.createElement("td");
      td.textContent = v;
      if (i === 1 || i === 3) td.className = "num";
      tr.append(td);
    });
    body.append(tr);
  }
  t.append(body);
}

function render(data: Data): void {
  document.querySelectorAll<HTMLElement>("[data-claim]").forEach((el) => {
    const c = data.claims.find((x) => x.id === el.dataset.claim);
    if (c) el.textContent = c.text;
  });
  drawLegend();
  $("#provenance").textContent = `Data file: package version ${data.package_version}, sha256 ${data.data_sha256}, built from ${data.source_run} after its validation passed.`;

  const lead = data.queries.find((q) => q.name === LEAD_QUERY) ?? data.queries[0];
  drawTape($("#lead-tape"), lead);
  $("#lead-caption").textContent = `Saved example, ${label(lead)}: one mark per Z3 call. Shuffle alone failed ${failures(lead.arms.shuffle)} of 10 mutants; shuffle then rename failed ${failures(lead.arms.combined)} of 10.`;

  const prefs = readPrefs(PREFS_KEY, { query: lead.file, against: "shuffle" as Arm });
  const select = $<HTMLSelectElement>("#query");
  select.replaceChildren(...data.queries.map((q) => new Option(label(q), q.file)));
  select.value = data.queries.some((q) => q.file === prefs.query) ? prefs.query : lead.file;
  const radios = [...document.querySelectorAll<HTMLInputElement>("input[name=against]")];
  const against = prefs.against === "rename" ? "rename" : "shuffle";
  radios.forEach((r) => { r.checked = r.value === against; });

  const current = () => data.queries.find((q) => q.file === select.value)!;
  const currentAgainst = () => (radios.find((r) => r.checked)?.value === "rename" ? "rename" : "shuffle") as Arm;
  let shown = 10;

  const update = () => {
    const q = current(), b = currentAgainst();
    $("#file").textContent = q.file;
    drawTape($("#tape"), q, shown, ["combined", b]);
    const fc = failures(q.arms.combined), fb = failures(q.arms[b]);
    const d = (fc - fb) / 10;
    $("#result").textContent = `Shuffle then rename failed ${fc} of 10; ${ARM_LABEL[b].toLowerCase()} failed ${fb} of 10. Difference ${fmt(d)} failure share${d === 0 ? ", no change" : d < 0 ? ", the combined arm failed less" : ", the combined arm failed more"}.`;
    drawChart(data, q.file);
    drawCalls(q);
    writePrefs(PREFS_KEY, { query: q.file, against: b });
  };

  const playstate = $("#playstate");
  const playback = new Playback(11, 300, (i) => { shown = i; update(); }, (s) => { playstate.textContent = s; });
  select.addEventListener("change", () => { playback.pause(); shown = 10; update(); });
  radios.forEach((r) => r.addEventListener("change", update));
  $("#play").addEventListener("click", () => { if (shown >= 10) playback.jump(0); playback.play(); });
  $("#reset").addEventListener("click", () => { playback.pause(); playback.jump(10); });
  $("#export").addEventListener("click", () => {
    const q = current(), b = currentAgainst();
    downloadJson(`mariposa-comparison-${q.name}.json`, {
      query_file: q.file,
      compare: ["combined", b],
      failures: { combined: failures(q.arms.combined), [b]: failures(q.arms[b]) },
      mutants_per_arm: 10,
      d: (failures(q.arms.combined) - failures(q.arms[b])) / 10,
      verdicts: { combined: q.arms.combined.map((c) => c.verdict), [b]: q.arms[b].map((c) => c.verdict) },
      source_run: data.source_run,
    }, data, ["C1", "C3"]);
  });
  update();
}

async function start(): Promise<void> {
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as Data;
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
