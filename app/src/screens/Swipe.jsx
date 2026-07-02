import { AppBar, Badge, TagChip } from '../components';
import { C } from '../data';
import { useApp } from '../context';

export default function Swipe() {
  const { state, answer, issues } = useApp();
  const i = state.swipe;
  const issue = issues[i];
  const total = issues.length;

  const opt = (label, val, color) => (
    <button key={val} onClick={() => answer(issue.id, val)} style={{ flex: '1 1 calc(50% - 6px)', padding: '14px 10px', borderRadius: 15, border: '1.5px solid ' + color + '33', background: color + '10', color, fontFamily: 'Hanken Grotesk', fontSize: 14.5, fontWeight: 700, cursor: 'pointer' }}>
      {label}
    </button>
  );

  const ghost = (off, sc) => (
    <div key={'g' + off} style={{ position: 'absolute', left: '50%', top: off, transform: `translateX(-50%) scale(${sc})`, width: '88%', height: 340, borderRadius: 24, background: C.surf, border: '1px solid ' + C.line, boxShadow: '0 10px 30px -20px rgba(20,40,38,.3)' }} />
  );

  return (
    <div style={{ minHeight: '100%', display: 'flex', flexDirection: 'column', background: C.bg }}>
      <AppBar title={`${i + 1} / ${total}`} back action={<Badge />} />
      <div style={{ padding: '2px 22px 0' }}>
        <div style={{ height: 6, borderRadius: 4, background: '#E9E7DD', overflow: 'hidden' }}>
          <div style={{ width: (i / total * 100) + '%', height: '100%', background: C.amber, borderRadius: 4, transition: 'width .4s' }} />
        </div>
      </div>
      <div style={{ textAlign: 'center', fontSize: 13, color: C.muted, padding: '16px 24px 0' }}>
        Êtes-vous d'accord avec cette idée ?
      </div>
      <div style={{ position: 'relative', margin: '18px 0 0', height: 360 }}>
        {ghost(18, 0.92)}
        {ghost(9, 0.96)}
        <div style={{ position: 'absolute', left: '50%', top: 0, transform: 'translateX(-50%)', width: '90%', minHeight: 340, background: C.surf, borderRadius: 26, border: '1px solid ' + C.line, boxShadow: '0 24px 50px -26px rgba(20,40,38,.4)', padding: 24, display: 'flex', flexDirection: 'column' }}>
          <TagChip text={issue.theme} bg={C.teal + '14'} color={C.teal} />
          <p style={{ margin: '18px 0 0', fontSize: 23, lineHeight: 1.28, fontWeight: 700, color: C.ink, letterSpacing: '-.01em', textWrap: 'pretty' }}>{issue.t}</p>
          <div style={{ flex: 1 }} />
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10 }}>
            {opt('Plutôt pour', 'pour', C.green)}
            {opt('Plutôt contre', 'contre', C.coral)}
            {opt('Neutre', 'neutre', C.amber)}
            {opt('Sans avis', 'sans', C.muted)}
          </div>
        </div>
      </div>
      <div style={{ textAlign: 'center', fontSize: 12.5, color: C.muted, padding: '26px 24px 0' }}>
        Aucune bonne réponse — juste la vôtre.
      </div>
    </div>
  );
}
