const { D, U, N, C, P, M, K, L, B, H } = __DADOS__;
const $ = (id) => document.getElementById(id),
  ids = Object.keys(D),
  fmt = (v, n = 2) =>
    v.toLocaleString("pt-BR", {
      minimumFractionDigits: n,
      maximumFractionDigits: n,
    }),
  pc = (r, k) => (100 * r[k]) / r.pop10;
let cur = "4314902",
  theme = "lead",
  z = 1,
  X = 0,
  Y = 0,
  start = null;
for (let k of K) $("theme").add(new Option(N[k], k));
for (let id of ids
  .slice()
  .sort((a, b) => D[a].nome.localeCompare(D[b].nome, "pt-BR"))) {
  let op = document.createElement("option");
  op.value = D[id].nome;
  op.label = id;
  $("towns").append(op);
}
function update() {
  theme = $("theme").value;
  let lead = theme === "lead";
  for (let id of ids)
    $("m" + id).setAttribute(
      "fill",
      lead ? M[D[id].classe] : P[theme][B[theme][id]],
    );
  let labels = lead
    ? [
        "Cat. ≤50%",
        "Cat. >50 a <65%",
        "Cat. 65 a <80%",
        "Cat. ≥80%",
        "Evang. ≤50%",
        "Evang. >50 a <65%",
        "Evang. 65 a <80%",
        "Evang. ≥80%",
        "Sem religião",
      ]
    : L[theme].map((l) => l + "%");
  $("legend").style.gridTemplateColumns =
    "repeat(" + (lead ? 4 : innerWidth < 560 ? 3 : 6) + ",1fr)";
  $("legend").innerHTML = labels
    .map(
      (l, i) =>
        '<div><i style="background:' +
        (lead ? Object.values(M) : P[theme])[i] +
        '"></i>' +
        l +
        "</div>",
    )
    .join("");
  $("guide").textContent = lead
    ? "A cor identifica o maior grupo declarado. Cat. = Católica Apostólica Romana. Evang. = Evangélicas. Em dois municípios, sem religião foi a opção mais frequente, abaixo de 50%."
    : "As classes variam conforme o tema. Uma estimativa de 0% não comprova ausência.";
  $("rankTitle").textContent = lead
    ? "Municípios para comparar"
    : "Maiores percentuais estimados";
  const list = lead
    ? [
        "4314902",
        "4314407",
        "4301073",
        "4305439",
        "4314209",
        ids.find((i) => D[i].nome === "Montauri"),
      ]
    : ids
        .slice()
        .sort((a, b) => pc(D[b], theme) - pc(D[a], theme))
        .slice(0, 5);
  $("ranking").innerHTML = list
    .map(
      (id) =>
        '<button class="rank" data-town="' +
        id +
        '">' +
        D[id].nome +
        (lead ? "" : " · " + fmt(pc(D[id], theme)) + "%") +
        "</button>",
    )
    .join("");
  render();
}
// Recorte e painel são dimensões independentes da interface.
let view = "groups",
  statewide = false,
  unit = "share",
  period = 1991;
const years = [1991, 2000, 2010, 2022];
const groups = ["cat", "eva", "sem", "umb", "esp", "rest", "nod"];
const branches = ["missao", "pent", "evout"];
const denoms = [
  "missao",
  "lut",
  "bat",
  "adv",
  "pent",
  "ass",
  "quad",
  "univ",
  "evout",
  "ort",
  "br",
  "tj",
  "sud",
];
const shades = { ...C, missao: "#176375", pent: "#f1a553", evout: "#c4d2d8" };
const short = {
  ...N,
  cat: "Católica romana",
  rest: "Demais religiões",
  nod: "Não sabe / sem declaração",
  missao: "Tradicionais / missão",
  pent: "Pentecostais",
  evout: "Outras / indeterminadas",
  br: "Católica brasileira",
  ort: "Católica ortodoxa",
  univ: "Universal do Reino de Deus",
};
const swatch = (k) =>
  '<i class="swatch" style="background:' + shades[k] + '"></i>';
function show(id, focus = false) {
  cur = id;
  statewide = false;
  $("msg").textContent = "";
  $("search").value = "";
  render();
  if (focus) {
    let b = $("m" + id).getBBox();
    z = 5;
    X = 440 - z * (b.x + b.width / 2);
    Y = 404 - z * (b.y + b.height / 2);
    move();
  }
}
function scope(change) {
  statewide = change;
  $("msg").textContent = "";
  $("search").value = "";
  render();
  if (change) zoom(0);
}
$("state").onclick = () => scope(true);
$("local").onclick = () => scope(false);
$("tabs").onclick = (e) => {
  if (e.target.dataset.view) {
    view = e.target.dataset.view;
    render();
  }
};
$("info").onclick = (e) => {
  if (e.target.dataset.unit) {
    unit = e.target.dataset.unit;
    render();
  }
  if (e.target.dataset.period) {
    period = Number(e.target.dataset.period);
    render();
  }
};
function render() {
  const id = statewide ? "43" : cur,
    r = statewide ? U : D[cur],
    hist = H[id];
  $("sel").setAttribute("d", statewide ? "" : $("m" + cur).getAttribute("d"));
  $("halo").setAttribute("href", "#sel");
  $("state").setAttribute("aria-pressed", statewide);
  $("local").setAttribute("aria-pressed", !statewide);
  document
    .querySelectorAll("[data-view]")
    .forEach((b) => b.setAttribute("aria-pressed", view === b.dataset.view));
  $("heading").innerHTML =
    "<h2>" +
    r.nome +
    "</h2><small>" +
    (statewide ? "Total estadual" : "IBGE " + cur) +
    " · " +
    fmt(r.pop10, 0) +
    " pessoas de 10 anos ou mais em 2022</small>";
  $("info").innerHTML =
    view === "groups" ? current(r) : historical(hist, view === "sub");
}
function current(r) {
  const k = theme === "lead" ? r.primeiro : theme;
  let dif = pc(r, k) - pc(U, k);
  let note =
    theme === "lead"
      ? "Vantagem sobre o segundo grupo de " + fmt(r.vant_pp) + " p.p."
      : statewide
        ? fmt(r[k], 0) + " pessoas no RS."
        : fmt(Math.abs(dif)) +
          " p.p. " +
          (dif > 0 ? "acima" : "abaixo") +
          " do percentual estadual.";
  let html =
    '<div class="call"><b>' +
    N[k] +
    " · " +
    fmt(pc(r, k)) +
    "%</b><br>" +
    note +
    "</div><table><thead><tr><th>Grupo em 2022</th><th>Pessoas</th><th>" +
    (statewide ? "RS" : "Local") +
    "</th>" +
    (statewide ? "" : "<th>RS</th>") +
    "</tr></thead><tbody>";
  for (const j of K.slice().sort((a, b) => r[b] - r[a])) {
    html +=
      "<tr><td>" +
      N[j] +
      '<i class="track"><i style="width:' +
      pc(r, j) +
      "%;background:" +
      C[j] +
      '"></i></i></td><td>' +
      fmt(r[j], 0) +
      "</td><td><b>" +
      fmt(pc(r, j)) +
      "%</b></td>" +
      (statewide ? "" : "<td>" + fmt(pc(U, j)) + "%</td>") +
      "</tr>";
  }
  return (
    html +
    '</tbody></table><p class="small">Não sabe · ' +
    fmt(r.ns, 0) +
    " &nbsp; / &nbsp; Sem declaração · " +
    fmt(r.sd, 0) +
    "</p>"
  );
}
function bars(hist, sub) {
  let ks = sub ? branches : groups;
  let html =
    '<div class="chart" aria-label="Distribuição percentual por censo">';
  for (let y of years) {
    let row = hist[y],
      den = row?.[sub ? "eva" : "pop10"];
    html += '<div class="barline"><strong>' + y + "</strong>";
    if (!row || (sub && y === 2022) || !den) {
      html +=
        '<div class="empty">' +
        (!row
          ? "Sem dado municipal neste Censo"
          : !den
            ? "Sem base de cálculo"
            : "Sem abertura pública por vertente") +
        "</div></div>";
      continue;
    }
    html += '<div class="stack">';
    for (let k of ks) {
      const v = (row[k] / den) * 100,
        label = N[k] + " · " + fmt(v) + "% · " + fmt(row[k], 0) + " pessoas";
      html +=
        '<span aria-label="' +
        label +
        '" title="' +
        label +
        '" style="flex:' +
        row[k] +
        " 1 0;background:" +
        shades[k] +
        ";color:" +
        (["eva", "pent", "evout", "rest"].includes(k) ? "#102d39" : "white") +
        '">' +
        (v >= 15 ? fmt(v, 1) + "%" : "") +
        "</span>";
    }
    html += "</div></div>";
  }
  html += "</div>";
  if (sub)
    html +=
      '<div class="key">' +
      branches
        .map((k) => "<span>" + swatch(k) + short[k] + "</span>")
        .join("") +
      "</div>";
  return html;
}
function historical(hist, sub) {
  const rows = sub ? denoms : groups,
    cols = sub ? [1991, 2000, 2010] : years;
  let html =
    "<h3>" +
    (sub
      ? "Composição do grupo evangélico"
      : "Distribuição por grupo religioso") +
    "</h3><small>" +
    (sub
      ? "Barras em % das pessoas evangélicas de 10 anos ou mais."
      : "Barras em % de toda a população de 10 anos ou mais.") +
    "</small>" +
    bars(hist, sub);
  if (sub && !cols.some((y) => hist[y]))
    return (
      html +
      '<div class="call">O município só tem dados próprios em 2022. A tabela pública desse Censo não separa as denominações cristãs.</div>'
    );
  html +=
    '<div class="flex options"><b>' +
    (sub ? "Vertentes e denominações" : "Todos os grupos") +
    '</b><div class="switch"><button data-unit="share" aria-pressed="' +
    (unit === "share") +
    '">% de 10+</button><button data-unit="count" aria-pressed="' +
    (unit === "count") +
    '">Pessoas</button></div></div>';
  const share = unit === "share";
  html +=
    '<table class="hist"><thead><tr><th>' +
    (share ? "% da população 10+" : "Estimativas") +
    "</th>" +
    cols.map((y) => "<th>" + y + "</th>").join("") +
    "</tr></thead><tbody>";
  for (let k of rows) {
    const branch = branches.includes(k),
      nested = ["lut", "bat", "adv", "ass", "quad", "univ"].includes(k);
    html +=
      '<tr class="' +
      (branch ? "branch" : nested ? "nested" : "") +
      '"><td title="' +
      N[k] +
      '">' +
      (!sub || branch ? swatch(k) : "") +
      short[k] +
      "</td>";
    for (let y of cols) {
      const r = hist[y];
      html += r
        ? '<td title="' +
          N[k] +
          " · " +
          fmt(r[k], 0) +
          " pessoas · " +
          fmt(pc(r, k), 3) +
          '%">' +
          (share ? fmt(pc(r, k), sub ? 3 : 2) : fmt(r[k], 0)) +
          "</td>"
        : "<td>—</td>";
    }
    html += "</tr>";
  }
  html +=
    '<tr class="base"><td>Total de 10+</td>' +
    cols
      .map((y) => "<td>" + (hist[y] ? fmt(hist[y].pop10, 0) : "—") + "</td>")
      .join("") +
    "</tr></tbody></table>";
  if (!sub) {
    const valid = years.filter((y) => hist[y] && y < 2022);
    if (valid.length) {
      let startYear = valid.includes(period) ? period : valid[0];
      html +=
        '<div class="options flex"><b>Variação até 2022 em p.p.</b><div class="switch">' +
        valid
          .map(
            (y) =>
              '<button data-period="' +
              y +
              '" aria-pressed="' +
              (y === startYear) +
              '">' +
              y +
              "</button>",
          )
          .join("") +
        "</div></div>";
      html +=
        '<div class="changes">' +
        groups
          .map((k) => {
            let diff = pc(hist[2022], k) - pc(hist[startYear], k);
            return (
              "<div>" +
              swatch(k) +
              short[k] +
              "<b>" +
              (diff > 0 ? "+" : "") +
              fmt(diff) +
              "</b></div>"
            );
          })
          .join("") +
        "</div>";
    }
    html +=
      '<p class="small">Demais religiosidades reúne os grupos restantes, inclusive tradições indígenas. As classificações variam entre os censos.</p>';
  } else {
    html +=
      '<p class="small">A tabela usa toda a população de 10 anos ou mais. As linhas recuadas fazem parte dos subtotais em destaque. A Universal é uma denominação, sem representar todo o segmento neopentecostal.</p><p class="small">Em 2022, a tabela pública não separa as denominações. O IBGE considera as subdivisões evangélicas dos microdados de acesso controlado incompatíveis com 2010.</p>';
  }
  if (!statewide)
    html +=
      '<p class="small">Limites municipais da época de cada Censo. Mudanças de limite podem afetar a série. O traço indica ausência de dado próprio.</p>';
  return html;
}

function move() {
  X = Math.max(880 * (1 - z), Math.min(0, X));
  Y = Math.max(808 * (1 - z), Math.min(0, Y));
  $("world").setAttribute(
    "transform",
    "translate(" + X + " " + Y + ") scale(" + z + ")",
  );
  let len = z <= 2 ? 100 : z <= 5 ? 50 : z <= 10 ? 20 : 10;
  $("bar").textContent = len + " km";
  $("bar").style.width = len * z * $("map").getScreenCTM().a + "px";
}
function zoom(a, x = 440, y = 404) {
  let v = Math.min(20, Math.max(1, z * a));
  X = x - ((x - X) * v) / z;
  Y = y - ((y - Y) * v) / z;
  z = v;
  move();
}
$("plus").onclick = () => zoom(1.6);
$("minus").onclick = () => zoom(1 / 1.6);
$("reset").onclick = () => zoom(0);
$("theme").onchange = update;
const svg = $("map"),
  tip = $("tip");
svg.onpointerdown = (e) => {
  start = [e.clientX, e.clientY, X, Y, e.target.dataset.id];
  svg.setPointerCapture(e.pointerId);
  tip.hidden = true;
};
svg.onpointermove = (e) => {
  if (start) {
    let a = svg.getScreenCTM().a;
    X = start[2] + (e.clientX - start[0]) / a;
    Y = start[3] + (e.clientY - start[1]) / a;
    move();
    return;
  }
  let r = D[e.target.dataset.id];
  tip.hidden = !r;
  if (r) {
    let k = theme === "lead" ? r.primeiro : theme;
    tip.innerHTML =
      "<b>" + r.nome + "</b><br>" + N[k] + " · " + fmt(pc(r, k)) + "%";
    tip.style.left =
      Math.max(0, Math.min(innerWidth - tip.offsetWidth - 8, e.clientX + 14)) +
      "px";
    tip.style.top =
      Math.min(innerHeight - tip.offsetHeight - 8, e.clientY + 15) + "px";
  }
};
svg.onpointerup = (e) => {
  if (
    start &&
    start[4] &&
    Math.hypot(e.clientX - start[0], e.clientY - start[1]) < 5
  )
    show(start[4]);
  start = null;
};
svg.onpointercancel = () => (start = null);
svg.onpointerleave = () => (tip.hidden = true);
$("ranking").onclick = (e) => {
  if (e.target.dataset.town) show(e.target.dataset.town, true);
};
const norm = (s) =>
  s
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .trim()
    .toLowerCase();
function find() {
  let q = norm($("search").value);
  let id = ids.find((i) => norm(D[i].nome) === q || i === q);
  if (id) show(id, true);
  else if (!q) $("msg").textContent = "";
  else
    $("msg").textContent =
      "Digite o nome completo ou selecione um município da lista.";
}
$("go").onclick = find;
$("search").oninput = (e) => {
  if (e.inputType == null && e.target.value) find();
};
$("search").onkeydown = (e) => {
  if (e.key === "Enter") find();
};
window.onresize = move;
update();
move();
