export const GROUPS = {
  UP: { name: 'Union Progressiste', short: 'UP', color: '#1F8E8C' },
  RD: { name: 'Rassemblement Démocrate', short: 'RD', color: '#6E7C90' },
  AE: { name: 'Alliance Écologiste', short: 'AÉ', color: '#5C9E54' },
  DS: { name: 'Droite Sociale', short: 'DS', color: '#C98A39' },
  GU: { name: 'Gauche Unie', short: 'GU', color: '#9A6691' },
  MS: { name: 'Mouvement Souverainiste', short: 'MS', color: '#BE5C49' },
};

export const SEATS = { UP: 165, RD: 85, AE: 62, DS: 135, GU: 90, MS: 40 };

export const AGREE = [
  { g: 'AE', pct: 78 }, { g: 'GU', pct: 71 }, { g: 'UP', pct: 58 },
  { g: 'RD', pct: 41 }, { g: 'DS', pct: 34 }, { g: 'MS', pct: 22 },
];

export const RADAR_DATA = [
  { axis: 'Économie', v: 45 }, { axis: 'Social', v: 72 }, { axis: 'Écologie', v: 80 },
  { axis: 'Sécurité', v: 50 }, { axis: 'Europe', v: 65 }, { axis: 'Société', v: 70 },
];

export const ISSUES = [
  { id: 'i1', theme: 'Logement', t: 'L\u2019État devrait pouvoir plafonner les loyers dans les villes où se loger devient trop cher.' },
  { id: 'i2', theme: 'Climat', t: 'Mieux vaut accélérer la sortie des énergies fossiles, même si cela coûte cher à court terme.' },
  { id: 'i3', theme: 'Économie', t: 'Les très grands patrimoines devraient être davantage taxés que les revenus du travail.' },
  { id: 'i4', theme: 'Sécurité', t: 'Pour plus de sécurité, on peut accepter davantage de caméras et de contrôles dans l\u2019espace public.' },
  { id: 'i5', theme: 'Europe', t: 'La France gagnerait à décider davantage de choses en commun avec ses voisins européens.' },
  { id: 'i6', theme: 'Société', t: 'Les mêmes droits familiaux doivent s\u2019appliquer à tous les couples, sans distinction.' },
  { id: 'i7', theme: 'Pouvoir d\u2019achat', t: 'Certains services de base (cantine, transports) devraient être gratuits, financés par l\u2019impôt.' },
  { id: 'i8', theme: 'Écologie', t: 'On devrait faciliter l\u2019installation d\u2019éoliennes et de panneaux, même près des villages.' },
];

export const VOTES = [
  { id: 'v1', theme: 'Logement', title: 'Plafonner les loyers dans les zones tendues', outcome: 'Adopté', mp: 'Pour',
    change: 'Dans les villes où les loyers s\u2019envolent, un prix maximum au m² serait fixé. Concrètement : un studio de 25 m² ne pourrait plus dépasser un plafond révisé chaque année.',
    pour: ['Freine la hausse des loyers là où l\u2019offre manque le plus.', 'Protège les locataires modestes et les jeunes actifs.'],
    contre: ['Risque de décourager la construction de logements neufs.', 'Difficile à contrôler sans alourdir l\u2019administration.'],
    source: 'Reformulé à partir du texte déposé en séance. Arguments tirés des prises de parole pour et contre.',
    pourPct: { UP: 88, RD: 30, AE: 95, DS: 15, GU: 92, MS: 60 } },
  { id: 'v2', theme: 'Climat', title: 'Avancer la neutralité carbone de 2050 à 2040', outcome: 'Rejeté', mp: 'Contre',
    change: 'La France se fixerait l\u2019objectif d\u2019équilibrer ses émissions dix ans plus tôt. Cela accélérerait la rénovation des bâtiments et la fin des moteurs thermiques.',
    pour: ['Réduit plus vite l\u2019exposition au dérèglement climatique.', 'Donne un cap clair aux entreprises et aux territoires.'],
    contre: ['Calendrier jugé difficile à tenir pour l\u2019industrie.', 'Coût de transition élevé sans financement garanti.'],
    source: 'Reformulé à partir de l\u2019amendement examiné. Synthèse neutre des débats.',
    pourPct: { UP: 35, RD: 20, AE: 98, DS: 8, GU: 80, MS: 10 } },
  { id: 'v3', theme: 'Pouvoir d\u2019achat', title: 'Instaurer un repas à 1 € dans toutes les cantines scolaires', outcome: 'Adopté', mp: 'Pour',
    change: 'Chaque élève pourrait déjeuner à la cantine pour 1 €, l\u2019État compensant la différence auprès des communes.',
    pour: ['Allège le budget des familles et lutte contre le saut de repas.', 'Soutient une alimentation équilibrée pour tous les enfants.'],
    contre: ['Coût récurrent important pour les finances publiques.', 'Communes inégales face à la mise en \u0153uvre.'],
    source: 'Reformulé à partir de la proposition de loi. Arguments issus des débats.',
    pourPct: { UP: 90, RD: 55, AE: 88, DS: 45, GU: 95, MS: 70 } },
  { id: 'v4', theme: 'Économie', title: 'Rétablir un impôt sur les très grandes fortunes', outcome: 'Rejeté', mp: 'Contre',
    change: 'Les patrimoines les plus élevés (au-delà de plusieurs millions d\u2019euros) seraient à nouveau taxés chaque année, hors outil de travail.',
    pour: ['Demande une contribution aux patrimoines les plus aisés.', 'Pourrait financer services publics et transition.'],
    contre: ['Crainte de départs de capitaux et de contribuables.', 'Rendement réel discuté au regard des effets.'],
    source: 'Reformulé à partir de l\u2019amendement débattu. Synthèse équilibrée.',
    pourPct: { UP: 40, RD: 18, AE: 85, DS: 10, GU: 96, MS: 30 } },
  { id: 'v5', theme: 'Climat', title: 'Interdire les vols intérieurs quand un train de moins de 3 h existe', outcome: 'Adopté', mp: 'Abstention',
    change: 'Sur les liaisons doublées par un train direct de moins de 3 h, les vols commerciaux seraient supprimés.',
    pour: ['Réduit les émissions sur des trajets courts et substituables.', 'Encourage l\u2019usage du train sur ces lignes.'],
    contre: ['Impact sur certaines correspondances et l\u2019emploi aérien.', 'Effet climat limité si l\u2019offre de train ne suit pas.'],
    source: 'Reformulé à partir du texte adopté. Arguments des deux camps.',
    pourPct: { UP: 55, RD: 40, AE: 97, DS: 25, GU: 78, MS: 20 } },
  { id: 'v6', theme: 'Justice', title: 'Augmenter de 15 % le budget de la justice', outcome: 'Adopté', mp: 'Pour',
    change: 'Les moyens des tribunaux augmenteraient nettement : plus de magistrats, de greffiers et des délais de jugement raccourcis.',
    pour: ['Réduit les délais et désengorge les tribunaux.', 'Renforce l\u2019accès au droit pour tous.'],
    contre: ['Effort budgétaire à financer dans un contexte contraint.', 'Efficacité dépend aussi de réformes d\u2019organisation.'],
    source: 'Reformulé à partir du projet de budget. Synthèse neutre.',
    pourPct: { UP: 80, RD: 70, AE: 75, DS: 72, GU: 82, MS: 65 } },
];

export const THEMES = [
  { name: 'Logement', color: '#0E6E6B', n: 8 },
  { name: 'Climat', color: '#4F9A55', n: 14 },
  { name: 'Santé', color: '#D9594A', n: 9 },
  { name: 'Justice', color: '#5B6FB0', n: 6 },
  { name: 'Pouvoir d\u2019achat', color: '#E8923A', n: 11 },
  { name: 'Europe', color: '#9A6691', n: 7 },
];

export const DEPUTY = { name: 'Hélène Marchand', group: 'UP', circ: '2ᵉ circ. du Val-Fleuri', participation: 82, loyaute: 91, accord: 61 };

export const SENATORS = [
  { name: 'Karim Benali', group: 'DS', accord: 38 },
  { name: 'Sophie Renaud', group: 'GU', accord: 64 },
];

export const C = {
  teal: '#0E6E6B',
  tealDeep: '#0A4F4D',
  ink: '#1B2B28',
  amber: '#E8923A',
  amberSoft: '#F4A65A',
  coral: '#D9594A',
  green: '#4F9A55',
  bg: '#FBFAF7',
  surf: '#FFFFFF',
  line: '#ECE9DF',
  muted: '#7C857E',
  soft: '#F3F1E8',
};

export function computeScrutin(v) {
  let pour = 0, total = 0;
  for (const g in SEATS) { total += SEATS[g]; pour += SEATS[g] * v.pourPct[g] / 100; }
  pour = Math.round(pour);
  return { pour, contre: total - pour, total };
}
