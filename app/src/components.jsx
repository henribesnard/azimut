import { C } from './data';
import { useApp } from './context';

export function Mark({ size, anim, shadow, dark }) {
  const id = 'azg' + size + (dark ? 'd' : '');
  return (
    <svg width={size} height={size} viewBox="0 0 100 100" style={{ display: 'block', filter: shadow ? 'drop-shadow(0 12px 26px rgba(10,79,77,.4))' : 'none' }}>
      <defs>
        <linearGradient id={id} x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#15827F" />
          <stop offset="100%" stopColor="#0A4F4D" />
        </linearGradient>
      </defs>
      <circle cx={50} cy={50} r={46} fill={`url(#${id})`} />
      <circle cx={50} cy={50} r={33} fill="none" stroke="rgba(255,255,255,.20)" strokeWidth={1.4} />
      <line x1={50} y1={9.5} x2={50} y2={16.5} stroke="rgba(255,255,255,.6)" strokeWidth={2} strokeLinecap="round" />
      <path d="M50 29 A21 21 0 0 1 62.9 33.5" fill="none" stroke="rgba(255,255,255,.85)" strokeWidth={2.4} strokeLinecap="round" />
      <circle cx={50} cy={29} r={1.9} fill="rgba(255,255,255,.9)" />
      <g style={{ transformOrigin: '50px 50px', animation: anim ? 'az-needle 1.3s cubic-bezier(.2,.8,.2,1) both' : 'none' }}>
        <polygon points="53.55,52.77 46.45,47.23 58.38,35.61 61.92,38.39" fill="#4A6AA0" />
        <polygon points="61.92,38.39 58.38,35.61 70.3,24.0" fill="#BE4A3F" />
      </g>
      <circle cx={50} cy={50} r={5.5} fill="#FBFAF7" />
      <circle cx={50} cy={50} r={2.3} fill="#0A4F4D" />
    </svg>
  );
}

export function Tricolore({ w, h: hgt = 4, op, line: lineMode, dark }) {
  return (
    <div style={{ display: 'flex', width: w, height: hgt, borderRadius: hgt / 2, overflow: 'hidden', opacity: op != null ? op : 1, boxShadow: lineMode ? 'none' : '0 1px 2px rgba(20,40,38,.12)' }}>
      <div style={{ flex: 1, background: '#4A6AA0' }} />
      <div style={{ flex: 1, background: dark ? '#E7E6DD' : '#EFEFE7' }} />
      <div style={{ flex: 1, background: '#BE4A3F' }} />
    </div>
  );
}

export function Lockup({ size = 34, dark }) {
  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
      <Mark size={size} dark={dark} />
      <span style={{ fontSize: size * 0.72, fontWeight: 800, letterSpacing: '-.02em', color: dark ? '#F3F1EA' : '#15302E' }}>Azimut</span>
    </div>
  );
}

export function Badge({ dark }) {
  const { state } = useApp();
  if (!state.error) return null;
  return (
    <div style={{ display: 'inline-flex', alignItems: 'center', gap: 6, padding: '5px 10px', borderRadius: 999, background: dark ? 'rgba(244,166,90,.15)' : '#FBEFDD', border: '1px solid ' + (dark ? 'rgba(244,166,90,.3)' : '#F1D7A8') }}>
      <span style={{ width: 6, height: 6, borderRadius: 3, background: '#E8923A' }} />
      <span style={{ fontSize: 11, fontWeight: 700, letterSpacing: '.01em', color: dark ? '#F4C98A' : '#A66A1E' }}>Données fictives — démo</span>
    </div>
  );
}

export function Avatar({ name, group, size }) {
  const { groups } = useApp();
  const G = groups[group] || {};
  const init = name.split(' ').map(w => w[0]).join('').slice(0, 2);
  return (
    <div style={{ width: size, height: size, borderRadius: '50%', flexShrink: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', background: G.color + '22', color: G.color, fontWeight: 800, fontSize: size * 0.38, border: '2px solid ' + G.color + '40' }}>
      {init}
    </div>
  );
}

export function GroupChip({ group, full, sm }) {
  const { groups } = useApp();
  const G = groups[group] || {};
  return (
    <span style={{ display: 'inline-flex', alignItems: 'center', gap: 6, padding: '3px 9px 3px 7px', borderRadius: 999, background: G.color + '18', fontSize: sm ? 11 : 12, fontWeight: 700, color: G.color }}>
      <span style={{ width: 7, height: 7, borderRadius: 4, background: G.color }} />
      {full ? G.name : G.short}
    </span>
  );
}

export function TagChip({ text, bg, color }) {
  return (
    <span style={{ display: 'inline-block', padding: '4px 10px', borderRadius: 999, background: bg || C.soft, fontSize: 11.5, fontWeight: 700, letterSpacing: '.02em', color: color || C.muted, textTransform: 'uppercase' }}>
      {text}
    </span>
  );
}

export function OutcomePill({ outcome }) {
  const ok = outcome === 'Adopté';
  const col = ok ? '#3F8F52' : '#C5594B';
  const bg = ok ? '#E7F1E5' : '#F7E5E1';
  return (
    <span style={{ display: 'inline-flex', alignItems: 'center', gap: 5, padding: '4px 10px', borderRadius: 999, background: bg, color: col, fontSize: 12, fontWeight: 800 }}>
      <span style={{ fontSize: 12 }}>{ok ? '\u2713' : '\u2715'}</span>
      {outcome}
    </span>
  );
}

export function VotePill({ v }) {
  const map = { 'Pour': ['#3F8F52', '#E7F1E5'], 'Contre': ['#C5594B', '#F7E5E1'], 'Abstention': ['#9A8246', '#F3ECD8'] };
  const [col, bg] = map[v] || ['#7C857E', '#EEEDE6'];
  return (
    <span style={{ display: 'inline-flex', alignItems: 'center', padding: '3px 9px', borderRadius: 7, background: bg, color: col, fontSize: 11.5, fontWeight: 800 }}>
      {v}
    </span>
  );
}

export function PrimaryButton({ label, onClick, ghost, amber: isAmber }) {
  return (
    <button onClick={onClick} style={{
      width: '100%', padding: '15px 18px', borderRadius: 16, border: ghost ? '1.5px solid ' + C.line : 'none',
      cursor: 'pointer', fontFamily: 'Hanken Grotesk', fontSize: 16, fontWeight: 700,
      color: ghost ? C.teal : '#fff',
      background: ghost ? 'transparent' : (isAmber ? C.amber : C.teal),
      boxShadow: ghost ? 'none' : '0 8px 20px -8px ' + (isAmber ? 'rgba(232,146,58,.6)' : 'rgba(14,110,107,.55)'),
      display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 8,
    }}>
      {label}
    </button>
  );
}

export function AppBar({ title, back: showBack, action, border }) {
  const { back } = useApp();
  const backBtn = showBack ? (
    <button onClick={back} style={{ width: 38, height: 38, borderRadius: 12, border: '1px solid ' + C.line, background: C.surf, cursor: 'pointer', fontSize: 22, lineHeight: 1, color: C.ink, display: 'flex', alignItems: 'center', justifyContent: 'center', paddingBottom: 3 }}>
      ‹
    </button>
  ) : <div style={{ width: 38 }} />;
  const right = action || <div style={{ width: 38 }} />;
  return (
    <div style={{ position: 'sticky', top: 0, zIndex: 30, display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 10, padding: '58px 18px 12px', background: 'rgba(251,250,247,.92)', backdropFilter: 'blur(12px)', borderBottom: border ? '1px solid ' + C.line : 'none' }}>
      {backBtn}
      <span style={{ fontSize: 17, fontWeight: 800, color: C.ink, flex: 1, textAlign: 'center' }}>{title}</span>
      {right}
    </div>
  );
}

export function ProfileBtn() {
  const { go } = useApp();
  return (
    <button onClick={() => go('reglages')} style={{ width: 38, height: 38, borderRadius: '50%', border: 'none', cursor: 'pointer', background: C.teal + '18', color: C.teal, fontWeight: 800, fontSize: 15, fontFamily: 'Hanken Grotesk' }}>
      C
    </button>
  );
}

export function Card({ children, style }) {
  return (
    <div style={{ background: C.surf, borderRadius: 20, border: '1px solid ' + C.line, boxShadow: '0 1px 2px rgba(20,40,38,.04),0 12px 26px -18px rgba(20,40,38,.18)', padding: 18, ...style }}>
      {children}
    </div>
  );
}

export function Pad({ children, pb = 108, bg }) {
  return (
    <div style={{ minHeight: '100%', paddingBottom: pb, background: bg || C.bg }}>
      {children}
    </div>
  );
}

export function ThemeIcon({ name, size = 24, color }) {
  const P = (d, extra) => <path key={d.slice(0, 8)} d={d} {...extra} />;
  let kids;
  switch (name) {
    case 'Logement': kids = [P('M3 10.8 12 3.5l9 7.3'), P('M5.2 9.4V20h13.6V9.4'), P('M9.6 20v-5.4h4.8V20')]; break;
    case 'Climat': kids = [P('M12 21v-8'), P('M12 13c0-3.3-2.2-5.5-5.5-5.5C6.5 10.8 8.7 13 12 13Z'), P('M12 11.5c0-3.3 2.2-5.5 5.5-5.5C17.5 9.3 15.3 11.5 12 11.5Z')]; break;
    case 'Santé': kids = [P('M12 20.3S4.6 15.7 4.6 10.4A3.6 3.6 0 0 1 12 7.2a3.6 3.6 0 0 1 7.4 3.2c0 5.3-7.4 9.9-7.4 9.9Z'), P('M7.5 12.2h2.2l1-2 1.7 3.4 1.1-1.7h2.6', { strokeWidth: 1.6 })]; break;
    case 'Justice': kids = [P('M12 4.5v15'), P('M9 19.5h6'), P('M5 8h14'), P('M12 5.4 6 7.4M12 5.4 18 7.4', { strokeWidth: 1.5 }), P('M3 12.5a3 3 0 0 0 6 0L6 8Z'), P('M15 12.5a3 3 0 0 0 6 0L18 8Z')]; break;
    case 'Pouvoir d\u2019achat': kids = [P('M4 8.6A1.6 1.6 0 0 1 5.6 7H16.5a2.4 2.4 0 0 1 2.4 2.4V16a2.4 2.4 0 0 1-2.4 2.4H6.4A2.4 2.4 0 0 1 4 16V8.6Z'), P('M14.6 11.8h4.3v3h-4.3a1.5 1.5 0 0 1 0-3Z'), P('M16.4 13.3h.01', { strokeWidth: 2.2 })]; break;
    case 'Europe': kids = [<circle key="c" cx={12} cy={12} r={8.4} />, P('M3.6 12h16.8'), P('M12 3.6c2.6 2.3 2.6 14.5 0 16.8M12 3.6c-2.6 2.3-2.6 14.5 0 16.8')]; break;
    default: kids = [<circle key="c" cx={12} cy={12} r={8} />];
  }
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth={1.9} strokeLinecap="round" strokeLinejoin="round">
      {kids}
    </svg>
  );
}

export function ArgList({ items, kind }) {
  const pro = kind === 'pour';
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
      {items.map((t, i) => (
        <div key={i} style={{ display: 'flex', gap: 9, alignItems: 'flex-start' }}>
          <span style={{ flexShrink: 0, marginTop: 1, width: 18, height: 18, borderRadius: '50%', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 11, fontWeight: 800, background: (pro ? C.green : C.coral) + '1e', color: pro ? C.green : C.coral }}>
            {pro ? '+' : '\u2212'}
          </span>
          <span style={{ fontSize: 13.5, lineHeight: 1.45, color: '#3a4541' }}>{t}</span>
        </div>
      ))}
    </div>
  );
}
