import { C } from './data';

export function Radar({ vals, size, color, mini }) {
  const R = size / 2, cx = R, cy = R, rad = R - (mini ? 6 : 30), n = vals.length;
  const pt = (i, r) => {
    const a = -Math.PI / 2 + i * 2 * Math.PI / n;
    return [cx + Math.cos(a) * r, cy + Math.sin(a) * r];
  };

  const rings = [0.25, 0.5, 0.75, 1].map((f, k) => (
    <polygon key={'r' + k} points={vals.map((_, i) => pt(i, rad * f).join(',')).join(' ')} fill="none" stroke="#dfe3da" strokeWidth={1} />
  ));

  const spokes = vals.map((_, i) => {
    const [x, y] = pt(i, rad);
    return <line key={'s' + i} x1={cx} y1={cy} x2={x} y2={y} stroke="#e7eae2" strokeWidth={1} />;
  });

  const dataPts = vals.map((d, i) => pt(i, rad * (d.v / 100)));
  const poly = <polygon points={dataPts.map(p => p.join(',')).join(' ')} fill={color + '33'} stroke={color} strokeWidth={mini ? 2 : 2.5} strokeLinejoin="round" />;

  const dots = mini ? null : dataPts.map((p, i) => (
    <circle key={'d' + i} cx={p[0]} cy={p[1]} r={3.5} fill={color} />
  ));

  const labels = mini ? null : vals.map((d, i) => {
    const [x, y] = pt(i, rad + 18);
    return <text key={'l' + i} x={x} y={y} fill="#5b6660" fontSize={11} fontWeight={600} textAnchor={Math.abs(x - cx) < 6 ? 'middle' : (x > cx ? 'start' : 'end')} dominantBaseline="middle" fontFamily="Hanken Grotesk">{d.axis}</text>;
  });

  const nums = mini ? null : vals.map((d, i) => {
    const p = pt(i, rad * (d.v / 100));
    return <text key={'n' + i} x={p[0]} y={p[1] - 9} fill={color} fontSize={10} fontWeight={700} textAnchor="middle" fontFamily="Hanken Grotesk">{d.v}</text>;
  });

  return (
    <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`} style={{ overflow: 'visible' }}>
      {rings}{spokes}{poly}{dots}{labels}{nums}
    </svg>
  );
}

export function Gauge({ pct, color, label, sub }) {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 7 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 10 }}>
        <span style={{ fontSize: 13.5, fontWeight: 600, color: '#243330', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis', flex: '1 1 auto', minWidth: 0 }}>{label}</span>
        <span style={{ fontSize: 14, fontWeight: 800, color, flexShrink: 0 }}>{pct} %</span>
      </div>
      <div style={{ height: 8, borderRadius: 6, background: '#ebeae3', overflow: 'hidden' }}>
        <div style={{ height: '100%', width: pct + '%', borderRadius: 6, background: color }} />
      </div>
      {sub && <span style={{ fontSize: 11.5, color: '#8a938d' }}>{sub}</span>}
    </div>
  );
}

export function LineChart({ series, w, h, groups }) {
  const pad = 22, n = series[0].vals.length;
  const x = i => pad + i * (w - pad * 2) / (n - 1);
  const y = v => h - 18 - (v / 100) * (h - 30);

  const grid = [0, 50, 100].map((g, k) => (
    <line key={'g' + k} x1={pad} x2={w - 6} y1={y(g)} y2={y(g)} stroke="#ebeae3" strokeWidth={1} />
  ));

  const paths = series.map((s, si) => {
    const d = s.vals.map((v, i) => `${i ? 'L' : 'M'}${x(i).toFixed(1)} ${y(v).toFixed(1)}`).join(' ');
    return <path key={'p' + si} d={d} fill="none" stroke={groups[s.g]?.color || '#999'} strokeWidth={2.5} strokeLinecap="round" strokeLinejoin="round" />;
  });

  const ends = series.map((s, si) => (
    <circle key={'e' + si} cx={x(n - 1)} cy={y(s.vals[n - 1])} r={3.5} fill={groups[s.g]?.color || '#999'} />
  ));

  return (
    <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`}>
      {grid}{paths}{ends}
    </svg>
  );
}

export function GroupBars({ v, groups }) {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 9 }}>
      {Object.keys(v.pourPct || {}).map(g => {
        const G = groups[g] || {}, p = v.pourPct[g];
        return (
          <div key={g} style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <span style={{ width: 28, fontSize: 11.5, fontWeight: 800, color: G.color }}>{G.short}</span>
            <div style={{ flex: 1, height: 16, borderRadius: 5, background: '#EEEDE5', overflow: 'hidden' }}>
              <div style={{ width: p + '%', height: '100%', background: G.color, borderRadius: 5 }} />
            </div>
            <span style={{ width: 32, textAlign: 'right', fontSize: 11, fontWeight: 700, color: C.muted }}>{p}%</span>
          </div>
        );
      })}
    </div>
  );
}
