// Personnage neutre du kit, dessiné par scripts/personnage.py. w,h = taille ; cx = axe de la tête ; s = échelle ; y = haut dans la zone avatar ; b = bouche [x, y, rotation] ; o = yeux ouverts [x1, y1, x2, y2].
const POSES = {
  neutre: {"w": 720, "h": 640, "cx": 400, "s": 1.05, "y": 0, "b": [400.0, 207.0, 0], "o": [352.0, 158.0, 448.0, 158.0]},
  sourire: {"w": 720, "h": 640, "cx": 400, "s": 1.05, "y": 0, "b": [402.2, 207.0, 2]},
  joie: {"w": 720, "h": 640, "cx": 400, "s": 1.05, "y": 0, "b": [396.7, 207.1, -3]},
  serieux: {"w": 720, "h": 640, "cx": 400, "s": 1.05, "y": 0, "b": [400.0, 207.0, 0]},
  colere: {"w": 720, "h": 640, "cx": 400, "s": 1.05, "y": 0, "b": [403.3, 207.1, 3]},
  triste: {"w": 720, "h": 640, "cx": 400, "s": 1.05, "y": 0, "b": [406.6, 207.3, 6]},
  choc: {"w": 720, "h": 640, "cx": 400, "s": 1.05, "y": 0, "b": [400.0, 207.0, 0], "o": [352.0, 158.0, 448.0, 158.0]},
  reflechi: {"w": 720, "h": 640, "cx": 400, "s": 1.05, "y": 0, "b": [394.5, 207.2, -5]},
  clin: {"w": 720, "h": 640, "cx": 400, "s": 1.05, "y": 0, "b": [406.6, 207.3, 6]},
  dodo: {"w": 720, "h": 640, "cx": 400, "s": 1.05, "y": 0, "b": [412.0, 208.2, 11]},
  bras_croises: {"w": 720, "h": 640, "cx": 400, "s": 1.05, "y": 0, "b": [396.7, 207.1, -3], "o": [346.2, 160.7, 442.1, 155.6]},
  pointe: {"w": 720, "h": 640, "cx": 400, "s": 1.05, "y": 0, "b": [395.6, 207.2, -4], "o": [344.3, 161.6, 440.1, 154.9]},
  doigt: {"w": 720, "h": 640, "cx": 400, "s": 1.05, "y": 0, "b": [403.3, 207.1, 3], "o": [357.9, 155.6, 453.8, 160.7]},
  deux: {"w": 720, "h": 640, "cx": 400, "s": 1.05, "y": 0, "b": [403.3, 207.1, 3], "o": [357.9, 155.6, 453.8, 160.7]},
  trois: {"w": 720, "h": 640, "cx": 400, "s": 1.05, "y": 0, "b": [403.3, 207.1, 3], "o": [357.9, 155.6, 453.8, 160.7]},
  pouce: {"w": 720, "h": 640, "cx": 400, "s": 1.05, "y": 0, "b": [404.4, 207.2, 4]},
  stop: {"w": 720, "h": 640, "cx": 400, "s": 1.05, "y": 0, "b": [400.0, 207.0, 0]},
  explique: {"w": 720, "h": 640, "cx": 400, "s": 1.05, "y": 0, "b": [396.7, 207.1, -3], "o": [346.2, 160.7, 442.1, 155.6]},
  presente: {"w": 720, "h": 640, "cx": 400, "s": 1.05, "y": 0, "b": [394.5, 207.2, -5]},
  victoire: {"w": 720, "h": 640, "cx": 400, "s": 1.05, "y": 0, "b": [395.6, 207.2, -4]},
  accueil: {"w": 720, "h": 640, "cx": 400, "s": 1.05, "y": 0, "b": [400.0, 207.0, 0]},
  telephone: {"w": 720, "h": 640, "cx": 400, "s": 1.05, "y": 0, "b": [393.4, 207.3, -6]},
  appel: {"w": 720, "h": 640, "cx": 400, "s": 1.05, "y": 0, "b": [391.2, 207.6, -8], "o": [336.9, 165.8, 431.9, 152.4]},
  lecture: {"w": 720, "h": 640, "cx": 400, "s": 1.05, "y": 0, "b": [395.6, 207.2, -4]},
  ordinateur: {"w": 720, "h": 640, "cx": 400, "s": 1.05, "y": 0, "b": [395.6, 207.2, -4]},
  ecrit: {"w": 720, "h": 640, "cx": 400, "s": 1.05, "y": 0, "b": [394.5, 207.2, -5]},
  tasse: {"w": 720, "h": 640, "cx": 400, "s": 1.05, "y": 0, "b": [404.4, 207.2, 4]}
};
const DOSSIER_MASCOTTE = window.DOSSIER_MASCOTTE || '';
const PEAU = '#e9eef4'; // couleur de l'objet « main »
// Autres noms acceptés dans un projet
const ALIAS = { calme: 'neutre', fier: 'bras_croises', hanches: 'colere', ok: 'pouce', the: 'tasse', touche: 'telephone', tablette: 'telephone', doute: 'reflechi', reflexion: 'reflechi', assis_pensif: 'reflechi', joue: 'reflechi', joues: 'choc', facepalm: 'triste', cote: 'explique', main: 'explique', deux_mains: 'accueil', en_haut: 'victoire', poings: 'victoire', saut: 'joie', course: 'victoire', marche: 'accueil', debout: 'neutre', prie: 'neutre', meditation: 'dodo', un: 'doigt' };
// k = échelle dans chaque look ; dy = décalage vertical en « neon ». Pour TA mascotte : une ligne de plus ici (voir references/mascotte.md), puis "mascotte": "moi" dans le projet.
const MASCOTTES = {
  neutre: { poses: POSES, alias: ALIAS, defaut: 'neutre', dossier: 'personnage/', ext: '.svg', k: { captiv: .8, neon: .9 }, dy: 0, bouche: true }
};
const nomPoseDe = (M, n) => M.poses[n] ? n : M.poses[M.alias?.[n]] ? M.alias[n] : M.defaut;
// Bouche qui parle et clignement, dessinés sur l'écran du visage : ouv = 0 (dessin d'origine) à 1
function dessusVisage(p, ouv, cligne) {
  let h = ''; const e = '#141a23';
  if (cligne && p.o) for (let i = 0; i < 4; i += 2) h += `<g transform="translate(${p.o[i]} ${p.o[i + 1]}) rotate(${p.b[2]})"><rect x="-26" y="-31" width="52" height="62" fill="${e}"/><path d="M-17 2H17" stroke="#fff" stroke-width="10" stroke-linecap="round"/></g>`;
  if (ouv > .1 && p.b) h += `<g transform="translate(${p.b[0]} ${p.b[1]}) rotate(${p.b[2]})"><rect x="-33" y="-17" width="66" height="37" rx="8" fill="${e}"/><rect x="${-19 + 4 * ouv}" y="${-3 - 8 * ouv}" width="${38 - 8 * ouv}" height="${7 + 17 * ouv}" rx="${3.5 + 8.5 * ouv}" fill="#fff"/></g>`;
  return h;
}
