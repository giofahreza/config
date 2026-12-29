// Flat cut-out puppets and scenery, all original SVG. Each puppet stands with its feet at (0, 0).
import React from "react";

const rot = (a: number, x: number, y: number) => `rotate(${a} ${x} ${y})`;
const INK = "#5a3430";
export const line = (w = 7) => ({ stroke: INK, strokeWidth: w, strokeLinejoin: "round" as const, strokeLinecap: "round" as const });
export type Face = { mouth: number; blink: boolean; happy?: boolean };

// soft top light used on every head and body
export const Defs = () => (
  <defs>
    <radialGradient id="shine" cx="0.38" cy="0.3" r="0.75">
      <stop offset="0" stopColor="#fff" stopOpacity="0.45" />
      <stop offset="0.55" stopColor="#fff" stopOpacity="0" />
      <stop offset="1" stopColor="#7a2e1c" stopOpacity="0.14" />
    </radialGradient>
  </defs>
);

export const Ball = ({ cx = 0, cy, rx, ry, fill }: { cx?: number; cy: number; rx: number; ry: number; fill: string }) => (
  <g>
    <ellipse cx={cx} cy={cy} rx={rx} ry={ry} fill={fill} {...line()} />
    <ellipse cx={cx} cy={cy} rx={rx - 4} ry={ry - 4} fill="url(#shine)" />
  </g>
);

export const Heart = ({ x, y, s = 1, fill = "#ff6b9a" }: { x: number; y: number; s?: number; fill?: string }) => (
  <path transform={`translate(${x} ${y}) scale(${s})`} d="M0 18 C-40 -8 -34 -42 -14 -42 C-4 -42 0 -32 0 -28 C0 -32 4 -42 14 -42 C34 -42 40 -8 0 18Z" fill={fill} stroke="#fff" strokeWidth={6} />
);

export const Sparkle = ({ x, y, s = 1 }: { x: number; y: number; s?: number }) => (
  <path transform={`translate(${x} ${y}) scale(${s})`} d="M0 -30 Q5 -5 30 0 Q5 5 0 30 Q-5 5 -30 0 Q-5 -5 0 -30Z" fill="#fff8b0" stroke="#ffc933" strokeWidth={3} />
);

export const Eye = ({ x, y, r, blink, happy }: { x: number; y: number; r: number; blink: boolean; happy?: boolean }) => {
  if (happy) return <path d={`M${x - r} ${y + 6} q${r} ${-r * 1.3} ${2 * r} 0`} fill="none" {...line(10)} />;
  if (blink) return <path d={`M${x - r} ${y} q${r} ${r * 0.8} ${2 * r} 0`} fill="none" {...line(8)} />;
  return (
    <g>
      <ellipse cx={x} cy={y} rx={r} ry={r * 1.18} fill="#2e1c24" />
      <ellipse cx={x} cy={y + r * 0.45} rx={r * 0.72} ry={r * 0.55} fill="#7a4a63" />
      <circle cx={x + r * 0.32} cy={y - r * 0.5} r={r * 0.42} fill="#fff" />
      <circle cx={x - r * 0.38} cy={y + r * 0.42} r={r * 0.2} fill="#fff" />
    </g>
  );
};

export const Cheeks = ({ x, y }: { x: number; y: number }) => (
  <g>
    {[-1, 1].map((s) => (
      <g key={s}>
        <ellipse cx={s * x} cy={y} rx={30} ry={19} fill="#ff7d92" opacity={0.6} />
        {[-10, 4].map((d) => <path key={d} d={`M${s * x + d} ${y + 5} l7 -11`} stroke="#fff" strokeWidth={4} strokeLinecap="round" opacity={0.8} />)}
      </g>
    ))}
  </g>
);

export const Mouth = ({ x, y, open, w = 26 }: { x: number; y: number; open: number; w?: number }) =>
  open < 0.08 ? (
    <path d={`M${x - w} ${y} q${w * 0.5} ${w * 0.7} ${w} 0 q${w * 0.5} ${w * 0.7} ${w} 0`} fill="none" {...line(6)} />
  ) : (
    <g>
      <path d={`M${x - w} ${y} q${w} ${-6} ${2 * w} 0 q${-w * 0.2} ${w * 2 * open + 14} ${-w} ${w * 2 * open + 14} q${-w * 0.8} 0 ${-w} ${-(w * 2 * open + 14)}z`} fill="#9c2f45" {...line(5)} />
      <ellipse cx={x} cy={y + w * 1.5 * open + 7} rx={w * 0.48} ry={w * 0.32 * open + 4} fill="#ff8d9c" />
    </g>
  );

type Kid = Face & { girl?: boolean; armL?: number; armR?: number; step?: number; tilt?: number };

export const Toddler = ({ girl, mouth, blink, happy, armL = 0, armR = 0, step = 0, tilt = 0 }: Kid) => {
  const skin = girl ? "#ffd0ae" : "#e2a477";
  const hair = girl ? "#6b3d32" : "#45302c";
  const top = girl ? "#ff8fb4" : "#ffc43d";
  const bottom = girl ? "#f26d99" : "#5b9df0";
  const Arm = ({ side, a }: { side: 1 | -1; a: number }) => (
    <g transform={rot(-side * a, side * 55, -170)}>
      <path d={`M${side * 55} -170 q${side * 36} 22 ${side * 44} 70`} fill="none" stroke={INK} strokeWidth={44} strokeLinecap="round" />
      <path d={`M${side * 55} -170 q${side * 16} 9 ${side * 24} 27`} fill="none" stroke={INK} strokeWidth={58} strokeLinecap="round" />
      <path d={`M${side * 55} -170 q${side * 36} 22 ${side * 44} 70`} fill="none" stroke={skin} strokeWidth={31} strokeLinecap="round" />
      <path d={`M${side * 55} -170 q${side * 16} 9 ${side * 24} 27`} fill="none" stroke={top} strokeWidth={46} strokeLinecap="round" />
    </g>
  );
  return (
    // girl = Kakak, the older sister; otherwise Adik, her younger brother
    <g transform={`scale(${girl ? 1.08 : 0.82})`}>
      {[-1, 1].map((s) => (
        <g key={s} transform={rot(s * step, s * 30, -85)}>
          <rect x={s * 32 - 20} y={-92} width={40} height={76} rx={20} fill={skin} {...line(6)} />
          <ellipse cx={s * 36} cy={-14} rx={34} ry={19} fill="#ef5b52" {...line(6)} />
        </g>
      ))}
      {armL <= 60 && <Arm side={-1} a={armL} />}
      {armR <= 60 && <Arm side={1} a={armR} />}
      <path d={girl ? "M-62 -172 Q0 -214 62 -172 L78 -72 Q0 -52 -78 -72Z" : "M-62 -172 Q0 -214 62 -172 L68 -84 Q0 -70 -68 -84Z"} fill={top} {...line()} />
      <path d={girl ? "M-70 -105 Q0 -88 70 -105 L94 -58 Q0 -34 -94 -58Z" : "M-72 -104 H72 L68 -52 H12 L0 -74 L-12 -52 H-68Z"} fill={bottom} {...line()} />
      <Heart x={0} y={-128} s={0.55} fill={girl ? "#ffd23f" : "#ff6b9a"} />
      <g transform={rot(tilt, 0, -185)}>
        {girl && [-1, 1].map((s) => <Ball key={s} cx={s * 148} cy={-435} rx={62} ry={62} fill={hair} />)}
        {[-1, 1].map((s) => <Ball key={s} cx={s * 160} cy={-305} rx={30} ry={30} fill={skin} />)}
        <Ball cy={-325} rx={168} ry={150} fill={skin} />
        <path d={girl ? "M-169 -325 C-190 -535 190 -535 169 -325 C140 -405 60 -390 30 -440 C-10 -385 -120 -395 -169 -325Z"
                      : "M-167 -345 C-182 -530 182 -530 167 -345 C145 -415 100 -420 70 -400 C45 -440 0 -435 -22 -405 C-65 -445 -145 -420 -167 -345Z"} fill={hair} {...line()} />
        {girl && [-1, 1].map((s) => (
          <g key={s} transform={`translate(${s * 122} -438)`}>
            <path d="M0 0 L-36 -22 L-36 22Z M0 0 L36 -22 L36 22Z" fill="#ff5d8f" {...line(5)} />
            <circle r={13} fill="#ffd23f" {...line(4)} />
          </g>
        ))}
        {!girl && <path d="M-8 -466 q6 -68 62 -52 q-38 10 -28 52" fill={hair} {...line(6)} />}
        <Eye x={-66} y={-300} r={33} blink={blink} happy={happy} />
        <Eye x={66} y={-300} r={33} blink={blink} happy={happy} />
        <Cheeks x={112} y={-248} />
        <Mouth x={0} y={-250} open={mouth} w={22} />
      </g>
      {armL > 60 && <Arm side={-1} a={armL} />}
      {armR > 60 && <Arm side={1} a={armR} />}
    </g>
  );
};

export type Species = "kucing" | "anjing" | "sapi" | "kambing";
const COAT: Record<Species, { fur: string; light: string; dark: string }> = {
  kucing: { fur: "#ffb057", light: "#fff0d6", dark: "#f08a2c" },
  anjing: { fur: "#f2c27e", light: "#fff3dd", dark: "#b9773f" },
  sapi: { fur: "#ffffff", light: "#ffc4cc", dark: "#5b4650" },
  kambing: { fur: "#f4ecdf", light: "#fffaf0", dark: "#c8a888" },
};

export const Animal = ({ kind, mouth, blink, happy, tail = 0, tilt = 0 }: Face & { kind: Species; tail?: number; tilt?: number }) => {
  const { fur, light, dark } = COAT[kind];
  return (
    <g>
      <g transform={rot(tail, 80, -60)}>
        {kind === "kucing" && <><path d="M76 -46 C190 -38 205 -145 155 -190" fill="none" stroke={INK} strokeWidth={56} strokeLinecap="round" /><path d="M76 -46 C190 -38 205 -145 155 -190" fill="none" stroke={fur} strokeWidth={43} strokeLinecap="round" /></>}
        {kind === "anjing" && <path d="M75 -70 Q180 -80 170 -175 Q130 -150 70 -120Z" fill={dark} {...line()} />}
        {kind === "sapi" && <><path d="M85 -80 Q180 -90 175 -10" fill="none" {...line(12)} /><ellipse cx={176} cy={-6} rx={22} ry={28} fill={dark} {...line(6)} /></>}
        {kind === "kambing" && <path d="M80 -90 Q150 -110 140 -160 Q95 -150 70 -130Z" fill={fur} {...line()} />}
      </g>
      <Ball cy={-92} rx={105} ry={96} fill={fur} />
      {kind === "sapi" && <path d="M55 -160 Q105 -130 98 -75 Q55 -80 45 -115Z" fill={dark} />}
      <ellipse cx={0} cy={-68} rx={60} ry={60} fill={kind === "sapi" ? "#ffe3e6" : light} />
      {[-1, 1].map((s) => <Ball key={s} cx={s * 52} cy={-16} rx={40} ry={25} fill={kind === "sapi" ? dark : light} />)}
      <g transform={rot(tilt, 0, -170)}>
        {[-1, 1].map((s) => (
          <g key={s}>
            {kind === "kucing" && <><path d={`M${s * 148} -285 L${s * 140} -440 L${s * 40} -385Z`} fill={fur} {...line(8)} /><path d={`M${s * 126} -335 L${s * 124} -404 L${s * 74} -376Z`} fill="#ff9fb4" /></>}
            {kind === "sapi" && <><path d={`M${s * 60} -395 Q${s * 75} -460 ${s * 115} -450 Q${s * 100} -420 ${s * 108} -380Z`} fill="#ffe09a" {...line()} />
              <ellipse cx={s * 190} cy={-330} rx={62} ry={34} transform={rot(s * 18, s * 190, -330)} fill={s > 0 ? dark : fur} {...line()} />
              <ellipse cx={s * 192} cy={-330} rx={36} ry={17} transform={rot(s * 18, s * 192, -330)} fill={light} /></>}
            {kind === "kambing" && <><path d={`M${s * 45} -400 Q${s * 60} -475 ${s * 130} -465 Q${s * 100} -435 ${s * 98} -385Z`} fill={dark} {...line()} />
              <path d={`M${s * 135} -330 Q${s * 250} -340 ${s * 235} -270 Q${s * 180} -260 ${s * 130} -285Z`} fill={fur} {...line()} />
              <path d={`M${s * 160} -312 Q${s * 215} -315 ${s * 210} -285 Q${s * 180} -278 ${s * 155} -295Z`} fill="#ffb3bd" /></>}
          </g>
        ))}
        <Ball cy={-272} rx={160} ry={138} fill={fur} />
        {kind === "kucing" && [-34, 0, 34].map((x) => <rect key={x} x={x - 9} y={-405} width={18} height={x ? 40 : 56} rx={9} fill={dark} />)}
        {kind === "sapi" && <path d="M-135 -345 Q-90 -415 -30 -405 Q-20 -330 -70 -300 Q-130 -290 -135 -345Z" fill={dark} />}
        {kind === "anjing" && <><ellipse cx={74} cy={-292} rx={58} ry={66} fill={dark} opacity={0.55} />
          {[-1, 1].map((s) => <path key={s} d={`M${s * 108} -382 Q${s * 232} -370 ${s * 190} -215 Q${s * 132} -196 ${s * 130} -300Z`} fill={dark} {...line(8)} />)}</>}
        {kind === "kambing" && <path d="M-34 -408 Q-14 -450 0 -412 Q16 -455 36 -406 Q10 -385 -34 -408Z" fill={light} {...line(6)} />}
        <ellipse cx={0} cy={kind === "sapi" ? -205 : -222} rx={kind === "sapi" ? 112 : 84} ry={kind === "sapi" ? 66 : 58} fill={light} {...(kind === "sapi" ? line() : {})} />
        <Eye x={-70} y={-292} r={34} blink={blink} happy={happy} />
        <Eye x={70} y={-292} r={34} blink={blink} happy={happy} />
        <Cheeks x={122} y={-236} />
        {kind === "sapi" ? [-1, 1].map((s) => <ellipse key={s} cx={s * 42} cy={-228} rx={13} ry={17} fill="#c8647a" />)
          : <path d={kind === "anjing" ? "M-22 -255 q22 -16 44 0 q-6 26 -22 26 q-16 0 -22 -26z" : "M-15 -250 h30 l-15 17z"} fill={kind === "anjing" ? "#4a2c30" : "#f2708c"} {...line(5)} />}
        {kind === "kucing" && [-1, 1].map((s) => [-14, 12].map((d) => <path key={`${s}${d}`} d={`M${s * 138} ${-232 + d / 2} L${s * 205} ${-240 + d * 1.6}`} {...line(5)} />))}
        <Mouth x={0} y={kind === "sapi" ? -188 : -214} open={mouth} />
        {kind === "anjing" && mouth < 0.08 && <path d="M2 -200 q4 34 22 28 q14 -8 4 -30z" fill="#ff8d9c" {...line(5)} />}
        {kind === "kambing" && <path d="M-22 -162 Q0 -100 22 -162Z" fill={dark} {...line(6)} />}
      </g>
    </g>
  );
};

export const Cloud = ({ x, y, s }: { x: number; y: number; s: number }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <path d="M0 55 C-70 55 -70 -45 5 -45 C10 -120 130 -125 145 -50 C225 -60 230 55 150 55Z" fill="#fff" />
    <circle cx={42} cy={2} r={8} fill={INK} /><circle cx={108} cy={2} r={8} fill={INK} />
    <path d="M58 18 q17 18 34 0" fill="none" {...line(6)} />
    {[20, 130].map((c) => <ellipse key={c} cx={c} cy={20} rx={16} ry={10} fill="#ff9fb4" opacity={0.6} />)}
  </g>
);

export const Sun = ({ t }: { t: number }) => (
  <g transform="translate(1650 180)">
    <g transform={`rotate(${t * 14})`}>
      {Array.from({ length: 10 }, (_, i) => <rect key={i} x={-13} y={-165} width={26} height={52} rx={13} fill="#ffcf3f" transform={`rotate(${i * 36})`} />)}
    </g>
    <circle r={98} fill="#ffe066" stroke="#ffc933" strokeWidth={10} />
    {[-34, 34].map((x) => <path key={x} d={`M${x - 16} -8 q16 -22 32 0`} fill="none" {...line(9)} />)}
    <path d="M-30 22 q30 38 60 0z" fill="#9c2f45" {...line(5)} />
    {[-60, 60].map((x) => <ellipse key={x} cx={x} cy={22} rx={18} ry={12} fill="#ff8d9c" opacity={0.7} />)}
  </g>
);

export const Bush = ({ x, y, s = 1, color = "#4cc76a" }: { x: number; y: number; s?: number; color?: string }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <path d="M-190 0 C-230 -90 -150 -160 -100 -135 C-90 -250 90 -260 105 -135 C190 -170 240 -60 195 0Z" fill={color} stroke="#2f9a4c" strokeWidth={8} />
    {[[-110, -70], [20, -160], [110, -80], [-20, -60]].map(([a, b]) => <Heart key={a} x={a} y={b} s={0.55} fill="#ff8fb4" />)}
  </g>
);

export const Garden = ({ t }: { t: number }) => (
  <g>
    <rect x={-400} y={-300} width={2720} height={1500} fill="#aee6ff" />
    {["#ff9db5", "#ffd27a", "#fff2a0", "#b9efb0", "#bcd9ff"].map((c, i) => <circle key={c} cx={960} cy={900} r={760 - i * 34} fill="none" stroke={c} strokeWidth={34} opacity={0.55} />)}
    <Sun t={t} />
    <Cloud x={120 + t * 7} y={190} s={1.05} />
    <Cloud x={430 + t * 5} y={120} s={0.75} />
    <path d="M-400 720 Q200 470 800 690 T2320 640 V1200 H-400Z" fill="#c2ee8e" />
    {[140, 520, 1500, 1820].map((x, i) => (
      <g key={x} transform={`translate(${x} ${700 + (i % 2) * 20})`}>
        <rect x={-24} y={-170} width={48} height={180} rx={20} fill="#c08a5e" />
        <g transform={rot(Math.sin(t * 2.2 + i) * 2.5, 0, -150)}>
          <circle cy={-260} r={132} fill={i % 2 ? "#74d67f" : "#62cc78"} />
          {[[-52, -288], [46, -238], [12, -325]].map(([a, b]) => <Heart key={a} x={a} y={b} s={0.6} fill="#ff7670" />)}
        </g>
      </g>
    ))}
    {Array.from({ length: 17 }, (_, i) => <rect key={i} x={i * 120 - 50} y={640} width={50} height={150} rx={25} fill="#fff8e8" />)}
    <rect x={-400} y={690} width={2720} height={28} rx={14} fill="#fff8e8" />
    <path d="M-400 790 Q600 735 1200 790 T2320 780 V1200 H-400Z" fill="#94dd68" />
    {Array.from({ length: 24 }, (_, i) => {
      const x = ((i * 227) % 1960) - 20, y = 830 + ((i * 89) % 220);
      return (
        <g key={i} transform={`translate(${x} ${y}) rotate(${Math.sin(t * 3 + i) * 14})`}>
          {[0, 72, 144, 216, 288].map((a) => <circle key={a} cx={Math.cos((a * Math.PI) / 180) * 15} cy={Math.sin((a * Math.PI) / 180) * 15} r={12} fill={["#fff", "#ffc2e0", "#fff099"][i % 3]} />)}
          <circle r={10} fill="#ffb000" />
        </g>
      );
    })}
    {[0, 1, 2].map((i) => {
      const x = ((t * (60 + i * 25) + i * 700) % 2200) - 140, y = 420 + i * 70 + Math.sin(t * 3 + i) * 50;
      const flap = 0.45 + Math.abs(Math.sin(t * 11 + i)) * 0.55;
      return (
        <g key={i} transform={`translate(${x} ${y})`}>
          {[-1, 1].map((s) => <ellipse key={s} cx={s * 18 * flap} rx={20 * flap} ry={26} fill={["#ff8fb4", "#9d8bff", "#ffb627"][i]} stroke="#fff" strokeWidth={4} />)}
          <rect x={-4} y={-22} width={8} height={44} rx={4} fill={INK} />
        </g>
      );
    })}
  </g>
);
