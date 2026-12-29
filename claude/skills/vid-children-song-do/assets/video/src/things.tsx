// What gets counted, and the places it is counted in. Everything stands (or floats) at (0, 0).
import React from "react";
import { Ball, Cheeks, Cloud, Eye, Garden, Mouth, Sun, line } from "./art";

export const COLORS = ["#ff5d73", "#ff9f1c", "#ffd23f", "#4cc76a", "#2fb5c9", "#5b8df0", "#8a6bff", "#f26dc0", "#ff7b54", "#19b37b"];

export const Num = ({ n, size, x = 0, y = 0, fill = "#fff", edge = "#5a3430", w = 12, font }: { n: number; size: number; x?: number; y?: number; fill?: string; edge?: string; w?: number; font: string }) => (
  <text x={x} y={y + size * 0.35} textAnchor="middle" fontFamily={font} fontWeight={700} fontSize={size} fill={fill} stroke={edge} strokeWidth={w} strokeLinejoin="round" paintOrder="stroke">{n}</text>
);

// swims facing right; the water line is y = 0
export const Duck = ({ n, t, font, happy, blink }: { n: number; t: number; font: string; happy?: boolean; blink: boolean }) => (
  <g>
    <path d="M-92 -52 L-150 -98 Q-140 -30 -96 -8Z" fill="#ffc933" {...line()} />
    <path d="M-112 -48 Q-60 -92 20 -84 Q112 -80 108 -30 Q100 22 0 22 Q-104 22 -112 -48Z" fill="#ffe066" {...line()} />
    <Ball cx={62} cy={-122} rx={66} ry={62} fill="#ffe066" />
    <path d="M44 -180 q-4 -34 22 -34 q-10 16 -2 32" fill="#ffc933" {...line(6)} />
    <path d="M112 -128 Q160 -136 172 -112 Q150 -92 110 -98Z" fill="#ff9f1c" {...line(6)} />
    <Eye x={78} y={-136} r={17} blink={blink} happy={happy} />
    <ellipse cx={58} cy={-100} rx={18} ry={11} fill="#ff7d92" opacity={0.6} />
    <g transform={`rotate(${Math.sin(t * 5 + n) * 4} -30 -30)`}>
      <circle cx={-28} cy={-32} r={47} fill="#fff" {...line(6)} />
      <Num n={n} size={74} x={-28} y={-32} fill={COLORS[n - 1]} edge="#fff" w={0} font={font} />
    </g>
  </g>
);
// the water in front of a swimming duck; it stays put when the duck jumps
export const Ripple = () => (
  <g>
    <path d="M-124 10 q31 -18 62 0 t62 0 t62 0 t62 0 Q90 44 0 44 Q-90 44 -124 10Z" fill="#6fd0f2" />
    <path d="M-124 10 q31 -18 62 0 t62 0 t62 0 t62 0" fill="none" stroke="#fff" strokeWidth={8} strokeLinecap="round" />
  </g>
);

// the middle of the balloon is (0, 0)
export const Balloon = ({ n, t, font }: { n: number; t: number; font: string }) => (
  <g>
    <path d={`M0 112 q${Math.sin(t * 2 + n) * 26} 40 0 100`} fill="none" stroke="#5a3430" strokeWidth={5} strokeLinecap="round" />
    <path d="M-14 116 L0 96 L14 116Z" fill={COLORS[n - 1]} {...line(6)} />
    <Ball cy={0} rx={84} ry={100} fill={COLORS[n - 1]} />
    <ellipse cx={-38} cy={-52} rx={13} ry={24} fill="#fff" opacity={0.75} transform="rotate(28 -38 -52)" />
    <Num n={n} size={n === 10 ? 96 : 112} font={font} />
  </g>
);

// a wooden toy block with a face under its number, standing on (0, 0)
export const Block = ({ n, font, lit = 1, blink, mouth = 0 }: { n: number; font: string; lit?: number; blink: boolean; mouth?: number }) => (
  <g>
    {lit > 1 && <rect x={-86} y={-156} width={172} height={172} rx={40} fill="#fff6a8" opacity={0.95} />}
    <rect x={-68} y={-138} width={136} height={136} rx={24} fill="#e9b877" {...line()} />
    <rect x={-54} y={-124} width={108} height={108} rx={16} fill={COLORS[n - 1]} />
    <rect x={-54} y={-124} width={108} height={108} rx={16} fill="url(#shine)" />
    <Num n={n} size={72} y={-88} w={10} font={font} />
    <g transform="translate(0 -36) scale(0.42)">
      <Eye x={-52} y={-6} r={20} blink={blink} /><Eye x={52} y={-6} r={20} blink={blink} />
      <Mouth x={0} y={6} open={mouth} w={16} />
    </g>
  </g>
);

export const Pond = ({ t }: { t: number }) => (
  <g>
    <Garden t={t} />
    <ellipse cx={960} cy={690} rx={830} ry={265} fill="#7cc75a" />
    <ellipse cx={960} cy={685} rx={800} ry={245} fill="#6fd0f2" stroke="#fff" strokeWidth={10} />
    {[[420, 560], [1500, 600], [330, 760], [1560, 790], [960, 480], [900, 900]].map(([x, y], i) => (
      <path key={i} d={`M${x + Math.sin(t * 1.5 + i) * 18} ${y} q25 -14 50 0 t50 0`} fill="none" stroke="#fff" strokeWidth={7} strokeLinecap="round" opacity={0.7} />
    ))}
    {[[455, 822]].map(([x, y], i) => (
      <g key={i} transform={`translate(${x} ${y + Math.sin(t * 2 + i) * 4})`}>
        <path d="M0 0 L70 -14 A72 26 0 1 1 66 14Z" fill="#4cc76a" stroke="#2f9a4c" strokeWidth={6} />
        {[-50, -25, 0, 25, 50].map((a) => <ellipse key={a} cx={72} cy={-22} rx={11} ry={26} fill="#ff9fc6" stroke="#fff" strokeWidth={3} transform={`rotate(${a} 72 0)`} />)}
      </g>
    ))}
  </g>
);

export const Hill = ({ t }: { t: number }) => (
  <g>
    <rect x={-400} y={-300} width={2720} height={1500} fill="#bfeaff" />
    <Sun t={t} />
    <Cloud x={60 + t * 6} y={170} s={1} /><Cloud x={860 + t * 4} y={90} s={0.6} /><Cloud x={-560 + t * 9} y={420} s={0.8} />
    <path d="M-400 800 Q100 560 640 760 T1600 720 T2320 740 V1200 H-400Z" fill="#c2ee8e" />
    <path d="M-400 960 Q960 690 2320 960 V1200 H-400Z" fill="#94dd68" />
    {Array.from({ length: 16 }, (_, i) => {
      const x = 60 + ((i * 311) % 1820), y = 900 + ((i * 53) % 150);
      return <g key={i} transform={`translate(${x} ${y}) rotate(${Math.sin(t * 3 + i) * 14})`}>
        {[0, 72, 144, 216, 288].map((a) => <circle key={a} cx={Math.cos((a * Math.PI) / 180) * 14} cy={Math.sin((a * Math.PI) / 180) * 14} r={11} fill={["#fff", "#ffc2e0", "#fff099"][i % 3]} />)}
        <circle r={9} fill="#ffb000" /></g>;
    })}
  </g>
);

export const Playroom = ({ t }: { t: number }) => (
  <g>
    <rect x={-400} y={-300} width={2720} height={1500} fill="#ffe3ec" />
    {Array.from({ length: 34 }, (_, i) => <rect key={i} x={-400 + i * 80} y={-300} width={40} height={1080} fill="#ffd3e1" opacity={0.6} />)}
    <rect x={-400} y={770} width={2720} height={430} fill="#e8b27c" />
    <rect x={-400} y={760} width={2720} height={26} fill="#fff" />
    {[840, 910, 990].map((y) => <path key={y} d={`M-400 ${y} H2320`} stroke="#d59a62" strokeWidth={6} />)}
    <ellipse cx={960} cy={960} rx={720} ry={120} fill="#8ed8e6" stroke="#fff" strokeWidth={14} />
    <ellipse cx={960} cy={960} rx={540} ry={84} fill="#ffe08a" />
    <rect x={60} y={372} width={1800} height={34} rx={12} fill="#c98d55" {...line()} />
    {[260, 1660].map((x) => <path key={x} d={`M${x - 14} 406 h28 l-14 56z`} fill="#a9713f" {...line(6)} />)}
    {["#ff5d73", "#ffd23f", "#4cc76a", "#5b8df0", "#8a6bff", "#ff9f1c", "#2fb5c9", "#f26dc0", "#ffd23f", "#4cc76a"].map((c, i) => (
      <path key={i} d={`M${i * 210 - 60} ${40 + Math.sin(t * 2 + i) * 4} h120 l-60 96z`} fill={c} stroke="#fff" strokeWidth={6} />
    ))}
    <path d="M-100 40 H2020" stroke="#5a3430" strokeWidth={6} />
    <g transform="translate(180 800)"><ellipse cy={6} rx={84} ry={16} fill="#7a4a20" opacity={0.25} /><Ball cy={-70} rx={76} ry={76} fill="#ff7b54" /><path d="M-70 -90 Q0 -50 70 -90" fill="none" stroke="#fff" strokeWidth={14} /></g>
    <g transform="translate(1740 820)"><ellipse cy={8} rx={96} ry={18} fill="#7a4a20" opacity={0.25} />
      {[-1, 1].map((s) => <g key={s}><g transform={`rotate(${s * -38} ${s * 66} -96)`}><Ball cx={s * 66} cy={-72} rx={20} ry={38} fill="#d79a62" /></g><Ball cx={s * 42} cy={-14} rx={32} ry={24} fill="#d79a62" /></g>)}<Ball cy={-70} rx={62} ry={68} fill="#d79a62" /><ellipse cy={-62} rx={36} ry={42} fill="#fff0d6" />{[-1, 1].map((s) => <Ball key={s} cx={s * 48} cy={-232} rx={26} ry={26} fill="#d79a62" />)}
      <Ball cy={-180} rx={74} ry={66} fill="#d79a62" /><ellipse cy={-160} rx={32} ry={24} fill="#fff0d6" /><ellipse cy={-170} rx={11} ry={8} fill="#5a3430" />
      <Eye x={-30} y={-192} r={11} blink={(t + 1) % 2.6 < 0.13} /><Eye x={30} y={-192} r={11} blink={(t + 1) % 2.6 < 0.13} /><g transform="translate(0 -96) scale(.5)"><Cheeks x={100} y={-140} /></g>
    </g>
  </g>
);
