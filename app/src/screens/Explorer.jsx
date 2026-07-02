import { Pad, Card, OutcomePill, ThemeIcon } from '../components';
import { Gauge } from '../charts';
import { C } from '../data';
import { useApp } from '../context';

export default function Explorer() {
  const { openVote, votes, themes, agree, groups } = useApp();

  return (
    <Pad>
      <div style={{ padding: '58px 20px 6px' }}>
        <span style={{ fontSize: 26, fontWeight: 800, letterSpacing: '-.02em', color: C.ink }}>Explorer</span>
      </div>
      <div style={{ padding: '8px 20px 0' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '13px 15px', borderRadius: 14, background: C.surf, border: '1px solid ' + C.line }}>
          <span style={{ fontSize: 16, color: C.muted }}>{'\uD83D\uDD0D'}</span>
          <span style={{ fontSize: 14.5, color: C.muted }}>Rechercher un vote, un thème…</span>
        </div>
      </div>
      <div style={{ fontSize: 14, fontWeight: 800, color: C.ink, padding: '22px 20px 12px' }}>Par thème</div>
      <div style={{ padding: '0 20px', display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
        {themes.map(t => (
          <button key={t.name} onClick={() => openVote(0)} style={{ textAlign: 'left', padding: 16, borderRadius: 18, background: C.surf, border: '1px solid ' + C.line, cursor: 'pointer', fontFamily: 'Hanken Grotesk' }}>
            <div style={{ width: 44, height: 44, borderRadius: 13, background: t.color + '15', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <ThemeIcon name={t.name} size={24} color={t.color} />
            </div>
            <div style={{ fontSize: 15, fontWeight: 800, color: C.ink, marginTop: 11 }}>{t.name}</div>
            <div style={{ fontSize: 12, color: C.muted, marginTop: 2 }}>{t.n} votes</div>
          </button>
        ))}
      </div>
      <div style={{ fontSize: 14, fontWeight: 800, color: C.ink, padding: '24px 20px 12px' }}>Comparer les groupes</div>
      <div style={{ padding: '0 20px' }}>
        <Card>
          <div style={{ fontSize: 12.5, color: C.muted, marginBottom: 14 }}>Votre accord avec chaque groupe politique</div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 13 }}>
            {agree.map(a => <div key={a.g}><Gauge pct={a.pct} color={groups[a.g]?.color || C.muted} label={groups[a.g]?.name || a.g} /></div>)}
          </div>
        </Card>
      </div>
      <div style={{ fontSize: 14, fontWeight: 800, color: C.ink, padding: '24px 20px 12px' }}>Votes récents</div>
      <div style={{ padding: '0 20px', display: 'flex', flexDirection: 'column', gap: 10 }}>
        {votes.map((v, idx) => (
          <button key={v.id} onClick={() => openVote(idx)} style={{ width: '100%', textAlign: 'left', display: 'flex', alignItems: 'center', gap: 12, padding: '14px 15px', borderRadius: 15, background: C.surf, border: '1px solid ' + C.line, cursor: 'pointer', fontFamily: 'Hanken Grotesk' }}>
            <div style={{ flex: 1 }}>
              <div style={{ fontSize: 13.5, fontWeight: 700, color: C.ink, lineHeight: 1.3 }}>{v.title}</div>
              <div style={{ fontSize: 11.5, color: C.muted, marginTop: 4 }}>{v.theme}</div>
            </div>
            <OutcomePill outcome={v.outcome} />
          </button>
        ))}
      </div>
    </Pad>
  );
}
