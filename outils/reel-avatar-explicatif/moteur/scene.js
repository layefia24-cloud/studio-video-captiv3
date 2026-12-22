// Moteur : seek(t) dessine l'image exacte de l'instant t (aucune horloge, donc rendu reproductible).
let UID = 0;
class Reel {
  constructor(racine, cfg) {
    this.c = cfg; this.M = MASCOTTES[cfg.mascotte] || MASCOTTES.neutre; this.id = 'r' + UID++; this.e = racine; racine.className = 'reel' + (cfg.plein ? ' plein' : ''); racine.style.setProperty('--accent', col(cfg.accent)); racine.style.setProperty('--dit', cfg.dit === 'blanc' ? '#fff' : '#7d7d7d');
    if (cfg.fond) racine.style.background = cfg.fond;
    racine.innerHTML = `<div class="grille"></div><div class="halo"></div><div class="fenetre"></div><div class="fx dessous"></div><div class="avatar"><div class="lueur"></div></div><div class="fx dessus"></div><div class="st"></div><div class="marque"></div><svg width="0" height="0" style="position:absolute"><defs></defs></svg>`;
    const q = s => racine.querySelector(s); this.q = { halo: q('.halo'), fen: q('.fenetre'), sous: q('.dessous'), av: q('.avatar'), fx: q('.dessus'), st: q('.st'), marque: q('.marque'), defs: q('defs') };
    this.plans = (cfg.plans || []).map((p, i, A) => {
      const el = document.createElement('div'); el.className = 'plan'; el.innerHTML = '<div class="monde"></div>'; this.q.fen.append(el);
      if (p.decor) el.firstChild.innerHTML = `<svg class="decor" viewBox="0 0 720 650" preserveAspectRatio="xMidYMid slice">${DECORS[p.decor](p)}</svg>`;
      const objets = (p.objets || []).map((o, k) => { const d = document.createElement('div'), m = OBJETS[o.type](o); d.className = 'obj'; d.innerHTML = `<div class="c">${m.html}</div>`; el.firstChild.append(d); return { o: { t: p.t, x: 360, y: 325, ...o }, el: d, m, k, f: this.flou() }; });
      return { ...p, fin: A[i + 1]?.t ?? cfg.duree, suiv: A[i + 1], el, monde: el.firstChild, objets, f: this.flou() };
    });
    this.mots = (cfg.phrases || []).map((ph, i, A) => ({ ...ph, fin: Math.min(ph.fin ?? 1e9, A[i + 1]?.mots[0][1] ?? cfg.duree) }));
    this.poses = {}; for (const n of new Set((cfg.avatar?.poses || []).map(p => nomPoseDe(this.M, p[1])))) { const p = this.M.poses[n], d = document.createElement('div'); d.className = 'pose'; d.style.cssText = `width:${p.w}px;height:${p.h}px;transform:translate(${230 - p.cx * p.s}px,${p.y}px) scale(${p.s});${p.s === 1.3 ? "filter:none" : ""}`; d.innerHTML = `<img src="${DOSSIER_MASCOTTE}${this.M.dossier}${n}${this.M.ext}" alt=""><svg viewBox="0 0 ${p.w} ${p.h}"></svg>`; this.q.av.append(d); this.poses[n] = d; }
    if (cfg.marque) poseHTML(this.q.marque, cfg.marque.texte);
  }
  flou() { const id = this.id + 'f' + (this.nf = (this.nf || 0) + 1); this.q.defs.insertAdjacentHTML('beforeend', `<filter id="${id}" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="0"/></filter>`); return { id, g: this.q.defs.lastChild.firstChild }; }
  filtre(el, f, x, y, plus = '') { x = +x.toFixed(1); y = +y.toFixed(1); f.g.setAttribute('stdDeviation', `${x} ${y}`); el.style.filter = (x || y ? `url(#${f.id})` : '') + plus; }
  // --- objets : entrée et sortie
  majObjet(k, t) {
    const o = k.o, s = t - o.t, vis = s >= -1e-6 && t < (o.fin ?? 1e9) + .27; k.el.style.display = vis ? '' : 'none'; if (!vis) return;
    let x = o.x, y = o.y, z = o.e || 1, r = o.rot || 0, a = 1, fx = 0, fy = 0, rx = 0, sat = '';
    const E = o.entree ?? 'ressort', cl = u => 1 - borne(u);
    if (E === 'ressort') { const u = ressort(s + F, 15, .66); z *= .55 + .45 * u; a = borne((s + F) / .1); }
    else if (E === 'montee') { const u = outCubic((s + F) / .3); y += 260 * (1 - u); fy = 22 * cl((s + F) / .2); a = borne((s + F) / .1); }
    else if (E === 'tampon') { const u = borne((s + F) / (3 * F)); z *= mel(3.4, 1, u ** .7) * (1 + .05 * Math.sin(borne((s - 2 * F) / .16) * Math.PI)); a = borne(.35 + u); fx = fy = 9 * (1 - u); }
    else if (E === 'chute') { const u = ressort(s, 13, .62); y -= 430 * (1 - u); r += (o.k ?? (k.k % 2 ? -1 : 1)) * 34 * (1 - u); fy = 14 * cl(s / .16); }
    else if (E === 'gauche' || E === 'droite') { const d = E === 'gauche' ? -1 : 1, u = outCubic((s + F) / .3); x += d * 560 * (1 - u); fx = 30 * cl((s + F) / .2); }
    else if (E === 'bascule') { rx = 92 * (1 - ressort(s + F, 13, .7)); }
    else if (E === 'fondu') { a = borne((s + F) / .13); fx = fy = 5 * (1 - a); }
    const f = t - (o.fin ?? 1e9);
    if (f >= 0) { const S = o.sortie || 'fondu', u = borne((f + F) / .23), v = u * u;
      if (S === 'recul') { z *= 1 - .45 * v; y -= 190 * v; a *= 1 - v; fx = fy = 8 * v; }
      else if (S === 'monte') { y -= 520 * v; fy = 32 * v; a *= 1 - v ** 3; }
      else if (S === 'gauche' || S === 'droite') { x += (S === 'gauche' ? -1 : 1) * 720 * v; fx = 40 * v; }
      else if (S === 'chute') { y += 820 * v; r += (k.k % 2 ? -26 : 26) * v; }
      else if (S === 'bascule') rx = -92 * v; else { a *= 1 - u; fx = fy = 5 * u; } }
    if (o.vers2) { const u = inOutCubic((t - o.vers2.t) / (o.vers2.d || .45)); x = mel(x, o.vers2.x ?? x, u); y = mel(y, o.vers2.y ?? y, u); z = mel(z, o.vers2.e ?? z, u); r = mel(r, o.vers2.rot ?? r, u); }
    if (o.derive !== 0) { const i = k.k * 1.7; x += 3.5 * Math.sin(t * .9 + i); y += 5 * Math.sin(t * 1.25 + i * 2); r += .5 * Math.sin(t * .8 + i); z *= 1 + .012 * Math.min(4, Math.max(0, s)); }
    if (o.tremble && t >= o.tremble[0] && t < o.tremble[1]) { x += 7 * Math.sin(t * 95); r += 1.3 * Math.sin(t * 80); }
    if (o.grise && t >= o.grise) sat = ` saturate(${1 - borne((t - o.grise) / .2) * .9}) brightness(${1 - .45 * borne((t - o.grise) / .2)})`;
    k.el.style.transform = `translate(${x.toFixed(2)}px,${y.toFixed(2)}px) ${rx ? `perspective(900px) rotateX(${rx.toFixed(2)}deg) ` : ''}rotate(${r.toFixed(3)}deg) scale(${Math.max(.001, z).toFixed(4)})`; k.el.style.opacity = a.toFixed(3); k.el.style.zIndex = o.z || 0;
    this.filtre(k.el, k.f, fx, fy, sat); k.m.maj?.(k.el, s);
  }
  // --- transitions entre plans. d = durée totale, mesurée sur les références
  static TR = { balayage: 7 * F, recul: 8 * F, zoom: 10 * F, reflet: 5 * F, fouette: 7 * F, bascule: 6 * F, emboite: 8 * F, fondu: 4 * F, coupe: 0 };
  majPlan(p, i, t) {
    const T = Reel.TR, ent = p.transition || 'coupe', de = T[ent] ?? 0, so = p.suiv?.transition || 'coupe', ds = p.suiv ? T[so] ?? 0 : 0;
    const a0 = i ? p.t - de / 2 : 0, b0 = p.suiv ? p.fin + ds / 2 : 1e9, vis = t >= a0 - 1e-6 && t < b0 - 1e-6; p.el.style.display = vis ? '' : 'none'; if (!vis) return;
    let x = 0, y = 0, z = 1, a = 1, fx = 0, fy = 0, rx = 0, clip = '';
    const u = i && de ? (t - a0 + F / 2) / de : 1, v = p.suiv && ds ? (t - (p.fin - ds / 2) + F / 2) / ds : 0, H = 650;
    if (u < 1) { const k = inOutCubic(u), fl = Math.sin(Math.PI * borne(u));
      if (ent === 'balayage') { y = H * 1.05 * (1 - k); fy = 42 * fl; } else if (ent === 'recul') { y = 330 * (1 - outCubic(u)); a = borne(u * 2.5); fy = 24 * (1 - u); }
      else if (ent === 'zoom') { z = mel(.55, 1, k); a = borne((u - .35) / .35); fx = fy = 8 * fl; } else if (ent === 'reflet') clip = `inset(0 ${100 * (1 - k)}% 0 0)`;
      else if (ent === 'fouette') { x = 760 * (1 - k); fx = 60 * fl; } else if (ent === 'bascule') { rx = 90 * (1 - borne((u - .5) * 2)); a = u > .5 ? 1 : 0; }
      else if (ent === 'emboite') { a = borne(u * 3); } else if (ent === 'fondu') a = borne(u); }
    if (v > 0) { const k = inOutCubic(v), fl = Math.sin(Math.PI * borne(v));
      if (so === 'balayage') { y = -H * 1.05 * k; fy = 42 * fl; } else if (so === 'recul') { z = 1 - .4 * k; y = -230 * k; a = 1 - borne((v - .3) / .7); fx = fy = 7 * v; }
      else if (so === 'zoom') { z = mel(1, 3.2, k); a = 1 - borne((v - .4) / .35); fx = fy = 9 * fl; } else if (so === 'fouette') { x = -760 * k; fx = 60 * fl; }
      else if (so === 'bascule') { rx = -90 * borne(v * 2); a = v < .5 ? 1 : 0; } else if (so === 'emboite') { z = mel(1, .36, outCubic(v)); y = -20 * k; a = 1 - borne((v - .8) / .2); } else if (so === 'fondu') a = 1 - v; }
    p.el.style.transform = `perspective(1200px) translate(${x.toFixed(1)}px,${y.toFixed(1)}px) rotateX(${rx.toFixed(1)}deg) scale(${z.toFixed(4)})`; p.el.style.opacity = borne(a).toFixed(3); p.el.style.clipPath = clip; this.filtre(p.el, p.f, fx, fy);
    // caméra : clés {t, z, x, y, d} ; x,y = point du monde ramené au centre
    let c = { z: 1, x: 360, y: 325 }; for (const k of p.camera || []) { if (t < k.t) break; const w = inOutCubic((t - k.t) / (k.d || .5)); c = { z: mel(c.z, k.z ?? c.z, w), x: mel(c.x, k.x ?? c.x, w), y: mel(c.y, k.y ?? c.y, w) }; }
    const zz = c.z * (1 + .008 * Math.min(5, Math.max(0, t - p.t))); let sx = 0, sy = 0; for (const f of this.c.effets || []) if (f.type === 'secousse' && t >= f.t && t < f.t + .3) { const m = (f.force || 14) * (1 - (t - f.t) / .3); sx += m * Math.sin(t * 110); sy += m * Math.cos(t * 90); }
    p.monde.style.transform = `translate(${(360 + sx).toFixed(2)}px,${((this.c.plein ? 655 : 325) + sy).toFixed(2)}px) scale(${zz.toFixed(4)}) translate(${-c.x.toFixed(2)}px,${-c.y.toFixed(2)}px)`;
    p.monde.querySelectorAll('.decor [data-couche]').forEach(g => { const k = +g.dataset.couche; g.setAttribute('transform', `translate(${((c.x - 360) * k + Math.sin(t * .5) * 5 * k).toFixed(2)} ${((c.y - 325) * k).toFixed(2)})`); });
    p.objets.forEach(k => this.majObjet(k, t));
  }
  // --- effets plein cadre (coordonnées 720×1280)
  effets(t) {
    let d = '', h = '';
    for (const f of this.c.effets || []) { const s = t - f.t; if (s < -1e-6) continue; const x = f.x ?? 360, y = f.y ?? 650, c = col(f.couleur || 'bleu'), R = hasard(Math.round(f.t * 977) + 3);
      if (f.type === 'anneau' && s < 8 * F) { const u = outCubic((s + F) / (8 * F)); d += `<circle cx="${x}" cy="${y}" r="${(f.r || 190) * u}" fill="none" stroke="${f.couleur ? c : '#fff'}" stroke-width="${7 * (1 - u) + 1}" opacity="${1 - u ** 3}"/>`; }
      if (f.type === 'flash' && s < 5 * F) h += `<rect width="720" height="1280" fill="#fff" opacity="${.42 * (1 - s / (5 * F))}"/>`;
      if (f.type === 'reflet' && s < .3) { const u = s / .3; h += `<g clip-path="inset(330px 0 300px 0)"><path d="M${-300 + 1200 * u} 330h110l-240 650h-110z" fill="#fff" opacity="${.42 * Math.sin(Math.PI * borne(u + .08))}"/></g>`; }
      if (f.type === 'confettis' && s < 2.2) for (let i = 0; i < (f.n || 60); i++) { const a = R() * 6.283, v = 260 + R() * 620, g = 6 + R() * 13, q = R(), px = x + Math.cos(a) * v * (1 - Math.exp(-3 * s)) / 1.7, py = y + Math.sin(a) * v * (1 - Math.exp(-3 * s)) / 1.7 + 240 * s * s; h += `<rect x="${-g / 2}" y="${-g / 2}" width="${g}" height="${g}" fill="${Object.values(COUL)[Math.floor(q * 7)]}" opacity="${borne((2.2 - s) * 1.6)}" transform="translate(${px.toFixed(1)} ${py.toFixed(1)}) rotate(${(q * 360 + s * 300 * (q - .5)).toFixed(0)}) scale(${(.35 + .65 * Math.abs(Math.cos(s * 5 + q * 6))).toFixed(2)} 1)"/>`; }
      if (f.type === 'etincelles' && s < .6) for (let i = 0; i < 26; i++) { const a = R() * 6.283, v = 120 + R() * 280, u = outCubic(s / .5), r0 = v * u, r1 = r0 - 30 * (1 - u); h += `<path d="M${x + Math.cos(a) * r0} ${y + Math.sin(a) * r0}L${x + Math.cos(a) * r1} ${y + Math.sin(a) * r1}" stroke="${f.couleur ? c : '#ffd27a'}" stroke-width="4" stroke-linecap="round" opacity="${1 - s / .6}"/>`; }
      if (f.type === 'bris' && s < .8) for (let i = 0; i < 28; i++) { const a = R() * 6.283, v = 200 + R() * 620, g = 16 + R() * 44, q = R(); h += `<path d="M0 ${-g}L${g * .6} ${g * .4}L${-g * .7} ${g * .5}z" fill="#dbe9ff" opacity="${.75 * (1 - s / .8)}" transform="translate(${x + Math.cos(a) * v * s} ${y + Math.sin(a) * v * s + 900 * s * s}) rotate(${q * 360 + 420 * s})"/>`; }
      if (f.type === 'fissure' && s < (f.duree || .6)) { const u = borne((s + F) / .1); for (let i = 0; i < 9; i++) { let a = i * .7 + R() * .4, px = x, py = y, p = `M${x} ${y}`; for (let k = 0; k < 5; k++) { a += (R() - .5) * .9; px += Math.cos(a) * 46 * u; py += Math.sin(a) * 46 * u; p += `L${px} ${py}`; } d += `<path d="${p}" stroke="#fff" stroke-width="3" fill="none" opacity=".85"/>`; } }
      if (f.type === 'particules' && s < 1) for (let i = 0; i < 90; i++) { const w = f.w || 420, q = R(), px = x - w / 2 + q * w, py = y - 90 + R() * 180, r = R(), k = Math.max(0, s - q * .45); if (k > 0) h += `<rect x="${px + 260 * k * r}" y="${py - 240 * k * r}" width="${7 * (1 - k)}" height="${7 * (1 - k)}" fill="${c}" opacity="${borne(1 - k * 1.7)}"/>`; }
      if (f.type === 'curseur' && t < (f.fin ?? 1e9)) { let q = f.chemin[0]; for (let i = 1; i < f.chemin.length; i++) { const b = f.chemin[i], u = inOutCubic((s - b[2] + (b[3] || .45)) / (b[3] || .45)); q = [mel(q[0], b[0], u), mel(q[1], b[1], u)]; } let z = 1; for (const k of f.clics || []) { z -= .2 * Math.exp(-(((s - k) / .05) ** 2)); if (s >= k && s < k + .23) { const u = outCubic((s - k) / .23); h += `<circle cx="${q[0]}" cy="${q[1]}" r="${46 * u}" fill="none" stroke="#fff" stroke-width="4" opacity="${1 - u}"/>`; } } h += `<path d="M0 0V38L10 29L17 44L24 41L17 27H31z" fill="#fff" stroke="#111" stroke-width="2.5" transform="translate(${q[0]} ${q[1]}) scale(${1.25 * z})"/>`; }
      if (f.type === 'arc' && s < (f.duree || 1.2)) { const x2 = f.x2, y2 = f.y2, u = inOutCubic(s / .4); d += `<path d="M${x} ${y}Q${(x + x2) / 2} ${Math.min(y, y2) - 150} ${x2} ${y2}" pathLength="1" stroke-dasharray="1" stroke-dashoffset="${1 - u}" fill="none" stroke="${c}" stroke-width="5" stroke-linecap="round" style="filter:drop-shadow(0 0 8px ${c})"/>`; }
    }
    poseHTML(this.q.sous, d && `<svg viewBox="0 0 720 1280">${d}</svg>`); poseHTML(this.q.fx, h && `<svg viewBox="0 0 720 1280">${h}</svg>`);
    const H = (this.c.halos || []).filter(k => k.t <= t).pop(); if (H) { const c = col(H.couleur); this.q.halo.style.background = `radial-gradient(closest-side,${c},transparent)`; this.q.halo.style.opacity = H.couleur === 'aucun' ? 0 : (H.force || .24) * outCubic((t - H.t) / .3) * (1 + .1 * Math.sin(t * 2.5)); } else this.q.halo.style.opacity = 0;
  }
  // --- sous-titres : un mot = flou 1 image, net à 3 ; cadre de sélection fermé en 200 ms ; sortie en 2 images
  sousTitres(t) {
    const ph = this.mots.find(p => t >= p.mots[0][1] - 1e-6 && t < p.fin - 1e-6); if (!ph) return poseHTML(this.q.st, '');
    const L = ph.mots, h = L.map(([m, d, cle], i) => { const n = Math.round((t - d) / F); if (n < 0) return ''; const suiv = L[i + 1], vif = cle || !suiv || t < suiv[1] - F - 1e-6; // un mot encadré reste gras jusqu'à la fin
      const a = n === 0 ? .55 : n === 1 ? .85 : 1, fl = n === 0 ? 5 : n === 1 ? 1.4 : 0, dy = n === 0 ? 5 : n === 1 ? 2 : 0; let cadre = '';
      if (cle && n >= 2) { const k = n - 2, poi = borne((k + 1) / 2), hz = borne(k / 2), vt = borne((k - 2) / 2), o = k >= 4 ? 1 : 0; cadre = `<span class="cadre" style="position:absolute;z-index:-1;${o ? 'background:color-mix(in srgb,var(--accent) 24%,transparent)' : ''}"><i style="left:${50 - 50 * hz}%;width:${100 * hz}%;height:2.5px;top:0"></i><i style="left:${50 - 50 * hz}%;width:${100 * hz}%;height:2.5px;bottom:0"></i><i style="top:0;height:${100 * vt}%;width:2.5px;left:0"></i><i style="bottom:0;height:${100 * vt}%;width:2.5px;right:0"></i><b style="left:-7px;top:-7px;transform:scale(${poi})"></b><b style="right:-7px;bottom:-7px;transform:scale(${poi})"></b></span>`; }
      return `<span class="${vif ? 'vif' : 'dit'}" style="z-index:1;${n < 2 ? `opacity:${a};filter:blur(${fl}px);transform:translateY(${dy}px);` : ''}${cle ? 'margin:0 .17em' : ''}">${cadre}${m}</span>`; }).filter(Boolean).join(' ');
    poseHTML(this.q.st, h); this.q.st.style.opacity = t >= ph.fin - F - 1e-6 ? .5 : 1;
  }
  avatar(t) {
    const A = this.c.avatar, el = this.q.av; if (!A || t < A.entree - 1e-6) return void (el.style.display = 'none'); el.style.display = '';
    const s = t - A.entree, u = A.ressort ? ressort(s, 10.4, .68) : outCubic(s / .367); let y = 290 * (1 - u), P = A.poses[0]; for (const p of A.poses) if (p[0] <= t + 1e-6) P = p;
    for (const [a, b] of A.sorties || []) { if (t >= a && t < b) y += 330 * inOutCubic((t - a) / .27); else if (t >= b && t < b + .6) y += 330 * (1 - ressort(t - b, 12, .7)); }
    const d = t - P[0], rb = P === A.poses[0] ? 0 : 9 * Math.exp(-d * 13) * Math.cos(d * 26); let z = (A.e || 1) * this.M.k.captiv, x = A.x ?? 360; // rebond de pose : ±9 px, éteint en 7 images
    for (const [a, b, g, gx] of A.gros || []) { const k = outCubic((t - a) / .27) * (1 - outCubic((t - b) / .27)); z *= mel(1, g || 1.7, k); if (gx != null) x = mel(x, gx, k); }
    const parle = this.mots.some(p => p.mots.some(([m, w], i) => t >= w && t < Math.min(p.fin, (p.mots[i + 1]?.[1] ?? w + .32) - .05))), n = Math.floor(t / (3 * F)), ouv = parle ? [.9, .15, .6, 0][n % 4] : 0; // bouche : nouvelle forme toutes les 3 images
    const cl = (t * 1000 % 2900) < 110; const n0 = nomPoseDe(this.M, P[1]); for (const k in this.poses) this.poses[k].style.display = k === n0 ? '' : 'none'; poseHTML(this.poses[n0].lastChild, dessusVisage(this.M.poses[n0], ouv, cl));
    el.style.transform = `translate(${(x - 230).toFixed(1)}px,${(y - rb).toFixed(2)}px) scale(${z.toFixed(4)})`; this.cadreAvatar = y;
  }
  seek(t) { this.plans.forEach((p, i) => this.majPlan(p, i, t)); this.effets(t); this.avatar(t); this.sousTitres(t); const M = (this.c.marque?.places || []).filter(k => k[0] <= t).pop(); if (M) Object.assign(this.q.marque.style, { left: M[1] + 'px', top: M[2] + 'px' }); }
  // --- bruitages déduits de l'image ; le pic du souffle tombe au milieu visuel de la transition
  sons() {
    const S = [], p = (t, n, db = 0) => S.push([+t.toFixed(3), n, db]), TS = { balayage: 'souffle_haut', recul: 'souffle', zoom: 'souffle_long', reflet: 'eclat', fouette: 'souffle_haut', bascule: 'bascule', emboite: 'souffle_long', fondu: 'souffle' };
    const OE = { ressort: 'pop', montee: 'souffle', tampon: 'impact', chute: 'pose', gauche: 'souffle', droite: 'souffle', bascule: 'bascule' };
    for (const pl of this.plans) { if (TS[pl.transition]) p(pl.t, TS[pl.transition]); for (const c of pl.camera || []) if ((c.d ?? .5) > .2) p(c.t + (c.d || .5) / 2, 'souffle_long', -4);
      for (const { o } of pl.objets) { const s = OE[o.entree ?? 'ressort']; if (s && Math.abs(o.t - pl.t) > .12) p(o.t + (s === 'souffle' ? .05 : s === 'impact' ? 2 * F : 0), s, s === 'pop' ? -3 : 0); if (o.fin && ['monte', 'gauche', 'droite', 'recul'].includes(o.sortie)) p(o.fin + .1, 'souffle', -3);
        if (o.type === 'croix') { p(o.t, 'trait'); p(o.t + 2 * F, 'trait'); } if (o.type === 'coche') p(o.t + .1, 'ding'); if (o.type === 'interrupteur' || o.type === 'boutons') p(o.t + (o.clic || (o.type === 'boutons' ? .6 : .5)), 'clic');
        if (o.type === 'compteur') for (let i = 0; i < 9; i++) p(o.t + .1 + (o.duree || .9) * (1 - (1 - i / 9) ** .45), 'tic', -6); if (['terminal', 'ordinateur'].includes(o.type) && o.texte) { const n = Math.min(26, o.texte.length / 2); for (let i = 0; i < n; i++) p(o.t + (o.attente ?? .25) + i * 2 / (o.vitesse || 28), 'touche', -5); }
        if (o.type === 'publication') { for (let i = 0; i < o.mot.length; i++) p(o.t + .55 + i * .09, 'touche', -2); p(o.t + .8 + .09 * o.mot.length, 'clic'); } if (o.type === 'cable') p(o.t + .4, 'courant'); if (o.type === 'brique' && o.casse != null) p(o.t + o.casse, 'fracas'); if (o.vers2) p(o.vers2.t + .2, 'souffle', -5); } }
    for (const f of this.c.effets || []) { const n = { anneau: 'onde', flash: 'eclat', reflet: 'eclat', confettis: 'explosion', etincelles: 'etincelle', bris: 'verre', fissure: 'fracas', particules: 'poussiere', secousse: 'impact', arc: 'courant' }[f.type]; if (n) p(f.t, n, f.type === 'anneau' ? -4 : 0); if (f.type === 'curseur') (f.clics || []).forEach(k => p(f.t + k, 'clic')); }
    if (this.c.avatar && !this.c.avatar.muet) p(this.c.avatar.entree + .1, 'souffle'); return S.concat(this.c.sons || []).filter(s => s[0] >= 0 && s[0] < this.c.duree).sort((a, b) => a[0] - b[0]);
  }
}
