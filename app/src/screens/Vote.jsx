import { AppBar, Card, Pad, TagChip, OutcomePill, VotePill, Avatar, ArgList } from '../components';
import { GroupBars } from '../charts';
import { C } from '../data';
import { useApp } from '../context';

export default function Vote() {
  const { state, castFeed, votes, voteDetails, deputy, groups } = useApp();
  const vBasic = votes[state.revealVote] || votes[0];
  const v = voteDetails[vBasic?.id] || vBasic || {};

  return (
    <Pad>
      <AppBar title="Vote" back />
      <div style={{ padding: '4px 20px 0' }}>
        <TagChip text={v.theme} bg={C.teal + '12'} color={C.teal} />
        <h1 style={{ margin: '12px 0 12px', fontSize: 24, lineHeight: 1.2, fontWeight: 800, color: C.ink, letterSpacing: '-.01em', textWrap: 'balance' }}>{v.title}</h1>
        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          <OutcomePill outcome={v.outcome} />
          <span style={{ fontSize: 13, color: C.muted }}>{v.nPour} pour · {v.nContre} contre</span>
        </div>

        <div style={{ marginTop: 18, padding: '15px 16px', borderRadius: 16, background: '#FCF3E4', border: '1px solid #F1DDB6' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 7, fontSize: 12.5, fontWeight: 800, color: '#A66A1E', textTransform: 'uppercase', letterSpacing: '.03em' }}>{'\uD83D\uDCA1'} Ce que ça change concrètement</div>
          <p style={{ margin: '7px 0 0', fontSize: 14, lineHeight: 1.5, color: '#5b4d31' }}>{v.change}</p>
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: 14, marginTop: 18 }}>
          <Card style={{ padding: 16 }}>
            <div style={{ fontSize: 13, fontWeight: 800, color: C.green, marginBottom: 10 }}>Arguments pour</div>
            <ArgList items={v.pour || []} kind="pour" />
          </Card>
          <Card style={{ padding: 16 }}>
            <div style={{ fontSize: 13, fontWeight: 800, color: C.coral, marginBottom: 10 }}>Arguments contre</div>
            <ArgList items={v.contre || []} kind="contre" />
          </Card>
        </div>

        <Card style={{ marginTop: 14 }}>
          <div style={{ fontSize: 13, fontWeight: 800, color: C.ink, marginBottom: 4 }}>Répartition par groupe</div>
          <div style={{ fontSize: 12, color: C.muted, marginBottom: 12 }}>Part favorable au texte, par groupe</div>
          <GroupBars v={v} groups={groups} />
        </Card>

        <div style={{ marginTop: 14, padding: '15px 16px', borderRadius: 16, background: C.teal + '0e', border: '1px solid ' + C.teal + '2a', display: 'flex', alignItems: 'center', gap: 12 }}>
          <Avatar name={deputy.name} group={deputy.group} size={40} />
          <div style={{ flex: 1 }}>
            <div style={{ fontSize: 11.5, color: C.muted, fontWeight: 600 }}>Le vote de votre députée</div>
            <div style={{ fontSize: 15, fontWeight: 800, color: C.ink }}>{deputy.name}</div>
          </div>
          <VotePill v={v.mp} />
        </div>

        <div style={{ fontSize: 11.5, color: C.muted, lineHeight: 1.5, margin: '14px 2px 0' }}>{'\u24D8'} {v.source}</div>

        <div style={{ marginTop: 20, padding: 18, borderRadius: 20, background: C.surf, border: '1px solid ' + C.line }}>
          <div style={{ fontSize: 16, fontWeight: 800, color: C.ink, textAlign: 'center', marginBottom: 14 }}>Et vous, vous votez quoi ?</div>
          <div style={{ display: 'flex', gap: 11 }}>
            <button onClick={() => castFeed(v.id, 'pour')} style={{ flex: 1, padding: 15, borderRadius: 15, border: 'none', background: C.green, color: '#fff', fontFamily: 'Hanken Grotesk', fontSize: 15.5, fontWeight: 800, cursor: 'pointer' }}>Pour</button>
            <button onClick={() => castFeed(v.id, 'contre')} style={{ flex: 1, padding: 15, borderRadius: 15, border: 'none', background: C.coral, color: '#fff', fontFamily: 'Hanken Grotesk', fontSize: 15.5, fontWeight: 800, cursor: 'pointer' }}>Contre</button>
          </div>
        </div>
      </div>
    </Pad>
  );
}
