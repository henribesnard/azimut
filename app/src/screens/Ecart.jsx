import { AppBar, Card, Pad, PrimaryButton } from '../components';
import { Gauge } from '../charts';
import { C } from '../data';
import { useApp } from '../context';

export default function Ecart() {
  const { state, go, tab, votes, deputy, groups, agree } = useApp();
  const cv = state.castVote || { voteId: votes[0]?.id, position: 'pour' };
  const v = votes.find(x => x.id === cv.voteId) || votes[0] || {};
  const mp = v.mp, you = cv.position;
  const aligned = mp.toLowerCase() === you;
  const youLabel = you === 'pour' ? 'Pour' : 'Contre';
  const posOf = (val) => val === 'Pour' ? '18%' : (val === 'Contre' ? '82%' : '50%');

  const marker = (label, val, color, above) => (
    <div key={label} style={{ position: 'absolute', top: above ? 2 : 76, left: posOf(val), transform: 'translateX(-50%)', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 6 }}>
      {above ? (<>
        <span style={{ fontSize: 11.5, fontWeight: 800, color, whiteSpace: 'nowrap' }}>{label}</span>
        <div style={{ width: 20, height: 20, borderRadius: '50%', background: color, border: '3px solid #fff', boxShadow: '0 2px 6px rgba(0,0,0,.2)' }} />
      </>) : (<>
        <div style={{ width: 20, height: 20, borderRadius: '50%', background: color, border: '3px solid #fff', boxShadow: '0 2px 6px rgba(0,0,0,.2)' }} />
        <span style={{ fontSize: 11.5, fontWeight: 800, color, whiteSpace: 'nowrap' }}>{label}</span>
      </>)}
    </div>
  );

  return (
    <Pad>
      <AppBar title="L'écart" back />
      <div style={{ padding: '4px 20px 0' }}>
        <div style={{ textAlign: 'center', padding: '6px 0 4px' }}>
          <span style={{ display: 'inline-flex', alignItems: 'center', gap: 8, padding: '8px 16px', borderRadius: 999, background: aligned ? C.green + '18' : C.amber + '18', color: aligned ? C.green : '#A66A1E', fontSize: 14, fontWeight: 800 }}>
            {aligned ? '\u2713 Vous êtes d\u2019accord' : '\u21C4 Vous divergez'} avec votre députée
          </span>
        </div>
        <p style={{ textAlign: 'center', fontSize: 14, color: C.muted, margin: '8px 26px 0', lineHeight: 1.45 }}>Sur « {v.title} »</p>
        <div style={{ position: 'relative', height: 130, margin: '26px 8px 0' }}>
          <span style={{ position: 'absolute', top: 54, left: '2%', fontSize: 11, fontWeight: 700, color: C.green }}>Pour</span>
          <span style={{ position: 'absolute', top: 54, right: '2%', fontSize: 11, fontWeight: 700, color: C.coral }}>Contre</span>
          <div style={{ position: 'absolute', top: 64, left: '16%', right: '16%', height: 4, borderRadius: 3, background: `linear-gradient(90deg,${C.green},${C.coral})` }} />
          {marker('Vous · ' + youLabel, youLabel, C.teal, true)}
          {marker('Marchand · ' + mp, mp === 'Abstention' ? 'Neutre' : mp, (groups[deputy.group]?.color || C.teal), false)}
        </div>
        <Card style={{ marginTop: 18 }}>
          <div style={{ fontSize: 13, fontWeight: 800, color: C.ink, marginBottom: 3 }}>Votre accord se met à jour</div>
          <div style={{ fontSize: 12, color: C.muted, marginBottom: 14 }}>Avec votre députée et chaque groupe</div>
          <div style={{ marginBottom: 14 }}>
            <Gauge pct={deputy.accord} color={groups[deputy.group]?.color || C.teal} label={deputy.name} sub={`Votre députée (${groups[deputy.group]?.name || deputy.group})`} />
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 12, paddingTop: 4, borderTop: '1px solid ' + C.line }}>
            {agree.map(a => <div key={a.g}><Gauge pct={a.pct} color={groups[a.g]?.color || C.muted} label={groups[a.g]?.name || a.g} /></div>)}
          </div>
        </Card>
        <div style={{ marginTop: 18, display: 'flex', flexDirection: 'column', gap: 10 }}>
          <PrimaryButton label={`Voir la fiche de ${deputy.name}`} onClick={() => go('elu')} />
          <PrimaryButton label="Revenir au récap" onClick={() => tab('home')} ghost />
        </div>
      </div>
    </Pad>
  );
}
