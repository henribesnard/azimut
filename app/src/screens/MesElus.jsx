import { Avatar, GroupChip, Badge, ProfileBtn, Pad } from '../components';
import { C } from '../data';
import { useApp } from '../context';

export default function MesElus() {
  const { go, deputy, senators } = useApp();

  const row = (p, role, onClick) => (
    <button key={p.name} onClick={onClick} style={{ width: '100%', textAlign: 'left', display: 'flex', alignItems: 'center', gap: 13, padding: 16, borderRadius: 18, background: C.surf, border: '1px solid ' + C.line, cursor: 'pointer', fontFamily: 'Hanken Grotesk', boxShadow: '0 10px 24px -20px rgba(20,40,38,.3)' }}>
      <Avatar name={p.name} group={p.group} size={48} />
      <div style={{ flex: 1 }}>
        <div style={{ fontSize: 11.5, color: C.muted, fontWeight: 700, textTransform: 'uppercase', letterSpacing: '.03em' }}>{role}</div>
        <div style={{ fontSize: 16, fontWeight: 800, color: C.ink, margin: '2px 0 6px' }}>{p.name}</div>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <GroupChip group={p.group} sm />
          <span style={{ fontSize: 12, color: C.muted }}>Accord {p.accord} %</span>
        </div>
      </div>
      <span style={{ fontSize: 22, color: C.muted }}>{'\u203A'}</span>
    </button>
  );

  return (
    <Pad>
      <div style={{ padding: '58px 20px 8px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <span style={{ fontSize: 26, fontWeight: 800, letterSpacing: '-.02em', color: C.ink }}>Mes élus</span>
        <ProfileBtn />
      </div>
      <div style={{ padding: '0 20px' }}>
        <div style={{ fontSize: 13.5, color: C.muted }}>2ᵉ circ. du Val-Fleuri</div>
      </div>
      <div style={{ padding: '14px 20px 0' }}><Badge /></div>
      <div style={{ padding: '16px 20px 0', display: 'flex', flexDirection: 'column', gap: 12 }}>
        <div style={{ fontSize: 12.5, fontWeight: 800, color: C.muted, textTransform: 'uppercase', letterSpacing: '.04em' }}>Assemblée nationale</div>
        {row({ name: deputy.name, group: deputy.group, accord: deputy.accord }, 'Votre députée', () => go('elu'))}
        <div style={{ fontSize: 12.5, fontWeight: 800, color: C.muted, textTransform: 'uppercase', letterSpacing: '.04em', marginTop: 6 }}>Sénat</div>
        {senators.map(s => row(s, 'Sénateur·rice du département', () => go('elu')))}
        <div style={{ marginTop: 8, padding: 18, borderRadius: 18, background: C.soft, border: '1.5px dashed ' + C.line, display: 'flex', alignItems: 'center', gap: 13 }}>
          <div style={{ width: 48, height: 48, borderRadius: '50%', background: '#E6E3D8', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 22 }}>{'\uD83C\uDFDB\uFE0F'}</div>
          <div style={{ flex: 1 }}>
            <div style={{ fontSize: 15, fontWeight: 800, color: C.ink }}>Maire & conseil municipal</div>
            <div style={{ fontSize: 12.5, color: C.muted, marginTop: 3 }}>Bientôt — en cours de déploiement (phase pilote)</div>
          </div>
        </div>
      </div>
    </Pad>
  );
}
