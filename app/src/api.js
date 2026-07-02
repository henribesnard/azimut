/**
 * Couche API — fetch + transformations backend → frontend.
 * Toutes les conversions de noms de champs sont centralisées ici.
 */

const API_BASE = import.meta.env.VITE_API_BASE || '/api';

// --- HTTP helpers ---

async function get(path) {
  const res = await fetch(`${API_BASE}${path}`);
  if (!res.ok) throw new Error(`API ${res.status}: ${path}`);
  return res.json();
}

export async function post(path, body) {
  const res = await fetch(`${API_BASE}${path}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
  if (!res.ok) throw new Error(`API ${res.status}: ${path}`);
  return res.json();
}

// --- Mappers ---

function mapResultat(r) {
  if (r === 'adopte') return 'Adopté';
  if (r === 'rejete') return 'Rejeté';
  return r;
}

function mapPosition(p) {
  const m = { pour: 'Pour', contre: 'Contre', abstention: 'Abstention' };
  return m[p] || p;
}

// --- Transformation functions ---

function transformVoteListItem(v) {
  return {
    id: v.id,
    scrutinId: v.scrutin_id,
    theme: v.themes?.[0]?.libelle || '',
    title: v.titre_reformule,
    outcome: mapResultat(v.resultat),
  };
}

export function transformVoteDetail(d) {
  const pourPct = {};
  for (const g of d.groupes) {
    pourPct[g.groupe_code] = Math.round(g.pour_pct);
  }
  return {
    id: d.id,
    scrutinId: d.scrutin.id,
    theme: d.themes?.[0]?.libelle || '',
    title: d.titre_reformule,
    outcome: mapResultat(d.scrutin.resultat),
    change: d.ce_que_ca_change,
    pour: d.arguments_pour.map(a => a.texte),
    contre: d.arguments_contre.map(a => a.texte),
    source: d.source_url || '',
    pourPct,
    nPour: d.scrutin.n_pour,
    nContre: d.scrutin.n_contre,
  };
}

function transformElu(e) {
  return {
    id: e.id,
    name: `${e.prenom} ${e.nom}`,
    group: e.mandat_actuel?.groupe?.code || '',
    circ: e.mandat_actuel?.circonscription?.libelle || '',
    participation: e.stats ? Math.round(e.stats.participation * 100) : 0,
    loyaute: e.stats ? Math.round(e.stats.loyaute * 100) : 0,
    accord: 0, // computed client-side from quiz
  };
}

function transformEluListItem(e) {
  return {
    id: e.id,
    name: `${e.prenom} ${e.nom}`,
    group: e.groupe?.code || '',
    type: e.type,
    accord: 0,
  };
}

function transformEnjeu(e) {
  return {
    id: e.id,
    t: e.position_texte,
    ordre: e.ordre,
    coefficients: e.coefficients,
    theme: deriveTheme(e.coefficients),
  };
}

function deriveTheme(coefficients) {
  if (!coefficients || coefficients.length === 0) return '';
  let best = coefficients[0];
  for (const c of coefficients) {
    if (Math.abs(c.coefficient) > Math.abs(best.coefficient)) best = c;
  }
  return best.axe_libelle;
}

// --- Build helpers ---

export function buildGroupsFromDetail(groupes) {
  const result = {};
  for (const g of groupes) {
    result[g.groupe_code] = {
      name: g.groupe_libelle,
      short: g.groupe_code,
      color: g.groupe_couleur,
    };
  }
  return result;
}

export function buildThemesFromVotes(rawVotes) {
  const map = {};
  for (const v of rawVotes) {
    for (const t of (v.themes || [])) {
      if (!map[t.libelle]) map[t.libelle] = { name: t.libelle, n: 0 };
      map[t.libelle].n++;
    }
  }
  return Object.values(map);
}

// --- Public API ---

export async function fetchElus() {
  const raw = await get('/elus');
  return raw.map(transformEluListItem);
}

export async function fetchEluDetail(id) {
  const raw = await get(`/elus/${id}`);
  return transformElu(raw);
}

export async function fetchVotes() {
  return get('/votes');
}

export async function fetchVoteDetail(id) {
  const raw = await get(`/votes/${id}`);
  return transformVoteDetail(raw);
}

export async function fetchVoteNominatif(voteId, eluId) {
  const raw = await get(`/votes/${voteId}/nominatif?elu_id=${eluId}`);
  return mapPosition(raw.position);
}

export async function fetchEnjeux() {
  const raw = await get('/enjeux?set_version=1.0');
  return raw.enjeux.map(transformEnjeu);
}

export async function fetchFeed() {
  return get('/feed');
}

export { transformVoteListItem };
