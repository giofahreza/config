// Parts to build landscapes and rooms from. Page 1920 x 1080. All of them move by `t` (seconds) and repeat exactly for the same t.
import React, { useId } from "react";
import { interpolateColors, random } from "remotion";
import { clamp, rnd } from "./music";

const useKey = () => useId().replace(/[^a-zA-Z0-9]/g, "") + "Z";
export type C2 = readonly [string, string, string]; // top, middle, bottom
/** Between two skies (or any two colour lists): p 0..1 */
export const between = <T extends readonly string[]>(a: T, b: T, p: number) => a.map((c, i) => interpolateColors(p, [0, 1], [c, b[i]])) as unknown as T;

export const Sky = ({ c }: { c: C2 }) => {
  const id = useKey();
  return <g><linearGradient id={id} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={c[0]} /><stop offset="0.55" stopColor={c[1]} /><stop offset="1" stopColor={c[2]} /></linearGradient><rect x={-400} y={-300} width={2720} height={1680} fill={`url(#${id})`} /></g>;
};
/** Soft round light. Put it behind a lamp, window, moon or sun. */
export const Glow = ({ x, y, r, c, o = 1 }: { x: number; y: number; r: number; c: string; o?: number }) => {
  const id = useKey();
  return <g opacity={o}><radialGradient id={id}><stop offset="0" stopColor={c} stopOpacity={0.85} /><stop offset="0.35" stopColor={c} stopOpacity={0.32} /><stop offset="1" stopColor={c} stopOpacity={0} /></radialGradient><circle cx={x} cy={y} r={r} fill={`url(#${id})`} /></g>;
};
export const Disc = ({ x, y, r, c, glow = 4 }: { x: number; y: number; r: number; c: string; glow?: number }) => <g><Glow x={x} y={y} r={r * glow} c={c} /><circle cx={x} cy={y} r={r} fill={c} /></g>;
export const Stars = ({ t, n = 120, o = 1, bottom = 560 }: { t: number; n?: number; o?: number; bottom?: number }) => (
  <g opacity={o}>{Array.from({ length: n }, (_, i) => <circle key={i} cx={rnd(i) * 1920} cy={rnd(i, 1) ** 1.3 * bottom} r={0.9 + rnd(i, 2) * 1.9} fill="#fff" opacity={0.45 + 0.4 * Math.sin(t * (0.5 + rnd(i, 3) * 1.4) + i)} />)}</g>
);
/** One cloud is a flat-bottomed heap of circles; they drift and come back on the other side. More than 4 in one call overlap; use a second call with another y, s and seed. */
export const Clouds = ({ t, y = 200, n = 5, c = "#fff", o = 0.5, speed = 8, s = 1, seed = 0 }: { t: number; y?: number; n?: number; c?: string; o?: number; speed?: number; s?: number; seed?: number }) => {
  const id = useKey();
  return (
    <g opacity={o} fill={c}>
      {Array.from({ length: n }, (_, i) => {
        const k = i + seed * 50, w = (220 + rnd(k) * 220) * s, span = 1920 + 1000, x = ((((i + rnd(k, 1) * 0.6) / n) * span + t * speed * (0.8 + rnd(k, 2) * 0.4)) % span) - 500, yy = y + (rnd(k, 3) - 0.5) * 170;
        return <g key={i} transform={`translate(${x} ${yy})`}><clipPath id={`${id}${i}`}><rect x={-w} y={-w} width={w * 2.4} height={w} /></clipPath><g clipPath={`url(#${id}${i})`}>{Array.from({ length: 7 }, (_, j) => <circle key={j} cx={(j / 6 - 0.5) * w * 1.3} cy={-w * 0.03} r={w * (0.1 + 0.17 * Math.sin(((j + 0.6) / 7.2) * Math.PI) * (0.75 + rnd(k, j + 5) * 0.5))} />)}</g></g>;
      })}
    </g>
  );
};
/** The height of the ground line of <Hills>, to stand things on it. */
export const hillY = (x: number, y: number, h: number, seed: number) => y - h * (0.5 + 0.28 * Math.sin(x / 310 + seed * 2.1) + 0.16 * Math.sin(x / 137 + seed * 5.3) + 0.06 * Math.sin(x / 53 + seed * 9.7));
export const Hills = ({ y, h, c, seed, to }: { y: number; h: number; c: string; seed: number; to?: string }) => {
  const id = useKey(), p = Array.from({ length: 141 }, (_, i) => { const x = -400 + i * 20; return `${x} ${hillY(x, y, h, seed).toFixed(1)}`; });
  return <g><linearGradient id={id} x1="0" y1={y - h} x2="0" y2={y + 260} gradientUnits="userSpaceOnUse"><stop offset="0" stopColor={c} /><stop offset="1" stopColor={to ?? c} /></linearGradient><path d={`M-400 1400 L${p.join(" L")} L2400 1400Z`} fill={`url(#${id})`} /></g>;
};
/** Leafy tree, foot at x, y. `lean` in degrees: give it wind, e.g. sway(t, 8) * 1.5 */
export const Tree = ({ x, y, s = 1, c, dark, trunk, lean = 0, seed = 1 }: { x: number; y: number; s?: number; c: string; dark: string; trunk: string; lean?: number; seed?: number }) => (
  <g transform={`translate(${x} ${y}) scale(${s}) rotate(${lean * 0.4})`}>
    <path d="M-13 8 Q-7 -80 -10 -150 L10 -150 Q8 -80 15 8Z M-4 -110 Q-30 -140 -48 -170 L-40 -174 Q-20 -148 4 -128Z" fill={trunk} />
    <g transform={`rotate(${lean} 0 -150)`}>
      {[dark, c].map((col, k) => <g key={k} fill={col}>{Array.from({ length: 11 }, (_, i) => { const a = i * 2.4, r = i ? 34 + rnd(i, seed) * 44 : 0; return <circle key={i} cx={Math.cos(a) * r * 1.15 - k * 9} cy={-205 + Math.sin(a) * r * 0.85 - k * 13} r={(46 + rnd(i, seed + 3) * 20) * (k ? 0.82 : 1)} />; })}</g>)}
    </g>
  </g>
);
export const Pine = ({ x, y, s = 1, c, lean = 0 }: { x: number; y: number; s?: number; c: string; lean?: number }) => (
  <g transform={`translate(${x} ${y}) scale(${s}) rotate(${lean})`} fill={c}><rect x={-6} y={-30} width={12} height={36} />{[0, 1, 2, 3].map((i) => <path key={i} d={`M0 ${-120 - i * 42} L${62 - i * 12} ${-22 - i * 44} Q0 ${-36 - i * 44} ${-62 + i * 12} ${-22 - i * 44}Z`} />)}</g>
);
/** Small house, middle of its floor at x, y. `lit` 0..1 is the light in the windows. */
export const House = ({ x, y, s = 1, wall, roof, lit = 1, light = "#ffd27a" }: { x: number; y: number; s?: number; wall: string; roof: string; lit?: number; light?: string }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <rect x={-90} y={-100} width={180} height={104} fill={wall} /><path d="M-116 -92 L-70 -168 L70 -168 L116 -92Z" fill={roof} />
    {[-52, 36].map((w) => <g key={w}><Glow x={w + 8} y={-52} r={80} c={light} o={lit * 0.7} /><rect x={w - 12} y={-74} width={40} height={42} fill="#2a2f3f" /><rect x={w - 12} y={-74} width={40} height={42} fill={light} opacity={lit} /><path d={`M${w + 8} -74 V-32 M${w - 12} -53 H${w + 28}`} stroke={wall} strokeWidth={4} /></g>)}
    <rect x={-10} y={-62} width={30} height={66} fill={roof} />
  </g>
);
/** Grass or rice along a ground line, moved by wind. */
export const Grass = ({ t, y, c, n = 150, h = 46, seed = 0, x0 = -60, x1 = 1980 }: { t: number; y: number | ((x: number) => number); c: string; n?: number; h?: number; seed?: number; x0?: number; x1?: number }) => (
  <g stroke={c} strokeWidth={5} strokeLinecap="round" fill="none">{Array.from({ length: n }, (_, i) => { const x = x0 + ((i + rnd(i, seed)) / n) * (x1 - x0), yy = typeof y === "number" ? y : y(x), l = h * (0.6 + rnd(i, seed + 1) * 0.7), w = (Math.sin(t * 1.1 - x / 190) + 0.4 * Math.sin(t * 2.3 + i)) * l * 0.2; return <path key={i} d={`M${x} ${yy + 6} Q${x + w * 0.3} ${yy - l * 0.6} ${x + w + (rnd(i, seed + 2) - 0.5) * 16} ${yy - l}`} />; })}</g>
);
/** Water from y down to y + h, with light lying on it below x = light. */
export const Water = ({ t, y, h, c, shine = "#fff", light = 960, o = 0.5 }: { t: number; y: number; h: number; c: readonly [string, string]; shine?: string; light?: number; o?: number }) => {
  const id = useKey();
  return (
    <g><linearGradient id={id} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={c[0]} /><stop offset="1" stopColor={c[1]} /></linearGradient><rect x={-400} y={y} width={2720} height={h} fill={`url(#${id})`} />
      {Array.from({ length: 60 }, (_, i) => { const p = rnd(i) ** 1.4, near = i % 2, x = near ? light + (rnd(i, 1) - 0.5) * (120 + p * 420) : rnd(i, 1) * 1920, w = (20 + p * 120) * (0.7 + 0.3 * Math.sin(t * 1.3 + i * 2)); return <rect key={i} x={x - w / 2 + Math.sin(t * 0.6 + i) * 12} y={y + 6 + p * (h - 12)} width={w} height={2 + p * 4} rx={3} fill={shine} opacity={o * (near ? 0.8 : 0.25) * (0.55 + 0.45 * Math.sin(t * 1.7 + i * 1.7))} />; })}
    </g>
  );
};
/** Rain falls the same way for the whole video; `amount` 0..1. Two calls with another s make near and far rain. */
export const Rain = ({ t, amount = 1, s = 1, c = "#dbe9ff", o = 0.4 }: { t: number; amount?: number; s?: number; c?: string; o?: number }) => (
  <g stroke={c} strokeWidth={2.2 * s} strokeLinecap="round">{Array.from({ length: 190 }, (_, i) => { const p = (t * (1.1 + rnd(i) * 0.35) * (0.8 + s * 0.3) + rnd(i, 1)) % 1, y = -120 + p * 1320, x = rnd(i, 2) * 2100 - p * 110, l = 46 * s; return <path key={i} d={`M${x} ${y} l${-l * 0.083} ${l}`} opacity={o * clamp(amount * 190 - i)} />; })}</g>
);
export const Snow = ({ t, n = 130, c = "#fff" }: { t: number; n?: number; c?: string }) => <g fill={c}>{Array.from({ length: n }, (_, i) => { const p = (t * (0.05 + rnd(i) * 0.05) + rnd(i, 1)) % 1; return <circle key={i} cx={rnd(i, 2) * 1960 + Math.sin(t * 0.7 + i) * 34} cy={-20 + p * 1120} r={2 + rnd(i, 3) * 5} opacity={0.75} />; })}</g>;
/** Leaves, petals: fall and turn slowly. */
export const Falling = ({ t, n = 22, c }: { t: number; n?: number; c: readonly string[] }) => <g>{Array.from({ length: n }, (_, i) => { const p = (t * (0.045 + rnd(i) * 0.04) + rnd(i, 1)) % 1; return <path key={i} d="M0 -11 Q11 0 0 13 Q-11 0 0 -11Z" fill={c[i % c.length]} transform={`translate(${rnd(i, 2) * 2100 - p * 260 + Math.sin(t + i * 2) * 46} ${-30 + p * 1150}) rotate(${Math.sin(t * 1.2 + i) * 80 + i * 40}) scale(${0.8 + rnd(i, 3) * 0.9} ${0.4 + 0.6 * Math.abs(Math.sin(t * 1.4 + i))})`} />; })}</g>;
export const Fireflies = ({ t, n = 26, y0 = 560, y1 = 960, c = "#ffe98a", o = 1 }: { t: number; n?: number; y0?: number; y1?: number; c?: string; o?: number }) => <g opacity={o}>{Array.from({ length: n }, (_, i) => { const x = rnd(i) * 1920 + Math.sin(t * 0.3 + i * 3) * 70, y = y0 + rnd(i, 1) * (y1 - y0) + Math.sin(t * 0.47 + i * 5) * 36, l = clamp(0.5 + 0.8 * Math.sin(t * (0.7 + rnd(i, 2) * 0.8) + i * 4)); return <g key={i} opacity={l}><circle cx={x} cy={y} r={15} fill={c} opacity={0.22} /><circle cx={x} cy={y} r={3.6} fill={c} /></g>; })}</g>;
export const Mist = ({ t, y, h = 150, c = "#fff", o = 0.3 }: { t: number; y: number; h?: number; c?: string; o?: number }) => {
  const id = useKey();
  return <g opacity={o}><radialGradient id={id}><stop offset="0" stopColor={c} /><stop offset="1" stopColor={c} stopOpacity={0} /></radialGradient>{[0, 1, 2, 3, 4].map((i) => <ellipse key={i} cx={((i * 640 + t * (9 + i * 2)) % 3200) - 640} cy={y + Math.sin(i * 2) * h * 0.2} rx={620} ry={h} fill={`url(#${id})`} />)}</g>;
};
/** Fine moving grain and darker corners, over everything. In daylight dark 0.1, else white clouds turn grey. */
export const Film = ({ frame, o = 0.07, dark = 0.36 }: { frame: number; o?: number; dark?: number }) => {
  const id = useKey();
  return <g><radialGradient id={id} cx="0.5" cy="0.5" r="0.75"><stop offset="0.6" stopColor="#000" stopOpacity={0} /><stop offset="1" stopColor="#000" stopOpacity={dark} /></radialGradient><rect width={1920} height={1080} fill={`url(#${id})`} /><g opacity={o}>{Array.from({ length: 160 }, (_, i) => <circle key={i} cx={random(`x${i}${frame >> 1}`) * 1920} cy={random(`y${i}${frame >> 1}`) * 1080} r={1.3} fill="#fff" />)}</g></g>;
};
