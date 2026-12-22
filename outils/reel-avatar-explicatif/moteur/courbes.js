// Courbes ajustées sur les 5 références (erreur ≤ 1,3 % de la course). Tout est en secondes.
const F = 1 / 30;                                   // 1 image de référence = 33,3 ms
const borne = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const mel = (a, b, u) => a + (b - a) * u;
const outCubic = u => 1 - (1 - borne(u)) ** 3;      // entrée d'avatar v1/v2 : 367 ms
const inOutCubic = u => { u = borne(u); return u < .5 ? 4 * u ** 3 : 1 - (2 - 2 * u) ** 3 / 2; }; // caméra : 450-670 ms
const inOutSin = u => .5 - .5 * Math.cos(Math.PI * borne(u));  // petit panoramique : ~390 ms
function ressort(t, w = 10.4, z = .68) {            // entrée d'avatar v3-v5 : raideur ~108, amortissement ~14
  if (t <= 0) return 0; const d = w * Math.sqrt(1 - z * z);
  return 1 - Math.exp(-z * w * t) * (Math.cos(d * t) + z * w / d * Math.sin(d * t));
}
function hasard(g) { return () => { g = (g * 1664525 + 1013904223) >>> 0; return g / 4294967296; }; } // tirage fixe : même image à chaque rendu
