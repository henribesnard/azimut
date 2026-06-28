import { Mark, Badge } from '../components';
import { VOTES } from '../data';
import { useApp } from '../context';

export default function DarkPreview() {
  const { back } = useApp();
  const D = { bg: '#0F1816', surf: '#19241F', line: '#27332D', ink: '#F1EFE7', muted: '#9AA59C', teal: '#3FB3AD', amber: '#F0A858' };
  const week = VOTES.slice(0, 3);

  return (
    <div style={{ minHeight: '100%', background: D.bg, paddingBottom: 40 }}>
      <div style={{ position: 'sticky', top: 0, zIndex: 20, display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '58px 18px 12px', background: 'rgba(15,24,22,.92)', backdropFilter: 'blur(12px)' }}>
        <button onClick={back} style={{ width: 38, height: 38, borderRadius: 12, border: '1px solid ' + D.line, background: D.surf, cursor: 'pointer', fontSize: 22, color: D.ink, paddingBottom: 3 }}>{'\u2039'}</button>
        <span style={{ fontSize: 13, fontWeight: 700, color: D.amber }}>{'\uD83C\uDF19'} Aperçu — mode sombre</span>
        <div style={{ width: 38 }} />
      </div>
      <div style={{ padding: '10px 20px 0', display: 'flex', alignItems: 'center', gap: 8 }}>
        <Mark size={26} />
        <span style={{ fontSize: 22, fontWeight: 800, color: D.ink }}>Azimut</span>
      </div>
      <div style={{ margin: '16px 18px 0', padding: '16px 18px', borderRadius: 20, background: 'linear-gradient(120deg,#125B58,#0C403E)', color: '#EAF5F3' }}>
        <div style={{ fontFamily: 'Newsreader', fontStyle: 'italic', fontSize: 13, opacity: .82 }}>Récap de l'hémicycle</div>
        <div style={{ fontSize: 20, fontWeight: 800, marginTop: 3 }}>Votre semaine en 3 votes</div>
      </div>
      <div style={{ padding: '14px 20px 4px' }}><Badge dark /></div>
      <div style={{ padding: '4px 18px 0', display: 'flex', flexDirection: 'column', gap: 13 }}>
        {week.map(v => (
          <div key={v.id} style={{ background: D.surf, borderRadius: 18, border: '1px solid ' + D.line, padding: 16 }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <span style={{ fontSize: 11, fontWeight: 700, color: D.muted, textTransform: 'uppercase', letterSpacing: '.03em' }}>{v.theme}</span>
              <span style={{ fontSize: 11.5, fontWeight: 800, color: v.outcome === 'Adopté' ? '#62C078' : '#E8806F' }}>{v.outcome}</span>
            </div>
            <div style={{ fontSize: 16.5, fontWeight: 800, color: D.ink, margin: '10px 0 8px', lineHeight: 1.25 }}>{v.title}</div>
            <div style={{ fontSize: 12.5, color: D.muted }}>Hélène Marchand : {v.mp}</div>
          </div>
        ))}
      </div>
      <div style={{ textAlign: 'center', fontFamily: 'Newsreader', fontStyle: 'italic', fontSize: 14.5, color: D.teal, padding: '24px 0 0' }}>Démocratiquement vôtre.</div>
    </div>
  );
}
