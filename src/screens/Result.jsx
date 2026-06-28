import { AppBar, Card, Pad, PrimaryButton } from '../components';
import { Radar } from '../charts';
import { C, RADAR_DATA } from '../data';
import { useApp } from '../context';

export default function Result() {
  const { go } = useApp();
  return (
    <Pad>
      <AppBar title="Votre profil de valeurs" />
      <div style={{ padding: '4px 22px 0' }}>
        <div style={{ display: 'flex', justifyContent: 'center', padding: '8px 0 4px' }}>
          <Radar vals={RADAR_DATA} size={268} color={C.teal} />
        </div>
        <Card style={{ marginTop: 6 }}>
          <div style={{ fontSize: 13, fontWeight: 800, letterSpacing: '.04em', textTransform: 'uppercase', color: C.amber }}>Votre boussole</div>
          <p style={{ margin: '8px 0 0', fontSize: 15, lineHeight: 1.55, color: '#3a4541' }}>
            Vous penchez nettement vers l'écologie et le social, avec une approche mesurée sur l'économie et la sécurité. Ni dogmatique, ni indifférente : un profil attentif à l'équité et au long terme.
          </p>
        </Card>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8, margin: '14px 2px 0', fontSize: 12.5, color: C.muted }}>
          <span style={{ fontSize: 14 }}>{'\uD83D\uDD12'}</span> Profil calculé sur votre appareil. Vous pourrez l'affiner à tout moment.
        </div>
        <div style={{ marginTop: 20 }}>
          <PrimaryButton label="Trouver mes élus" onClick={() => go('localisation')} />
        </div>
      </div>
    </Pad>
  );
}
