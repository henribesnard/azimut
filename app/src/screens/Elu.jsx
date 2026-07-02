import { AppBar, Card, Pad, Avatar, GroupChip, VotePill } from '../components';
import { Gauge } from '../charts';
import { C } from '../data';
import { useApp } from '../context';

export default function Elu() {
  const { state, openVote, toggleFollow, go, votes, voteDetails, deputy } = useApp();
  const d = deputy;
  const marquants = votes.slice(0, 4).map(v => {
    const mp = voteDetails[v.id]?.mp || v.mp || 'Pour';
    const same = (state.castVote && state.castVote.voteId === v.id) ? (state.castVote.position.toLowerCase() === mp.toLowerCase()) : (mp === 'Pour');
    return { v: { ...v, mp }, same };
  });

  return (
    <Pad>
      <AppBar title="Fiche élu" back action={
        <button onClick={toggleFollow} style={{ padding: '8px 14px', borderRadius: 999, border: 'none', cursor: 'pointer', fontFamily: 'Hanken Grotesk', fontSize: 13, fontWeight: 800, background: state.followed ? C.teal : C.teal + '16', color: state.followed ? '#fff' : C.teal }}>
          {state.followed ? '\u2713 Suivi' : '+ Suivre'}
        </button>
      } />
      <div style={{ padding: '4px 20px 0' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 15 }}>
          <Avatar name={d.name} group={d.group} size={72} />
          <div style={{ flex: 1 }}>
            <div style={{ fontSize: 21, fontWeight: 800, color: C.ink, letterSpacing: '-.01em' }}>{d.name}</div>
            <div style={{ marginTop: 6 }}><GroupChip group={d.group} full /></div>
            <div style={{ fontSize: 12.5, color: C.muted, marginTop: 6 }}>{d.circ}</div>
          </div>
        </div>

        <div style={{ display: 'flex', gap: 10, marginTop: 18 }}>
          {[['Participation', d.participation + ' %'], ['Loyauté au groupe', d.loyaute + ' %'], ['Mon accord', d.accord + ' %']].map((s, i) => (
            <div key={i} style={{ flex: 1, padding: '13px 10px', borderRadius: 15, background: C.surf, border: '1px solid ' + C.line, textAlign: 'center' }}>
              <div style={{ fontSize: 19, fontWeight: 800, color: i === 2 ? C.teal : C.ink }}>{s[1]}</div>
              <div style={{ fontSize: 10.5, color: C.muted, marginTop: 3, lineHeight: 1.2 }}>{s[0]}</div>
            </div>
          ))}
        </div>

        <Card style={{ marginTop: 14 }}>
          <Gauge pct={d.accord} color={C.teal} label="Votre accord global avec Hélène Marchand" sub="Sur les votes que vous avez suivis" />
        </Card>

        <div style={{ fontSize: 15, fontWeight: 800, color: C.ink, margin: '22px 2px 12px' }}>Votes marquants</div>
        <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
          {marquants.map(({ v, same }, i) => (
            <button key={i} onClick={() => openVote(votes.indexOf(votes.find(x => x.id === v.id)))} style={{ textAlign: 'left', display: 'flex', alignItems: 'center', gap: 12, padding: '14px 15px', borderRadius: 16, background: C.surf, border: '1px solid ' + C.line, cursor: 'pointer', fontFamily: 'Hanken Grotesk' }}>
              <div style={{ flex: 1 }}>
                <div style={{ fontSize: 14, fontWeight: 700, color: C.ink, lineHeight: 1.3 }}>{v.title}</div>
                <div style={{ display: 'flex', alignItems: 'center', gap: 7, marginTop: 6, fontSize: 12, color: C.muted }}>Son vote : <VotePill v={v.mp} /></div>
              </div>
              <span style={{ flexShrink: 0, fontSize: 11.5, fontWeight: 800, padding: '5px 9px', borderRadius: 9, background: (same ? C.green : C.coral) + '18', color: same ? C.green : C.coral }}>{same ? 'D\u2019accord' : 'Désaccord'}</span>
            </button>
          ))}
        </div>

        <div style={{ marginTop: 20, display: 'flex', gap: 10 }}>
          <button onClick={toggleFollow} style={{ flex: 1, padding: 14, borderRadius: 15, border: '1.5px solid ' + C.teal + '40', background: C.teal + '10', color: C.teal, fontFamily: 'Hanken Grotesk', fontSize: 15, fontWeight: 700, cursor: 'pointer' }}>
            {state.followed ? '\u2713 Suivi' : 'Suivre'}
          </button>
          <button onClick={() => go('interpeller')} style={{ flex: 1, padding: 14, borderRadius: 15, border: 'none', background: C.amber, color: '#fff', fontFamily: 'Hanken Grotesk', fontSize: 15, fontWeight: 700, cursor: 'pointer', boxShadow: '0 8px 18px -8px rgba(232,146,58,.6)' }}>Interpeller</button>
        </div>
      </div>
    </Pad>
  );
}
