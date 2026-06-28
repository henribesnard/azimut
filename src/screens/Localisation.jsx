import { AppBar, Card, Pad, PrimaryButton, Avatar, GroupChip } from '../components';
import { C, DEPUTY, SENATORS } from '../data';
import { useApp } from '../context';

export default function Localisation() {
  const { tab } = useApp();
  const people = [DEPUTY, ...SENATORS];
  return (
    <Pad>
      <AppBar title="Vos élus près de chez vous" back />
      <div style={{ padding: '4px 22px 0' }}>
        <p style={{ fontSize: 14.5, lineHeight: 1.5, color: '#56615b', margin: '0 0 16px' }}>
          Votre adresse sert uniquement à trouver votre circonscription. Elle reste sur votre appareil.
        </p>
        <div style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '14px 16px', borderRadius: 15, background: C.surf, border: '1.5px solid ' + C.teal + '40' }}>
          <span style={{ fontSize: 17 }}>{'\uD83D\uDCCD'}</span>
          <span style={{ fontSize: 15, color: C.ink, fontWeight: 600 }}>12 rue des Tilleuls, Val-Fleuri</span>
        </div>
        <div style={{ marginTop: 16, height: 140, borderRadius: 18, background: 'linear-gradient(135deg,#E8F0EC,#DCEAE4)', border: '1px solid ' + C.line, position: 'relative', overflow: 'hidden' }}>
          <div style={{ position: 'absolute', inset: 0, backgroundImage: 'linear-gradient(#cfe0d8 1px,transparent 1px),linear-gradient(90deg,#cfe0d8 1px,transparent 1px)', backgroundSize: '26px 26px', opacity: .6 }} />
          <div style={{ position: 'absolute', left: '18%', top: '22%', width: '64%', height: '56%', borderRadius: '40% 55% 50% 45%', background: C.teal + '22', border: '2px dashed ' + C.teal + '88' }} />
          <div style={{ position: 'absolute', left: '48%', top: '46%', fontSize: 24 }}>{'\uD83D\uDCCD'}</div>
        </div>
        <Card style={{ marginTop: 16 }}>
          <div style={{ fontSize: 12.5, fontWeight: 800, letterSpacing: '.04em', textTransform: 'uppercase', color: C.teal }}>Votre circonscription</div>
          <div style={{ fontSize: 18, fontWeight: 800, color: C.ink, margin: '5px 0 14px' }}>2ᵉ circonscription du Val-Fleuri</div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 11 }}>
            {people.map((p, k) => (
              <div key={k} style={{ display: 'flex', alignItems: 'center', gap: 11 }}>
                <Avatar name={p.name} group={p.group} size={36} />
                <div style={{ flex: 1 }}>
                  <div style={{ fontSize: 14, fontWeight: 700, color: C.ink }}>{p.name}</div>
                  <div style={{ fontSize: 12, color: C.muted }}>{k === 0 ? 'Députée' : 'Sénateur·rice'}</div>
                </div>
                <GroupChip group={p.group} sm />
              </div>
            ))}
          </div>
        </Card>
        <div style={{ marginTop: 18 }}>
          <PrimaryButton label="Voir mon récap" onClick={() => tab('home')} />
        </div>
      </div>
    </Pad>
  );
}
