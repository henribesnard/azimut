import { Mark, Tricolore, Badge } from '../components';

export default function Splash() {
  return (
    <div style={{ minHeight: '100%', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 26, background: 'radial-gradient(120% 90% at 50% 18%, #15827F 0%, #0E6E6B 45%, #0A4F4D 100%)', color: '#fff', padding: 40 }}>
      <div style={{ animation: 'az-pop .7s cubic-bezier(.2,.8,.2,1) both' }}>
        <Mark size={108} anim shadow />
      </div>
      <div style={{ textAlign: 'center', animation: 'az-fade .8s .3s both', display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
        <div style={{ fontSize: 38, fontWeight: 800, letterSpacing: '-.02em', color: '#F3F1EA' }}>Azimut</div>
        <div style={{ marginTop: 14 }}><Tricolore w={54} op={0.92} h={4} line /></div>
        <div style={{ marginTop: 14, fontFamily: 'Newsreader', fontStyle: 'italic', fontSize: 17, color: 'rgba(243,241,234,.82)' }}>Démocratiquement vôtre.</div>
      </div>
      <div style={{ position: 'absolute', bottom: 54, animation: 'az-fade 1s .8s both' }}><Badge dark /></div>
    </div>
  );
}
