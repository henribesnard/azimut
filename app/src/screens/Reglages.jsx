import { AppBar, Pad, Badge } from '../components';
import { C } from '../data';
import { useApp } from '../context';

export default function Reglages() {
  const { go } = useApp();

  const item = (ic, t, s, onClick, col) => (
    <button key={t} onClick={onClick} style={{ width: '100%', textAlign: 'left', display: 'flex', alignItems: 'center', gap: 13, padding: '15px 16px', borderRadius: 16, background: C.surf, border: '1px solid ' + C.line, cursor: 'pointer', fontFamily: 'Hanken Grotesk' }}>
      <div style={{ width: 38, height: 38, borderRadius: 11, background: (col || C.teal) + '14', color: col || C.teal, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 17 }}>{ic}</div>
      <div style={{ flex: 1 }}>
        <div style={{ fontSize: 14.5, fontWeight: 700, color: C.ink }}>{t}</div>
        {s && <div style={{ fontSize: 12, color: C.muted, marginTop: 2 }}>{s}</div>}
      </div>
      <span style={{ fontSize: 20, color: C.muted }}>{'\u203A'}</span>
    </button>
  );

  return (
    <Pad>
      <AppBar title="Profil & réglages" back />
      <div style={{ padding: '4px 20px 0' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 14, padding: 16, borderRadius: 18, background: 'linear-gradient(120deg,' + C.teal + '12,' + C.amber + '10)', border: '1px solid ' + C.line }}>
          <div style={{ width: 56, height: 56, borderRadius: '50%', background: C.teal, color: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 22, fontWeight: 800 }}>C</div>
          <div style={{ flex: 1 }}>
            <div style={{ fontSize: 18, fontWeight: 800, color: C.ink }}>Camille</div>
            <div style={{ fontSize: 12.5, color: C.muted, marginTop: 2 }}>2ᵉ circ. du Val-Fleuri</div>
          </div>
        </div>
        <div style={{ padding: '14px 2px 4px' }}><Badge /></div>
        <div style={{ display: 'flex', flexDirection: 'column', gap: 10, marginTop: 8 }}>
          {item('\u2735', 'Mon profil de valeurs', 'Revoir et affiner ma boussole', () => go('result'))}
          {item('\uD83D\uDD12', 'Confidentialité & méthodologie', 'Vos données, et comment Azimut choisit les votes', () => go('confidentialite'))}
          {item('\uD83C\uDF19', 'Aperçu du mode sombre', 'Voir l\u2019app en thème nuit', () => go('darkpreview'), '#5B6FB0')}
          {item('\uD83D\uDD14', 'Notification hebdo', 'Aperçu de l\u2019alerte du récap', () => go('notification'), C.amber)}
        </div>
        <div style={{ textAlign: 'center', fontFamily: 'Newsreader', fontStyle: 'italic', fontSize: 14.5, color: C.teal, padding: '24px 0 0' }}>Démocratiquement vôtre.</div>
      </div>
    </Pad>
  );
}
