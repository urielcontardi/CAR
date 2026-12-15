const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const nf = n => (n == null ? "—" : Number(n).toLocaleString("pt-BR"));
async function api(url, opt) {
  const r = await fetch(url, opt); let j = null; try { j = await r.json(); } catch (e) {}
  if (!r.ok) throw new Error((j && (j.erro || (typeof j.detail === "string" ? j.detail : JSON.stringify(j.detail)))) || ("HTTP " + r.status));
  return j;
}
function tabela(cols, rows, linkCol) {
  const li = linkCol ? cols.indexOf(linkCol) : -1;
  return `<div class="tbl-wrap" tabindex="0" role="region" aria-label="Tabela de resultados"><table class="tbl"><thead><tr>${cols.map(c => `<th scope="col">${esc(c)}</th>`).join("")}</tr></thead><tbody>` +
    rows.map(r => `<tr>${r.map((v, i) => `<td>${i === li ? `<a href="/imovel/${encodeURIComponent(v)}">${esc(v)}</a>` : esc(typeof v === "number" && !Number.isInteger(v) ? v.toFixed(2) : v)}</td>`).join("")}</tr>`).join("") + `</tbody></table></div>`;
}
let _maps = {};
function mapa(id, fc, opts = {}) {
  if (_maps[id]) { _maps[id].remove(); delete _maps[id]; }
  const m = new maplibregl.Map({ container: id, style: "https://tiles.openfreemap.org/styles/positron", center: [-55, -12], zoom: 3, attributionControl: { compact: true } });
  _maps[id] = m; m.addControl(new maplibregl.NavigationControl({ showCompass: false }));
  m.on("load", () => {
    m.addSource("im", { type: "geojson", data: fc });
    m.addLayer({ id: "f", type: "fill", source: "im", paint: { "fill-color": "#1351b4", "fill-opacity": 0.35 } });
    m.addLayer({ id: "l", type: "line", source: "im", paint: { "line-color": "#0c326f", "line-width": 1.2 } });
    const b = new maplibregl.LngLatBounds(); let any = false;
    const walk = c => typeof c[0] === "number" ? (b.extend(c), any = true) : c.forEach(walk);
    fc.features.forEach(f => f.geometry && walk(f.geometry.coordinates));
    if (any) m.fitBounds(b, { padding: 30, maxZoom: opts.maxZoom || 14, duration: 0 });
    if (opts.click !== false) {
      m.on("click", "f", e => { const p = e.features[0].properties; new maplibregl.Popup().setLngLat(e.lngLat).setHTML(`<a href="/imovel/${encodeURIComponent(p.cod_imovel)}">${esc(p.cod_imovel)}</a><br>${esc(p.municipio)} · ${esc(p.area_ha)} ha`).addTo(m); });
      m.on("mouseenter", "f", () => m.getCanvas().style.cursor = "pointer"); m.on("mouseleave", "f", () => m.getCanvas().style.cursor = "");
    }
  });
  return m;
}
