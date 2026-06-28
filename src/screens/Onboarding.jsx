import { Lockup, Badge, PrimaryButton } from '../components';
import { C } from '../data';
import { useApp } from '../context';

export default function Onboarding() {
  const { go } = useApp();

  const feat = (ic, t, s) => (
    <div key={t} style={{ display: 'flex', gap: 13, alignItems: 'flex-start' }}>
      <div style={{ flexShrink: 0, width: 42, height: 42, borderRadius: 13, background: C.teal + '14', color: C.teal, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 20 }}>{ic}</div>
      <div>
        <div style={{ fontSize: 14.5, fontWeight: 700, color: C.ink }}>{t}</div>
        <div style={{ fontSize: 13, color: C.muted, lineHeight: 1.45, marginTop: 2 }}>{s}</div>
      </div>
    </div>
  );

  return (
    <div style={{ minHeight: '100%', display: 'flex', flexDirection: 'column', background: C.bg }}>
      <div style={{ padding: '62px 26px 0', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <Lockup size={30} />
        <Badge />
      </div>
      <div style={{ padding: '34px 26px 0' }}>
        <div style={{ fontSize: 30 }}>{'\uD83D\uDC4B'}</div>
        <h1 style={{ margin: '14px 0 0', fontSize: 30, lineHeight: 1.12, fontWeight: 800, letterSpacing: '-.02em', color: C.ink, textWrap: 'balance' }}>
          Faisons le point sur ce qui compte pour vous.
        </h1>
        <p style={{ margin: '14px 0 0', fontSize: 15, lineHeight: 1.5, color: '#56615b' }}>
          Azimut part des enjeux concrets — jamais des partis — pour vous aider à savoir où vous vous situez, puis suivre comment vos élus votent vraiment.
        </p>
      </div>
      <div style={{ padding: '26px 26px 0', display: 'flex', flexDirection: 'column', gap: 18 }}>
        {feat('\u25C8', 'On part des enjeux', 'Quelques cartes concrètes, pas de jargon ni d\u2019étiquette.')}
        {feat('\u2735', 'Votre profil de valeurs', 'Une boussole personnelle sur 6 grands axes.')}
        {feat('\u2691', 'Vos élus, toute l\u2019année', 'Chaque semaine, leurs votes réels reformulés simplement.')}
      </div>
      <div style={{ flex: 1, minHeight: 18 }} />
      <div style={{ padding: '10px 26px 34px' }}>
        <div style={{ textAlign: 'center', fontFamily: 'Newsreader', fontStyle: 'italic', fontSize: 15.5, color: C.teal, marginBottom: 16 }}>Démocratiquement vôtre.</div>
        <PrimaryButton label="Commencer" onClick={() => go('swipe')} />
      </div>
    </div>
  );
}
