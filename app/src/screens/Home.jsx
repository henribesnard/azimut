import { Mark, Badge, Card, Pad, TagChip, OutcomePill, VotePill, ProfileBtn } from '../components';
import { C } from '../data';
import { useApp } from '../context';

export default function Home() {
  const { openVote, votes } = useApp();
  const week = votes.slice(0, 3);
  return (
    <Pad>
      <div style={{ padding: '58px 20px 0', display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
        <div>
          <div style={{ fontSize: 13, color: C.muted, fontWeight: 600 }}>Bonjour Camille</div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginTop: 2 }}>
            <Mark size={26} />
            <span style={{ fontSize: 22, fontWeight: 800, letterSpacing: '-.02em', color: C.ink }}>Azimut</span>
          </div>
        </div>
        <ProfileBtn />
      </div>
      <div style={{ margin: '18px 18px 0', padding: '16px 18px', borderRadius: 20, background: 'linear-gradient(120deg,#0E6E6B,#0A4F4D)', color: '#fff', position: 'relative', overflow: 'hidden' }}>
        <div style={{ position: 'absolute', right: -20, top: -20, opacity: .18 }}><Mark size={120} dark /></div>
        <div style={{ position: 'absolute', left: 0, top: 0, bottom: 0, width: 4, display: 'flex', flexDirection: 'column' }}>
          <div style={{ flex: 1, background: '#4A6AA0' }} />
          <div style={{ flex: 1, background: '#EFEFE7' }} />
          <div style={{ flex: 1, background: '#BE4A3F' }} />
        </div>
        <div style={{ fontFamily: 'Newsreader', fontStyle: 'italic', fontSize: 13, opacity: .85 }}>Récap de l'hémicycle</div>
        <div style={{ fontSize: 20, fontWeight: 800, marginTop: 3 }}>Votre semaine en 3 votes</div>
        <div style={{ fontSize: 13, opacity: .85, marginTop: 4 }}>Semaine du 22 juin · Val-Fleuri</div>
      </div>
      <div style={{ padding: '14px 20px 4px' }}><Badge /></div>
      <div style={{ padding: '4px 18px 0', display: 'flex', flexDirection: 'column', gap: 14 }}>
        {week.map((v) => (
          <Card key={v.id} style={{ padding: 16 }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <TagChip text={v.theme} bg={C.soft} />
              <OutcomePill outcome={v.outcome} />
            </div>
            <div style={{ fontSize: 17, fontWeight: 800, lineHeight: 1.25, color: C.ink, margin: '12px 0 10px', letterSpacing: '-.01em' }}>{v.title}</div>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: 13, color: C.muted }}>
              Hélène Marchand : <VotePill v={v.mp} />
            </div>
            <div style={{ display: 'flex', gap: 9, marginTop: 14 }}>
              <button onClick={() => openVote(votes.indexOf(v))} style={{ flex: 1, padding: 12, borderRadius: 13, border: '1.5px solid ' + C.line, background: C.surf, color: C.ink, fontFamily: 'Hanken Grotesk', fontSize: 13.5, fontWeight: 700, cursor: 'pointer' }}>Détails</button>
              <button onClick={() => openVote(votes.indexOf(v))} style={{ flex: 2, padding: 12, borderRadius: 13, border: 'none', background: C.teal, color: '#fff', fontFamily: 'Hanken Grotesk', fontSize: 13.5, fontWeight: 700, cursor: 'pointer' }}>Et vous, vous votez quoi ?</button>
            </div>
          </Card>
        ))}
      </div>
      <div style={{ textAlign: 'center', fontFamily: 'Newsreader', fontStyle: 'italic', fontSize: 15, color: C.teal, padding: '26px 24px 8px' }}>Démocratiquement vôtre.</div>
    </Pad>
  );
}
