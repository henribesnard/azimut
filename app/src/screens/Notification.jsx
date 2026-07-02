import { Mark } from '../components';
import { C } from '../data';
import { useApp } from '../context';

export default function Notification() {
  const { tab, back } = useApp();

  return (
    <div style={{ minHeight: '100%', background: 'linear-gradient(165deg,#11403E 0%,#0A2E2C 55%,#081f1e 100%)', display: 'flex', flexDirection: 'column', position: 'relative' }}>
      <div style={{ textAlign: 'center', color: 'rgba(243,241,234,.95)', paddingTop: 96 }}>
        <div style={{ fontSize: 74, fontWeight: 700, letterSpacing: '-.02em', lineHeight: 1 }}>9:41</div>
        <div style={{ fontSize: 16, marginTop: 6, opacity: .8 }}>mardi 23 juin</div>
      </div>
      <div style={{ margin: '48px 16px 0', padding: 16, borderRadius: 22, background: 'rgba(251,250,247,.94)', backdropFilter: 'blur(14px)', boxShadow: '0 18px 40px -16px rgba(0,0,0,.5)', animation: 'az-up .5s both' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 10 }}>
          <Mark size={28} />
          <span style={{ fontSize: 13, fontWeight: 800, color: C.ink, flex: 1 }}>AZIMUT</span>
          <span style={{ fontSize: 12, color: C.muted }}>maintenant</span>
        </div>
        <div style={{ fontSize: 15.5, fontWeight: 800, color: C.ink, lineHeight: 1.3 }}>Votre récap de la semaine est prêt {'\uD83E\uDDED'}</div>
        <div style={{ fontSize: 14, color: '#4a544f', marginTop: 5, lineHeight: 1.4 }}>3 nouveaux votes à l'Assemblée — dont 1 où vous divergez d'Hélène Marchand.</div>
      </div>
      <div style={{ flex: 1 }} />
      <div style={{ padding: '0 22px 30px', display: 'flex', flexDirection: 'column', gap: 12 }}>
        <div style={{ textAlign: 'center', fontFamily: 'Newsreader', fontStyle: 'italic', fontSize: 15, color: 'rgba(243,241,234,.85)' }}>Démocratiquement vôtre.</div>
        <button onClick={() => tab('home')} style={{ width: '100%', padding: 15, borderRadius: 16, border: 'none', background: 'rgba(251,250,247,.96)', color: C.tealDeep, fontFamily: 'Hanken Grotesk', fontSize: 16, fontWeight: 800, cursor: 'pointer' }}>Ouvrir mon récap</button>
        <button onClick={back} style={{ width: '100%', padding: 12, borderRadius: 16, border: 'none', background: 'transparent', color: 'rgba(243,241,234,.7)', fontFamily: 'Hanken Grotesk', fontSize: 14, fontWeight: 600, cursor: 'pointer' }}>Retour</button>
      </div>
    </div>
  );
}
