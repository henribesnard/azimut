import { Pad, Card, ProfileBtn } from '../components';
import { Radar, LineChart } from '../charts';
import { C } from '../data';
import { useApp } from '../context';

export default function MonAzimut() {
  const { go, groups, radarData } = useApp();
  const series = [
    { g: 'AE', vals: [70, 72, 74, 75, 77, 78] },
    { g: 'GU', vals: [64, 66, 67, 69, 70, 71] },
    { g: 'UP', vals: [52, 54, 55, 56, 57, 58] },
  ];

  const histItem = (ic, t, s, col) => (
    <div key={t} style={{ display: 'flex', gap: 12, alignItems: 'flex-start', padding: '12px 0', borderBottom: '1px solid ' + C.line }}>
      <div style={{ flexShrink: 0, width: 34, height: 34, borderRadius: 10, background: (col || C.teal) + '16', color: col || C.teal, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 15 }}>{ic}</div>
      <div style={{ flex: 1 }}>
        <div style={{ fontSize: 13.5, fontWeight: 700, color: C.ink, lineHeight: 1.35 }}>{t}</div>
        <div style={{ fontSize: 11.5, color: C.muted, marginTop: 2 }}>{s}</div>
      </div>
    </div>
  );

  return (
    <Pad>
      <div style={{ padding: '58px 20px 6px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <span style={{ fontSize: 26, fontWeight: 800, letterSpacing: '-.02em', color: C.ink }}>Mon Azimut</span>
        <ProfileBtn />
      </div>
      <p style={{ padding: '0 20px', margin: 0, fontSize: 13.5, color: C.muted, lineHeight: 1.45 }}>Pas de badges ni de score. Juste un miroir clair de votre boussole.</p>

      <div style={{ padding: '18px 20px 0' }}>
        <Card>
          <div style={{ fontSize: 14, fontWeight: 800, color: C.ink }}>Mon alignement dans le temps</div>
          <div style={{ fontSize: 12, color: C.muted, marginTop: 2, marginBottom: 8 }}>6 dernières semaines</div>
          <div style={{ display: 'flex', justifyContent: 'center' }}><LineChart series={series} w={300} h={150} groups={groups} /></div>
          <div style={{ display: 'flex', gap: 16, justifyContent: 'center', marginTop: 8 }}>
            {series.map(s => (
              <span key={s.g} style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: 12, fontWeight: 700, color: C.muted }}>
                <span style={{ width: 10, height: 10, borderRadius: 3, background: groups[s.g]?.color || C.muted }} />
                {groups[s.g]?.short || s.g}
              </span>
            ))}
          </div>
        </Card>
      </div>

      <div style={{ padding: '14px 20px 0' }}>
        <button onClick={() => go('result')} style={{ width: '100%', textAlign: 'left', display: 'flex', alignItems: 'center', gap: 14, padding: 16, borderRadius: 18, background: C.surf, border: '1px solid ' + C.line, cursor: 'pointer', fontFamily: 'Hanken Grotesk' }}>
          <div style={{ transform: 'scale(.92)' }}><Radar vals={radarData} size={92} color={C.teal} mini /></div>
          <div style={{ flex: 1 }}>
            <div style={{ fontSize: 15, fontWeight: 800, color: C.ink }}>Mon profil de valeurs</div>
            <div style={{ fontSize: 12.5, color: C.muted, marginTop: 3, lineHeight: 1.4 }}>Écologie et social en tête. Touchez pour revoir le détail.</div>
          </div>
          <span style={{ fontSize: 22, color: C.muted }}>{'\u203A'}</span>
        </button>
      </div>

      <div style={{ padding: '20px 20px 0' }}>
        <Card>
          <div style={{ fontSize: 14, fontWeight: 800, color: C.ink, marginBottom: 4 }}>Votes suivis & actions</div>
          {histItem('\u2713', 'Vous avez voté « Pour » — Plafonner les loyers', 'Il y a 2 jours · D\u2019accord avec H. Marchand', C.green)}
          {histItem('\u2709', 'Vous avez interpellé Hélène Marchand', 'Il y a 4 jours · à propos du climat', C.amber)}
          {histItem('\u2691', 'Vous suivez Hélène Marchand', 'Il y a 1 semaine', C.teal)}
          {histItem('\u25C9', 'Profil de valeurs établi', 'Il y a 1 semaine · 8 enjeux', C.teal)}
        </Card>
      </div>
    </Pad>
  );
}
