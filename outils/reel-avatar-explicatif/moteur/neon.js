// Look « neon » (cfg.look = "neon"). Même principe que Reel : seek(t) dessine l'image exacte de l'instant t.
const outExpo = (s, k = 11.6) => 1 - Math.exp(-k * Math.max(0, s)); // onde de choc : 206, 338, 432, 484, 522 px sur 5 images (v14, 9,37 s)
const RMAX = 600;
// transitions propres à ce look ; durée pendant laquelle l'ancien plan reste visible (figé) après p.t
const NTR = { tessons: 15 * F, tombe: 11 * F, glisse: 7 * F, lavage: 6 * F, iris: 6 * F, pousse: 10 * F, gel: 6 * F };
class ReelNeon extends Reel {
  constructor(racine, cfg) {
    super(racine, { accent: 'citron', ...cfg }); racine.classList.add('neon');
    const g = racine.querySelector('.grille'); g.insertAdjacentHTML('beforebegin', '<div class="ciel" data-c="nuit"></div><div class="ciel" data-c="aube"></div>');
    this.ciel = {}; racine.querySelectorAll('.ciel').forEach(c => { this.ciel[c.dataset.c] = c; const h = hasard(11), n = c.dataset.c === 'nuit';
      c.style.background = n ? 'linear-gradient(#141d51,#0c1238 40%,#090b1d 70%,#0a0910)' : 'linear-gradient(#7c5a40,#4a3530 30%,#1a1622 62%,#0a0b14)';
      if (n) c.innerHTML = `<svg width="720" height="1280">${Array.from({ length: 70 }, () => `<circle cx="${(h() * 720).toFixed(0)}" cy="${(h() * 900).toFixed(0)}" r="${(.6 + h() * 1.3).toFixed(1)}" fill="#dfe6ff" opacity="${(.2 + h() * .6).toFixed(2)}"/>`).join('')}</svg>`; });
    const ajoute = (c, avant) => { const d = document.createElement('div'); d.className = c; racine.insertBefore(d, avant); return d; };
    this.q.eclats = ajoute('eclats', this.q.sous); this.q.ondes = ajoute('fx ondes', this.q.av); this.q.derriere = ajoute('fx derriere', this.q.av); this.q.humeur = ajoute('fx humeur', this.q.fx);
    this.q.lueurs = ajoute('fx lueurs', this.q.fen); this.q.projo = ajoute('fx projo', this.q.derriere);
  }
  // le monde 720×650 est posé de y = 125 à y = 775
  majPlan(p, i, t) {
    const ent = NTR[p.transition] != null ? p.transition : '', so = NTR[p.suiv?.transition] != null ? p.suiv.transition : '', S = p.el.style;
    const gele = so && t >= p.fin - 1e-6 && t < p.fin + NTR[so] - 1e-6; super.majPlan(p, i, gele ? p.fin - 1e-3 : t); S.zIndex = ''; S.maskImage = S.webkitMaskImage = '';
    if (S.display === 'none' && so !== 'tessons') return;
    p.monde.style.transform = p.monde.style.transform.replace(/^translate\(([-\d.]+)px,\s*([-\d.]+)px\)/, (m, x, y) => `translate(${x}px,${(+y + (this.c.plein ? 0 : 125)).toFixed(2)}px)`);
    let x = 0, y = 0, z = 1, r = 0, a = 1, plus = '';
    if (ent && t < p.t + NTR[ent]) { const s = t - p.t + F, u = borne(s / NTR[ent]), k = outCubic(u);
      if (ent === 'glisse') x = 720 * (1 - k); else if (ent === 'pousse' || ent === 'tombe') { const w = ent === 'tombe' ? borne((s - .1) / .27) : u, q = 1 - (1 - w) ** 3; y = 620 * (1 - q); r = 4 * (1 - q); }
      else if (ent === 'iris') { const R = 30 + 1000 * inOutCubic(u) ** 1.2; S.clipPath = `circle(${R.toFixed(0)}px at ${p.cx ?? 360}px ${p.cy ?? 450}px)`; S.zIndex = 3; }
      else if (ent === 'tessons') a = borne(s / .2); }
    if (gele) { const s = t - p.fin + F, u = borne(s / NTR[so]);
      if (so === 'glisse') x = -720 * outCubic(u); else if (so === 'pousse') { const k = outCubic(u); z = 1 - .72 * k; x = -230 * k; y = -250 * k; a = 1 - borne((u - .45) / .5); }
      else if (so === 'tombe') { const v = Math.max(0, u - .18) / .82; y = -14 * Math.sin(Math.PI * borne(u / .3)) + 980 * v * v; r = 9 * borne(u * 2.2); S.zIndex = 4; }
      else if (so === 'lavage' || so === 'gel') a = 0;
      else if (so === 'iris') { const R = 30 + 1000 * inOutCubic(u) ** 1.2; S.maskImage = S.webkitMaskImage = `radial-gradient(circle at ${p.suiv.cx ?? 360}px ${p.suiv.cy ?? 450}px,transparent ${R.toFixed(0)}px,#000 ${(R + 1).toFixed(0)}px)`; }
      else if (so === 'tessons') return this.tessons(p, i, s); }
    else if (so === 'tessons') { this.fissure(p, t - p.fin); if (p._e) p._e.style.display = 'none'; }
    if (x || y || z !== 1 || r) S.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px) rotate(${r.toFixed(2)}deg) scale(${z.toFixed(4)})`; if (a !== 1) S.opacity = (+S.opacity * a).toFixed(3);
  }
  // éclatement : 4 images de fêlures citron, puis 28 tessons de la scène figée partent du point d'impact
  eclats(p) { if (p._t) return p._t; const h = hasard(Math.round(p.fin * 991) + 7), cx = p.suiv.cx ?? 360, cy = p.suiv.cy ?? 430, n = 14, A = Array.from({ length: n }, (_, i) => (i + .25 + h() * .5) / n * 6.283), r1 = A.map(() => 90 + h() * 90), r2 = A.map(() => 230 + h() * 110), P = (a, r) => [cx + r * Math.cos(a), cy + r * Math.sin(a)]; const T = [];
    for (let i = 0; i < n; i++) { const j = (i + 1) % n, b = A[j] + (j ? 0 : 6.283); T.push([P(A[i], 0), P(A[i], r1[i]), P(b, r1[j])], [P(A[i], r1[i]), P(A[i], r2[i]), P(b, r2[j]), P(b, r1[j])], [P(A[i], r2[i]), P(A[i], 720), P(b, 720), P(b, r2[j])]); }
    return p._t = T.map(q => ({ q, c: [q.reduce((s, k) => s + k[0], 0) / q.length, q.reduce((s, k) => s + k[1], 0) / q.length], v: .7 + h() * .9, w: (h() - .5) * 260 })); }
  fissure(p, s) { if (s < -4 * F - 1e-6 || s >= 0) { if (this.q.fis === p) { this.q.eclats.querySelector('.fis')?.remove(); this.q.fis = null; } return; } let f = this.q.eclats.querySelector('.fis'); if (!f) { f = document.createElement('div'); f.className = 'fis'; this.q.eclats.append(f); } this.q.fis = p; const u = borne((s + 5 * F) / (4 * F)), cx = p.suiv.cx ?? 360, cy = p.suiv.cy ?? 430; f.innerHTML = `<svg width="720" height="1280"><defs><clipPath id="${this.id}cf"><circle cx="${cx}" cy="${cy}" r="${390 * u}"/></clipPath></defs><g clip-path="url(#${this.id}cf)">${this.eclats(p).map(e => `<path d="M${e.q.map(k => k.map(v => v.toFixed(0)).join(' ')).join('L')}z" fill="none" stroke="${N_}" stroke-width="${1.5 + 2.5 * u}" opacity="${.5 + .5 * u}"/>`).join('')}</g></svg>`; }
  tessons(p, i, s) {
    this.q.eclats.querySelector('.fis')?.remove(); const E = this.eclats(p), cx = p.suiv.cx ?? 360, cy = p.suiv.cy ?? 430;
    if (!p._e) { p._e = document.createElement('div'); for (const e of E) { const d = document.createElement('div'), cl = p.el.cloneNode(true); d.style.cssText = `position:absolute;inset:0;clip-path:polygon(${e.q.map(k => `${k[0].toFixed(0)}px ${k[1].toFixed(0)}px`).join(',')});transform-origin:${e.c[0].toFixed(0)}px ${e.c[1].toFixed(0)}px`; cl.style.display = ''; d.append(cl); d.insertAdjacentHTML('beforeend', `<svg width="720" height="1280" style="position:absolute;inset:0"><path d="M${e.q.map(k => k.join(' ')).join('L')}z" fill="${N_}14" stroke="${N_}" stroke-width="3"/></svg>`); p._e.append(d); } this.q.eclats.append(p._e); }
    p._e.style.display = ''; p.el.style.display = 'none'; const u = s / NTR.tessons;
    [...p._e.children].forEach((d, k) => { const e = E[k], dx = e.c[0] - cx, dy = e.c[1] - cy, m = e.v * outExpo(s, 5) * 1.5; d.style.transform = `translate(${(dx * m).toFixed(1)}px,${(dy * m + 420 * s * s).toFixed(1)}px) rotate(${(e.w * outExpo(s, 4)).toFixed(1)}deg) scale(${(1 - .35 * u).toFixed(3)})`; d.style.opacity = (1 - borne((u - .45) / .55)).toFixed(3); });
  }
  majObjet(k, t) {
    const o = k.o, E = o.entree; // entrées mesurées sur ce look
    if (E === 'surgit') { k.o = { ...o, entree: 'aucune' }; super.majObjet(k, t); k.o = o; const s = t - o.t + F; if (s < .4 && k.el.style.display !== 'none') { const u = outCubic(s / .3); k.el.style.transform = `translate(0,${(560 * (1 - u)).toFixed(1)}px) ` + k.el.style.transform + ` rotate(${(6 * (1 - u)).toFixed(2)}deg)`; } }
    else if (E === 'frappe') { // tampon : fantôme à 2×, plein à 1,8×, 1,35×, posé sur la 4e image
      k.o = { ...o, entree: 'aucune' }; super.majObjet(k, t); k.o = o; const n = Math.round((t - o.t) / F); if (n < 7 && k.el.style.display !== 'none') { const z = [2, 1.8, 1.35, .96, .985, 1.01, 1][Math.max(0, n)]; k.el.style.transform += ` scale(${z})`; if (n <= 0) k.el.style.opacity = .45; } }
    else super.majObjet(k, t);
    k.el.classList.toggle('allume', o.allume != null && t >= o.allume - 1e-6 && t < (o.eteint_a ?? 1e9)); k.el.classList.toggle('alerte', o.alerte != null && t >= o.alerte - 1e-6);
    if (o.battement && t >= o.battement) { const d = t - o.battement; if (d < .4) k.el.style.transform += ` scale(${(1 + .09 * Math.exp(-d * 12)).toFixed(4)})`; }
  }
  // toutes les frappes : ondes explicites + pose des tampons
  chocs() { if (this._ch) return this._ch; const L = (this.c.effets || []).filter(f => f.type === 'onde').map(f => ({ x: 360, y: 450, r: RMAX, force: 1, ...f })); for (const p of this.plans) { for (const { o } of p.objets) if (o.entree === 'frappe' && o.onde !== false) L.push({ t: o.t + 3 * F, x: o.x, y: o.y + 125, r: 420, force: .55, couleur: o.couleur }); if (p.transition === 'tessons') L.push({ t: p.t, x: p.cx ?? 360, y: p.cy ?? 430, r: 760, force: 1 }); } return this._ch = L; }
  effets(t) {
    super.effets(t); let d = '', h = '', fond = '', z = 1; const T = `${this.id}h`; let g = '';
    this.chocs().forEach((f, i) => { const s = t - f.t; if (s < -1e-6 || s > .75) return; const c = f.couleur ? col(f.couleur) : N_, n = s + F, r = f.r * outExpo(n), op = 1 - borne((s - .1) / .5), hal = .62 * f.force * Math.exp(-s / .115);
      g += `<radialGradient id="${T}${i}"><stop stop-color="${c}" stop-opacity="${hal}"/><stop offset=".55" stop-color="${c}" stop-opacity="${hal * .5}"/><stop offset="1" stop-color="${c}" stop-opacity="0"/></radialGradient>`;
      if (hal > .01) { const o = `<circle cx="${f.x}" cy="${f.y}" r="${f.r * 1.15}" fill="url(#${T}${i})"`; fond += o + '/>'; d += o + ' opacity=".28"/>'; } d += `<circle cx="${f.x}" cy="${f.y}" r="${r.toFixed(1)}" fill="none" stroke="${c}" stroke-width="${(1.6 + 4.5 * Math.exp(-s * 9)).toFixed(2)}" opacity="${op.toFixed(3)}"/>`; z += .036 * f.force * Math.exp(-s / .06); });
    this.q.fen.style.transform = z > 1.0005 ? `scale(${z.toFixed(4)})` : '';
    for (const f of this.c.effets || []) { const s = t - f.t; if (s < -1e-6) continue; const c = f.couleur ? col(f.couleur) : N_, R = hasard(Math.round(f.t * 977) + 5);
      if (f.type === 'scan') { const D = f.duree || .9, u = s / D; if (u < 1) { const x = f.x ?? 60, y0 = f.y ?? 160, w = f.w ?? 600, H = f.h ?? 580, y = y0 + H * inOutSin(u); g += `<linearGradient id="${T}s${f.t * 1000 | 0}" x1="0" y1="0" x2="0" y2="1"><stop stop-color="${c}" stop-opacity="0"/><stop offset="1" stop-color="${c}" stop-opacity=".34"/></linearGradient>`; const k = Math.min(110, y - y0); d += `<rect x="${x}" y="${y - k}" width="${w}" height="${k}" fill="url(#${T}s${f.t * 1000 | 0})"/><rect x="${x - 10}" y="${y - 2}" width="${w + 20}" height="4" rx="2" fill="${c}" style="filter:drop-shadow(0 0 10px ${c})"/>`; } }
      if (f.type === 'vitesse' && s < .4) for (let i = 0; i < 12; i++) { const y = (f.y ?? 450) - 200 + R() * 400, l = 60 + R() * 160, x = (f.sens === 'gauche' ? 1 : -1) * (400 * R() + s * 1500 * (.6 + R())) + (f.x ?? 360); d += `<path d="M${x} ${y}h${l}" stroke="#fff" stroke-width="3" stroke-linecap="round" opacity="${.5 * (1 - s / .4)}"/>`; }
      if (f.type === 'paillettes' && s < 1.8) for (let i = 0; i < (f.n || 46); i++) { const a = -1.571 + (R() - .5) * 2.6, v = 240 + R() * 520, q = R(), w = 6 + R() * 9, x = (f.x ?? 360) + Math.cos(a) * v * (1 - Math.exp(-3 * s)) / 1.6, y = (f.y ?? 450) + Math.sin(a) * v * (1 - Math.exp(-3 * s)) / 1.6 + 480 * s * s; h += `<rect x="${-w / 2}" y="${-w / 4}" width="${w}" height="${w / 2}" fill="${[N_, N_, '#fff', '#7ea61d', '#6aa5ff'][i % 5]}" opacity="${borne((1.8 - s) * 2)}" transform="translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${(q * 360 + s * 500 * (q - .5)).toFixed(0)})"/>`; }
      if (f.type === 'pieces' && s < (f.duree || 1.6) + 1.2) for (let i = 0; i < (f.n || 34); i++) { const d = R() * (f.duree || 1.6), x = (f.x ?? 360) + (R() - .5) * (f.w ?? 460), v = R(), k = s - d; if (k < 0 || k > 1.2) continue; const y = (f.y ?? 130) + 60 * k + 620 * k * k, a = Math.cos(k * 9 + v * 6); h += `<g transform="translate(${x.toFixed(1)} ${y.toFixed(1)}) scale(${a.toFixed(2)} 1)" opacity="${borne((1.2 - k) * 4)}"><circle r="15" fill="#f5b83d" stroke="#a86a10" stroke-width="3"/><circle r="8" fill="none" stroke="#fff2b8" stroke-width="2.5"/></g>`; }
      if (f.type === 'eclats' && s < .45) for (let i = 0; i < 14; i++) { const a = i / 14 * 6.283 + .1, u = outCubic(s / .3), r0 = (f.r || 130) * (.75 + .5 * u), l = 26 * (1 - u) + 6; d += `<path d="M${(f.x ?? 360) + Math.cos(a) * r0} ${(f.y ?? 450) + Math.sin(a) * r0}L${(f.x ?? 360) + Math.cos(a) * (r0 + l)} ${(f.y ?? 450) + Math.sin(a) * (r0 + l)}" stroke="${c}" stroke-width="4" stroke-linecap="round" opacity="${1 - s / .45}"/>`; }
      if (f.type === 'pointeur' && t < (f.fin ?? 1e9)) { let q = f.chemin[0]; for (let i = 1; i < f.chemin.length; i++) { const b = f.chemin[i], u = inOutCubic((s - b[2] + (b[3] || .4)) / (b[3] || .4)); q = [mel(q[0], b[0], u), mel(q[1], b[1], u)]; } let k = 1; for (const w of f.clics || []) { k -= .18 * Math.exp(-(((s - w) / .05) ** 2)); if (s >= w && s < w + .33) { const u = outCubic((s - w) / .33); h += `<circle cx="${q[0]}" cy="${q[1]}" r="${64 * u}" fill="none" stroke="${c}" stroke-width="3.5" opacity="${1 - u}"/>`; } } h += `<g transform="translate(${q[0].toFixed(1)} ${q[1].toFixed(1)}) scale(${(1.15 * k).toFixed(3)})"><path d="M0 0V38L10 29L17 44L24 41L17 27H31z" fill="#fff" stroke="#111" stroke-width="2.5"/>${f.nom ? `<rect x="26" y="40" width="${f.nom.length * 10.5 + 20}" height="28" rx="8" fill="${f.couleur ? c : '#2d7aee'}"/><text x="36" y="60" font-size="17" font-weight="700" fill="${f.couleur ? '#12170a' : '#fff'}">${f.nom}</text>` : ''}</g>`; } }
    for (const p of this.plans) { const s = t - p.t, tr = p.transition; if (s < -1e-6 || s > .25) continue;
      if (tr === 'lavage') d += `<rect x="0" y="125" width="720" height="650" fill="#fff" opacity="${.46 * (1 - borne(s / NTR.lavage))}"/>`;
      if (tr === 'gel') { const u = borne((s + F) / NTR.gel); d += `<rect x="${720 * u}" y="110" width="9" height="670" fill="#fff" opacity="${.9 * (1 - u)}"/><rect x="${720 * u}" y="110" width="${720 * (1 - u)}" height="670" fill="#fff" opacity=".22"/>`; }
      if (tr === 'iris') d += `<circle cx="${p.cx ?? 360}" cy="${p.cy ?? 450}" r="${30 + 1000 * inOutCubic((s + F) / NTR.iris) ** 1.2}" fill="none" stroke="${N_}" stroke-width="4"/>`; }
    const svg = x => x && `<svg viewBox="0 0 720 1280">${x}</svg>`; poseHTML(this.q.lueurs, svg(fond && `<defs>${g.replaceAll('id="', 'id="f')}</defs>${fond.replaceAll('url(#', 'url(#f')}`)); poseHTML(this.q.ondes, svg((g ? `<defs>${g}</defs>` : '') + d)); poseHTML(this.q.humeur, svg(h + this.humeurs(t)));
    // bains de couleur : 7 images d'assombrissement puis montée de la nuit
    for (const n in this.ciel) this.ciel[n].style.opacity = 0; const B = this.c.bains || []; B.forEach((b, i) => { if (t < b.t) return; const e = this.ciel[b.type]; if (e) e.style.opacity = Math.max(+e.style.opacity, outCubic((t - b.t) / .4) * (1 - borne((t - (B[i + 1]?.t ?? 1e9)) / .4))); });
  }
  // réactions dessinées autour de la mascotte (jamais sur son visage)
  humeurs(t) {
    let h = '', der = '', pr = ''; const [X, Y] = this.pt || [518, 1040];
    for (const [a, b, m] of this.c.humeurs || []) { if (t < a - 1e-6 || t >= b) continue; const s = t - a, k = Math.floor(s / (2 * F));
      if (m === 'choc') for (let i = 0; i < 13; i++) { const an = -2.9 + i * .222 * 1.02, u = outCubic((s + F) / .13), r = 168 + 14 * ((i + k) % 3) + 16 * u, l = (i % 2 ? 26 : 13) * (1 - .3 * ((i + k) % 2)); h += `<path d="M${X + Math.cos(an) * r} ${Y + Math.sin(an) * r}L${X + Math.cos(an) * (r + l)} ${Y + Math.sin(an) * (r + l)}" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity="${borne((b - t) / .1)}"/>`; }
      if (m === 'gouttes') [[-104, -72, 1], [98, -50, .7]].forEach(([x, y, e], i) => { const u = (s * 1.4 + i * .3) % 1; h += `<path d="M0 -13C9 0 10 5 10 9A10 10 0 01-10 9C-10 5-9 0 0-13z" fill="#e8f3ff" stroke="#8fb4d8" stroke-width="2" opacity="${u < .8 ? 1 : 5 - 5 * u}" transform="translate(${X + x} ${Y + y + 26 * u * u}) scale(${e})"/>`; });
      if (m === 'dodo') for (let i = 0; i < 3; i++) { const u = (s * .55 + i / 3) % 1; h += `<text x="${X + 92 + 62 * u + 8 * Math.sin(u * 9)}" y="${Y - 96 - 120 * u}" font-size="${20 + 26 * u}" font-weight="800" fill="#fff" opacity="${Math.sin(Math.PI * u)}">z</text>`; }
      if (m === 'fete') { const R = hasard(31); for (let i = 0; i < 44; i++) { const an = -Math.PI + R() * Math.PI, v = 170 + R() * 190, u = outCubic(s / .7), w = 7 + R() * 7; h += `<rect width="${w}" height="${w / 2}" fill="${[N_, '#fff', '#7ea61d'][i % 3]}" opacity="${borne((1.5 - s) * 2)}" transform="translate(${X + Math.cos(an) * v * u} ${Y - 30 + Math.sin(an) * v * u + 130 * s * s}) rotate(${R() * 360 + s * 300})"/>`; } }
      if (m === 'rayons') { const o = borne(s / .2) * borne((b - t) / .15); for (let i = 0; i < 16; i++) der += `<path d="M0 0L-74 -760L74 -760z" transform="translate(${X} ${Y}) rotate(${i * 22.5 + s * 14})" fill="${N_}" opacity="${.13 * o}"/>`; der = `<defs><radialGradient id="${this.id}rm"><stop stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient><mask id="${this.id}m"><circle cx="${X}" cy="${Y}" r="470" fill="url(#${this.id}rm)"/></mask></defs><g mask="url(#${this.id}m)">${der}</g>`; }
      if (m === 'projecteur') { const o = borne(s / .23) * borne((b - t) / .15); pr = `<rect width="720" height="1280" fill="#000" opacity="${.45 * o}"/>`; der += `<defs><linearGradient id="${this.id}pj" x1="0" y1="0" x2="0" y2="1"><stop stop-color="${N_}" stop-opacity=".5"/><stop offset="1" stop-color="${N_}" stop-opacity=".1"/></linearGradient></defs><path d="M${X - 40} 0H${X + 40}L${X + 330} 1280H${X - 330}z" fill="url(#${this.id}pj)" opacity="${.7 * o}"/>`; } }
    poseHTML(this.q.derriere, der && `<svg viewBox="0 0 720 1280">${der}</svg>`); poseHTML(this.q.projo, pr && `<svg viewBox="0 0 720 1280">${pr}</svg>`); return h;
  }
  // sous-titres : la ligne est centrée d'avance, chaque mot apparaît à sa place. Opacité 0,2 / 0,55 / 0,85 / 1 et flou 7 / 4 / 1,2 / 0 px
  sousTitres(t) {
    const ph = this.mots.find(p => t >= p.mots[0][1] - 1e-6 && t < p.fin - 1e-6); if (!ph) return poseHTML(this.q.st, ''); const L = ph.mots;
    poseHTML(this.q.st, L.map(([m, d, cle], i) => { const n = Math.round((t - d) / F), sv = L[i + 1], lie = cle && sv?.[2]; if (cle && i && L[i - 1][2]) return '';
      const mot = (x, dd) => { const k = Math.round((t - dd) / F); return k < 0 ? `<span class="att">${x}</span>` : k < 3 ? `<span style="opacity:${[.22, .55, .85][k]};filter:blur(${[7, 4, 1.2][k]}px)">${x}</span>` : x; };
      let txt = mot(m, d), cadre = '', cache = ''; if (n < 0 && !cle) return `<span class="att">${m}</span>`;
      if (cle) { let j = i + 1; while (L[j]?.[2]) { if (t < L[j][1] - 1e-6) cache += ' ' + mot(L[j][0], L[j][1]); else txt += ' ' + mot(L[j][0], L[j][1]); j++; } if (n >= 2) { const k = n - 2, e = [.86, .97, 1][Math.min(2, k)], pt = [.3, .75, 1][Math.min(2, k)]; cadre = `<span class="cadre" style="position:absolute;opacity:${[.55, .9, 1][Math.min(2, k)]};transform:scaleX(${e})"><b style="left:-8px;top:-8px;transform:scale(${pt})"></b><b style="right:-8px;bottom:-8px;transform:scale(${pt})"></b></span>`; } return `<span class="cle"><span style="position:relative;display:inline-block">${cadre}${txt}</span>${cache}</span>`; }
      const gris = sv ? borne((t - sv[1]) / (3 * F)) : 0; return `<span style="${gris ? `color:color-mix(in srgb,#80838b ${Math.round(gris * 100)}%,#fff)` : ''}">${txt}</span>`; }).filter(Boolean).join(' '));
    this.q.st.style.opacity = 1;
  }
  // mascotte : toujours là, tête centrée vers x = 518 ; dérive lente, petit choc à chaque pose et à chaque mot encadré
  avatar(t) {
    const A = this.c.avatar, el = this.q.av; if (!A) return void (el.style.display = 'none'); el.style.display = ''; let i = 0; A.poses.forEach((p, k) => { if (p[0] <= t + 1e-6) i = k; });
    const P = A.poses[i], M = this.M, n0 = nomPoseDe(M, P[1]), av = i ? nomPoseDe(M, A.poses[i - 1][1]) : n0, d = t - P[0], fo = i && av !== n0 ? borne((d + F) / (3 * F)) : 1;
    for (const k in this.poses) { const e = this.poses[k].style; e.display = k === n0 || (k === av && fo < 1) ? '' : 'none'; e.opacity = k === n0 ? fo : 1; e.zIndex = k === n0 ? 2 : 1; }
    const tous = this.mots.flatMap(p => p.mots.map((m, j) => [m[1], Math.min(p.fin, p.mots[j + 1]?.[1] ?? m[1] + .35), m[2]])), W = tous.find(w => t >= w[0] && t < w[1]), cles = tous.filter(w => w[2] && w[0] <= t).pop();
    const parle = W && !A.muet_visuel ? Math.abs(Math.sin((t - W[0]) * 13)) * borne((W[1] - t) / .1) : 0, kc = cles ? Math.exp(-(t - cles[0]) * 8) * Math.sin(Math.min(1, (t - cles[0]) / .1) * Math.PI / 2) : 0, kp = i ? Math.exp(-d * 11) * Math.cos(d * 22) : 0;
    let z = (A.e || 1) * M.k.neon, x = A.x ?? 518, y = 905 + (M.dy || 0) + (A.y || 0);
    x += 11 * Math.sin(t * .7 + 1) + 5 * Math.sin(t * 1.9); y += 6 * Math.sin(t * .9) - 4 * parle - 11 * kp; z *= 1 + .035 * kc + .004 * parle; let r = 1.3 * Math.sin(t * .8) + 1.8 * kc * (i % 2 ? 1 : -1) + .9 * kp;
    for (const [a, b, g, gx, gy] of A.gros || []) { const k = outCubic((t - a) / .27) * (1 - outCubic((t - b) / .27)); z *= mel(1, g || 1.3, k); if (gx != null) x = mel(x, gx, k); if (gy != null) y += gy * k; }
    const s = t - (A.entree ?? 0); if (A.monte && s < .6) y += 400 * (1 - ressort(s + F, 11, .7)); if (n0 && M.bouche) poseHTML(this.poses[n0].lastChild, dessusVisage(M.poses[n0], W ? [.9, .15, .6, 0][Math.floor(t / (3 * F)) % 4] : 0, (t * 1000 % 2900) < 110));
    el.style.transform = `translate(${(x - 230).toFixed(2)}px,${(y - 905).toFixed(2)}px) rotate(${r.toFixed(3)}deg) scale(${z.toFixed(4)})`; this.pt = [x, y + 130];
  }
  seek(t) { this.plans.forEach((p, i) => this.majPlan(p, i, t)); this.avatar(t); this.effets(t); this.sousTitres(t); const M = (this.c.marque?.places || []).filter(k => k[0] <= t).pop(); if (M) { const s = t - M[0]; Object.assign(this.q.marque.style, { left: M[1] + 'px', top: M[2] + 'px', opacity: .92 * borne((s + F) / .13) }); } }
  sons() {
    const S = super.sons().filter(s => !(this.c.avatar && !this.c.avatar.monte && s[1] === 'souffle' && Math.abs(s[0] - ((this.c.avatar.entree ?? 0) + .1)) < .002)), p = (t, n, db = 0) => S.push([+t.toFixed(3), n, db]);
    for (const f of this.chocs()) { p(f.t, 'grave', f.force >= 1 ? 0 : -5); p(f.t, 'onde', f.force >= 1 ? 2 : -3); }
    for (const pl of this.plans) { const tr = pl.transition; if (tr === 'tessons') { p(pl.t - .32, 'montee', 0); p(pl.t, 'verre', 1); } else if (tr === 'tombe' || tr === 'pousse') p(pl.t + .1, 'souffle_haut'); else if (tr === 'glisse') p(pl.t + .06, 'souffle_haut', -1); else if (tr === 'lavage') p(pl.t, 'eclat', 3); else if (tr === 'gel') { p(pl.t, 'souffle', 0); p(pl.t + .2, 'clic', 2); } else if (tr === 'iris') p(pl.t + .08, 'souffle_long');
      for (const { o } of pl.objets) { const T = o.t; if (o.entree === 'frappe') p(T + 3 * F, 'impact', 1); if (o.entree === 'surgit' && Math.abs(T - pl.t) > .12) p(T + .1, 'souffle', 0);
        if (o.type === 'liste' && o.valide != null) o.lignes.forEach((_, i) => p(T + o.valide + i * (o.pas ?? .14), 'coche', -2)); if (o.type === 'rail') (o.valide || []).forEach(v => p(T + v, 'coche', 1)); if (o.type === 'cadran') { for (let i = 0; i < 6; i++) p(T + .15 + i * .08, 'tic', -2); p(T + .62, 'coche', 2); }
        if (o.type === 'rouleau') { const n = Math.min(16, 6 + Math.round((o.duree || .8) * 12)); for (let i = 0; i < n; i++) p(T + .05 + (o.duree || .8) * (1 - (1 - i / n) ** .42), 'tic', -4); } if (o.type === 'ruche') { p(T + .1, 'pluie_pop', 0); if (o.allume_onde != null) p(T + o.allume_onde, 'montee', -3); }
        if (o.type === 'roue') o.items.forEach((_, i) => p(T + .08 + (o.duree || .7) * i / o.items.length, 'pop', -8)); if (o.type === 'fil' || o.type === 'lasso') p(T + .1, 'fil', 0); if (o.type === 'orbite') p(T + .15, 'souffle_long', -2); if (o.type === 'tranche') { p(T, 'lame', 0); if (o.croix) p(T + 4 * F, 'lame', 0); }
        if (o.type === 'ticket') p(T + .4, 'imprime', 0); if (o.type === 'aiguille') p(T + .15, 'montee', -5); if (o.type === 'entonnoir') o.etages.forEach((_, i) => p(T + .12 + i * (o.pas || .2), 'pose', -4 + i)); if (o.type === 'semaine') Object.keys(o.cases || {}).forEach((_, i) => p(T + .28 + i * .1, 'pose', -5)); if (o.type === 'cartes') { p(T + .1, 'souffle_haut', -3); if (o.valide != null) o.cartes.forEach((_, i) => p(T + o.valide + i * .1, 'coche', -2)); }
        if (o.type === 'invite') { const v = o.vitesse || 30, n = Math.min(30, o.texte.length / 2); for (let i = 0; i < n; i++) p(T + (o.attente ?? .2) + i * 2 / v, 'touche', -3); p(T + (o.attente ?? .2) + o.texte.length / v + .15, 'clic', 1); } if (o.type === 'touches') o.touches.forEach((_, i) => p(T + (o.appui || .45) + i * .07, 'touche', 5)); if (o.type === 'papier' && o.scan != null) p(T + o.scan + .3, 'scan', 0); if (o.type === 'iso') p(T + .3, 'souffle_long', 0); if (o.type === 'podium') p(T + .1, 'grave', -4); if (o.type === 'progression') p(T + (o.bascule ?? .7) + .15, 'montee', -3);
        if (o.type === 'profil') p(T + (o.clic ?? .6), 'clic', 2); if (o.type === 'commentaires') { const d = o.attente ?? .45; for (let i = 0; i < o.mot.length; i++) p(T + d + i * .085, 'touche', 0); p(T + d + .085 * o.mot.length + .22, 'clic', 2); } if (o.type === 'message') { p(T + .1, 'notif', 0); p(T + .75, 'pop', 0); p(T + 1.15, 'coche', 0); } } }
    for (const f of this.c.effets || []) { if (f.type === 'scan') p(f.t + (f.duree || .9) / 2, 'scan', 0); if (f.type === 'vitesse') p(f.t + .1, 'souffle_haut', 1); if (f.type === 'paillettes') p(f.t, 'explosion', -4); if (f.type === 'eclats') p(f.t, 'etincelle', 0); if (f.type === 'pieces') for (let i = 0; i < 9; i++) p(f.t + .25 + i * (f.duree || 1.6) / 9, 'coche', -4); if (f.type === 'pointeur') (f.clics || []).forEach(k => p(f.t + k, 'clic', 1)); }
    for (const [a, , m] of this.c.humeurs || []) if (m === 'choc') p(a, 'etincelle', -2); else if (m === 'projecteur') p(a, 'declic', 0); else if (m === 'fete') p(a, 'explosion', -5);
    return S.filter(s => s[0] >= 0 && s[0] < this.c.duree).sort((a, b) => a[0] - b[0]);
  }
}
const nouveauReel = (racine, cfg) => cfg.look === 'neon' ? new ReelNeon(racine, cfg) : new Reel(racine, cfg);
