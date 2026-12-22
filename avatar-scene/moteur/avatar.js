// Personnage neutre, dessiné en vectoriel : il sert à montrer le jeu de l'avatar. Il n'appartient à aucune marque.
// Pour mettre TON avatar : `avatar.images` dans le projet (voir references/avatar.md), sans toucher à ce fichier.
const PEAU = '#c98f66', TRAIT = '#1a1d24', HABIT = '#3b4a68', HABIT2 = '#2f3c56';
// Main dessinée pointant vers le haut, poignet en 0,0
const doigts = (l, o = {}) => l.map(([x, y, r, h]) => `<rect x="-6.5" y="${-h}" width="13" height="${h}" rx="6.5" transform="translate(${x} ${y}) rotate(${r})"/>`).join('');
const PAUME = '<rect x="-19" y="-36" width="38" height="40" rx="14"/>', PLIS = '<path d="M-10 -34v11M0 -36v12M10 -34v11" fill="none"/>';
const MAINS = {
  ouverte: doigts([[-13, -28, -14, 34], [-4, -32, -4, 38], [6, -32, 5, 36], [14, -27, 15, 30], [-15, -10, -58, 30]]) + PAUME,
  poing: '<rect x="-22" y="-40" width="44" height="44" rx="17"/>' + PLIS,
  un: doigts([[-9, -30, -2, 46]]) + PAUME + PLIS, deux: doigts([[-9, -30, -10, 46], [6, -30, 9, 46]]) + PAUME + PLIS,
  trois: doigts([[-13, -30, -14, 42], [-1, -32, 0, 46], [11, -30, 13, 42]]) + PAUME + PLIS,
  pouce: doigts([[-10, -30, 0, 34]]) + '<rect x="-20" y="-36" width="46" height="40" rx="15"/><path d="M26 -26h-14M26 -16h-14M25 -6h-13" fill="none"/>',
  ok: doigts([[2, -32, 4, 38], [11, -30, 14, 36], [18, -24, 24, 30]]) + PAUME + '<circle cx="-15" cy="-44" r="12" fill="none" stroke-width="16"/><circle cx="-15" cy="-44" r="12" fill="none" stroke="' + PEAU + '" stroke-width="10"/>'
};
// bras = [coude x,y, poignet x,y, rotation de la main, main] ; visage = [sourcils (+ = fâché), yeux, bouche]
const bras = (cote, b, devant) => { const [ex, ey, hx, hy, r, m] = b, ax = cote ? 294 : 166, d = `M${ax} 226Q${ex} ${ey} ${hx} ${hy}`; return `<path d="${d}" fill="none" stroke="${TRAIT}" stroke-width="47" stroke-linecap="round"/><path d="${d}" fill="none" stroke="${HABIT}" stroke-width="42" stroke-linecap="round"/><g transform="translate(${hx} ${hy}) rotate(${r})${cote ? '' : ' scale(-1 1)'}" fill="${PEAU}" stroke="${TRAIT}" stroke-width="2.5" stroke-linecap="round">${MAINS[m]}</g>`; };
const BOUCHES = { neutre: '<path d="M218 134h24"/>', sourire: '<path d="M214 130q16 14 32 0"/>', moue: '<path d="M216 138q14 -11 28 0"/>', rire: '<path d="M210 127h40q-3 23 -20 23t-20 -23z" fill="#5a1f1a"/><path d="M215 129h30v5h-30z" fill="#fff" stroke="none"/>', oh: '<ellipse cx="230" cy="138" rx="10" ry="14" fill="#5a1f1a"/>' };
function dessin({ g, d, v = [0, 'ouverts', 'neutre'], tel, tete = 0, lunettes, haut }) {
  const [s, y, b] = v, sc = (x, c) => `<path d="M${x - 11} ${83 - s * c * -4 + (haut ? -6 : 0)}L${x + 11} ${83 - s * c * 4 + (haut ? -6 : 0)}" stroke-width="5"/>`;
  const yeux = { ouverts: '<circle cx="211" cy="100" r="5.5" fill="#1a1d24"/><circle cx="249" cy="100" r="5.5" fill="#1a1d24"/>', grands: '<circle cx="211" cy="100" r="10" fill="#fff"/><circle cx="249" cy="100" r="10" fill="#fff"/><circle cx="211" cy="100" r="4" fill="#1a1d24"/><circle cx="249" cy="100" r="4" fill="#1a1d24"/>', fermes: '<path d="M203 101q8 6 16 0M241 101q8 6 16 0"/>', rieurs: '<path d="M203 103q8 -10 16 0M241 103q8 -10 16 0"/>' }[y];
  const T = `<g transform="rotate(${tete} 230 150)"><ellipse cx="181" cy="104" rx="8" ry="12" fill="${PEAU}"/><ellipse cx="279" cy="104" rx="8" ry="12" fill="${PEAU}"/><path d="M182 88q0 -40 48 -40t48 40v24q-3 50 -48 50t-48 -50z" fill="${PEAU}"/><path d="M180 92q-6 -56 50 -58q56 2 50 58q-6 -22 -22 -26q-28 6 -56 0q-16 4 -22 26z" fill="#2b2f3a"/><g fill="none" stroke-width="3.5">${sc(211, -1)}${sc(249, 1)}${yeux}${BOUCHES[b]}</g>${lunettes ? '<path d="M192 91h34v9q-3 15 -17 15t-17 -15zM234 91h34v9q-3 15 -17 15t-17 -15zM226 94h8" fill="#101318"/><path d="M199 95l8 0M241 95l8 0" stroke="#7f8ba3"/>' : ''}</g>`;
  const corps = `<path d="M212 150h36v40h-36z" fill="${PEAU}"/><path d="M132 360q-4 -118 34 -148q20 -14 46 -20q18 16 36 0q26 6 46 20q38 30 34 148z" fill="${HABIT}"/><path d="M204 192q26 38 52 0" fill="none" stroke="${HABIT2}" stroke-width="9"/>`;
  const t = tel ? `<g transform="translate(${tel[0]} ${tel[1]}) rotate(${tel[2]})"><rect x="-24" y="-46" width="48" height="92" rx="9" fill="#14171d"/><circle cx="-11" cy="-32" r="5" fill="#3a4150"/></g>` : '';
  return `<svg viewBox="0 0 460 350" stroke="${TRAIT}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">${corps}${T}${t}${g ? bras(0, g) : ''}${d ? bras(1, d) : ''}</svg>`;
}
const BASG = [140, 300, 158, 372, 180, 'poing'], BASD = [320, 300, 302, 372, 180, 'poing'];
const GESTES = {
  neutre: { g: BASG, d: BASD }, sourire: { g: BASG, d: BASD, v: [0, 'ouverts', 'sourire'] }, serieux: { g: BASG, d: BASD, v: [1, 'ouverts', 'neutre'] },
  joie: { g: [120, 280, 128, 214, -14, 'ouverte'], d: [340, 280, 332, 214, 14, 'ouverte'], v: [0, 'rieurs', 'rire'], haut: 1 },
  explique: { g: [120, 300, 118, 246, -40, 'ouverte'], d: BASD, v: [0, 'ouverts', 'sourire'] },
  presente: { g: [120, 300, 104, 250, -50, 'ouverte'], d: [340, 300, 356, 250, 50, 'ouverte'], v: [0, 'ouverts', 'sourire'] },
  pointe: { g: [120, 280, 92, 214, -62, 'un'], d: BASD, v: [0, 'ouverts', 'neutre'] },
  doigt: { g: BASG, d: [350, 290, 334, 196, 4, 'un'], v: [0, 'ouverts', 'neutre'], haut: 1 }, deux: { g: BASG, d: [350, 290, 334, 196, 4, 'deux'], v: [0, 'ouverts', 'sourire'] }, trois: { g: BASG, d: [350, 290, 334, 196, 4, 'trois'], v: [0, 'ouverts', 'sourire'] },
  pouce: { g: BASG, d: [350, 300, 338, 224, 6, 'pouce'], v: [0, 'ouverts', 'sourire'] }, cool: { g: BASG, d: [350, 300, 338, 224, 6, 'pouce'], v: [0, 'ouverts', 'sourire'], lunettes: 1 }, ok: { g: BASG, d: [350, 300, 338, 214, 6, 'ok'], v: [0, 'ouverts', 'sourire'] },
  stop: { g: BASG, d: [350, 300, 336, 220, 0, 'ouverte'], v: [1, 'ouverts', 'moue'] }, colere: { g: [90, 280, 168, 312, 80, 'poing'], d: [370, 280, 292, 312, -80, 'poing'], v: [1.4, 'ouverts', 'moue'] },
  bras_croises: { g: [130, 312, 262, 286, 78, 'poing'], d: [330, 330, 196, 304, -78, 'poing'], v: [.6, 'ouverts', 'neutre'] },
  choc: { g: [108, 250, 176, 158, 8, 'ouverte'], d: [352, 250, 284, 158, -8, 'ouverte'], v: [-1, 'grands', 'oh'], haut: 1 },
  triste: { g: BASG, d: BASD, v: [-1.2, 'fermes', 'moue'], tete: 7 }, facepalm: { g: BASG, d: [370, 250, 262, 130, -26, 'ouverte'], v: [-1, 'fermes', 'moue'], tete: 7 },
  reflechi: { g: BASG, d: [350, 310, 256, 196, -14, 'poing'], v: [.7, 'ouverts', 'neutre'], tete: -4 }, doute: { g: [96, 300, 92, 238, -46, 'ouverte'], d: [364, 300, 368, 238, 46, 'ouverte'], v: [-1, 'ouverts', 'moue'], tete: 5, haut: 1 },
  victoire: { g: [70, 210, 104, 118, -6, 'poing'], d: [390, 210, 356, 118, 6, 'poing'], v: [0, 'rieurs', 'rire'], haut: 1 },
  telephone: { g: [120, 320, 196, 304, 34, 'poing'], d: [340, 320, 262, 304, -34, 'poing'], tel: [229, 262, 0], v: [0, 'fermes', 'neutre'], tete: 3 },
  touche: { g: [110, 320, 190, 306, 30, 'poing'], d: [350, 300, 268, 262, -62, 'un'], tel: [204, 262, -4], v: [0, 'ouverts', 'neutre'] },
  appel: { g: BASG, d: [366, 270, 290, 142, -10, 'poing'], tel: [286, 112, -8], v: [0, 'ouverts', 'neutre'] }
};
const POSES = Object.fromEntries(Object.entries(GESTES).map(([n, p]) => [n, { w: 460, h: 350, cx: 230, s: 1, y: 0, svg: dessin(p), peau: PEAU, ...(!p.tete && !['rire', 'oh'].includes(p.v?.[2]) ? { b: [230, 134, 17, 0] } : {}), ...(!p.tete && !p.lunettes && (!p.v || p.v[1] === 'ouverts') ? { o: [211, 100, 249, 100, 9] } : {}) }]));
// Avatar de l'utilisateur : { "explique": { "src": "moi.webp", "w": 600, "h": 640, "cx": 320, "s": 0.5, "y": 40, "b": [x,y,demi-largeur,rotation], "o": [x1,y1,x2,y2,taille], "peau": "#99582a" } }
const chargeAvatar = images => { for (const [n, p] of Object.entries(images || {})) POSES[n] = { cx: p.w / 2, s: 1, y: 0, ...p, svg: `<img src="${p.src}" alt="">` }; };
const ALIAS = { cote: 'pointe', hanches: 'colere', joues: 'choc', reflexion: 'reflechi', en_haut: 'victoire', fier: 'bras_croises', hausse: 'doute' };
const nomPose = n => POSES[n] ? n : ALIAS[n] || 'neutre';
// Bouche et paupières dessinées par-dessus l'image : ouv = 0 (fermée, dessin d'origine) à 1
function dessusVisage(p, ouv, cligne) {
  let h = '';
  if (cligne && p.o) { const [a, b, c, d, l] = p.o, r = Math.atan2(d - b, c - a) * 57.3, pp = p.peau || PEAU; for (const [x, y] of [[a, b], [c, d]]) h += `<g transform="translate(${x} ${y}) rotate(${r})"><ellipse rx="${l * 1.05}" ry="${l * .68}" fill="${pp}"/><path d="M${-l} ${l * .15}Q0 ${l * .75} ${l} ${l * .15}" stroke="#2a150c" stroke-width="${l * .2}" fill="none" stroke-linecap="round"/></g>`; }
  if (ouv > .1 && p.b) { const [x, y, l, r] = p.b, L = l * (.82 - .12 * ouv), H = l * (.22 + .62 * ouv); h += `<g transform="translate(${x} ${y}) rotate(${r})"><ellipse rx="${l * 1.18}" ry="${l * .46}" fill="${p.peau}" style="filter:blur(${l * .09}px)"/><path d="M${-L} 0Q${-L * .4} ${-l * .3} 0 ${-l * .2}Q${L * .4} ${-l * .3} ${L} 0Q${L * .75} ${H * 1.15} 0 ${H * 1.15}Q${-L * .75} ${H * 1.15} ${-L} 0z" fill="#4a1a14" stroke="#7d3d24" stroke-width="${l * .11}"/><path d="M${-L * .72} ${-l * .06}Q0 ${-l * .16} ${L * .72} ${-l * .06}L${L * .6} ${l * .1}Q0 ${l * .17} ${-L * .6} ${l * .1}z" fill="#fff"/>${ouv > .5 ? `<ellipse cy="${H * .86}" rx="${L * .5}" ry="${H * .24}" fill="#b5524a"/>` : ''}</g>`; }
  return h;
}
