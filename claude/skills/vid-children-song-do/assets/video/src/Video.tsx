import React from "react";
import { AbsoluteFill, Audio, interpolate, spring, staticFile, useCurrentFrame, Easing } from "remotion";
import { loadFont } from "@remotion/google-fonts/Fredoka";
import song from "./song.json";
import mouths from "./mouth.json";
import { Animal, Defs, Garden, Heart, Sparkle, Species, Toddler } from "./art";
import { Balloon, Hill } from "./things";

const { fontFamily } = loadFont("normal", { weights: ["700"], subsets: ["latin"] });

export const FPS = 30;
const BEAT = song.beat;
export const DURATION = song.duration;
// when each word is really sung, measured on the voice in the recording
const LINES = song.lines as unknown as [string, number][][];
const at = (line: number, word: number) => LINES[line][word][1];
const PASTEL = ["#ff6b9a", "#ff9f1c", "#8a6bff", "#19b37b"];

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ease = (t: number, a: number, b: number, from: number, to: number) =>
  interpolate(t, [a, b], [from, to], { ...clamp, easing: Easing.inOut(Easing.quad) });
const pop = (t: number, at: number, damping = 9) => spring({ frame: Math.round((t - at) * FPS), fps: FPS, config: { damping } });
const blink = (t: number, o: number) => (t + o) % 2.6 < 0.13;

// hop on the beat with squash on landing and stretch in the air
const Bouncy = ({ t, h, phase = 0, children }: { t: number; h: number; phase?: number; children: React.ReactNode }) => {
  const up = Math.abs(Math.sin(((t - song.beat0) / BEAT + phase) * Math.PI));
  const sy = 0.94 + up * 0.1;
  return <g transform={`translate(0 ${-up * h}) scale(${2 - sy} ${sy})`}>{children}</g>;
};
const At = ({ x, y, s = 1, children }: { x: number; y: number; s?: number; children: React.ReactNode }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <ellipse cx={0} cy={0} rx={140} ry={26} fill="#2f7a3c" opacity={0.2} />
    {children}
  </g>
);
// camera: zoom s around the point (x, y)
const Cam = ({ x, y, s, children }: { x: number; y: number; s: number; children: React.ReactNode }) => (
  <g transform={`translate(960 540) scale(${s}) translate(${-x} ${-y})`}>{children}</g>
);

const Floating = ({ t, n = 9 }: { t: number; n?: number }) => (
  <g>
    {Array.from({ length: n }, (_, i) => {
      const p = (t * 0.28 + i / n) % 1;
      const x = 120 + ((i * 431) % 1700) + Math.sin(t * 3 + i) * 30, y = 900 - p * 800;
      return <g key={i} opacity={Math.min(1, (1 - p) * 3, p * 5)}><Heart x={x} y={y} s={0.7 + (i % 3) * 0.25} fill={PASTEL[i % 4]} /></g>;
    })}
  </g>
);
const Twinkles = ({ t }: { t: number }) => (
  <g>{[[220, 420], [1700, 500], [520, 150], [1330, 130], [1800, 840], [110, 800]].map(([x, y], i) => <Sparkle key={x} x={x} y={y} s={0.4 + Math.abs(Math.sin(t * 4 + i)) * 0.9} />)}</g>
);


const sway = (t: number) => Math.sin(((t - song.beat0) / BEAT) * Math.PI);
type KidProps = Partial<React.ComponentProps<typeof Toddler>>;
const Kid = ({ t, girl = false, h = 34, ...props }: { t: number; h?: number } & KidProps) => {
  const w = sway(t), m = mouths[Math.min(mouths.length - 1, Math.round(t * FPS))];
  return (
    <Bouncy t={t} h={h} phase={girl ? 0 : 0.5}>
      <Toddler girl={girl} mouth={m} blink={blink(t, girl ? 0 : 1.4)} tilt={w * (girl ? 7 : -7)} armL={14 + w * 14} armR={14 - w * 14} {...props} />
    </Bouncy>
  );
};
const Pet = ({ t, kind, h = 40, happy }: { t: number; kind: Species; h?: number; happy?: boolean }) => (
  <Bouncy t={t} h={h} phase={kind.length * 0.25}><Animal kind={kind} mouth={0} blink={blink(t, kind.length)} tail={sway(t) * 20} tilt={sway(t) * 8} happy={happy} /></Bouncy>
);
const cheer = (t: number): KidProps => ({ armL: 98 + sway(t) * 20, armR: 98 - sway(t) * 20, happy: true });
const Confetti = ({ t, from }: { t: number; from: number }) => (
  <g>
    {Array.from({ length: 80 }, (_, i) => {
      const x = (i * 263) % 1920, y = (t - from) * (280 + (i % 5) * 60) - ((i * 137) % 1180) - 40;
      const yy = y < -40 ? y : ((y + 40) % 1220) - 40;
      return i % 4 ? <rect key={i} x={x} y={yy} width={20} height={30} rx={8} fill={PASTEL[i % 4]} transform={`rotate(${t * 200 + i * 40} ${x + 10} ${yy + 15})`} /> : <Heart key={i} x={x} y={yy} s={0.6} />;
    })}
  </g>
);

// Something that arrives on a sung word: 0 before it, about 1 when the word is heard, and it stays.
const arrive = (t: number, when: number) => ease(t, when - 0.25, when + 0.3, 0, 1);

// STARTER ONLY, replace it: one balloon rises per sung line. Real scenes act out what the words say.
const Sing = ({ t }: { t: number }) => (
  <Cam x={960} y={540} s={1.02}>
    <Hill t={t} />
    {LINES.slice(0, 10).map((l, i) => t > l[0][1] - 0.25 && (
      <g key={i} transform={`translate(${(i < 5 ? 465 : 575) + (i % 5) * 220} ${(i < 5 ? 190 : 465) + (1 - arrive(t, l[0][1])) * 520}) scale(0.94)`}><Balloon n={i + 1} t={t} font={fontFamily} /></g>
    ))}
    <At x={810} y={895} s={0.46}><Pet t={t} kind="kucing" /></At>
    <At x={1110} y={895} s={0.46}><Pet t={t} kind="anjing" /></At>
    <At x={262} y={1000} s={0.84}><Kid t={t} girl armR={86 + sway(t) * 12} /></At>
    <At x={1695} y={1000} s={0.84}><Kid t={t} {...cheer(t)} /></At>
    <Twinkles t={t} />
  </Cam>
);

// which scene plays from which sung line; each starts just before the first word of that line
const SCENES: { line: number; Draw: React.FC<{ t: number }> }[] = [
  { line: 0, Draw: Sing },
];
const START = SCENES.map((s) => at(s.line, 0) - 0.3);
const BYE = Math.max(LINES[LINES.length - 1].slice(-1)[0][1] + 2, DURATION - 5);

const Lyrics = ({ t }: { t: number }) => {
  const i = LINES.findIndex((l, k) => t >= l[0][1] - 0.3 && t < Math.min((LINES[k + 1]?.[0][1] ?? Infinity) - 0.3, l[l.length - 1][1] + 1.9));
  if (i < 0) return null;
  const l = LINES[i];
  return (
    <div style={{ position: "absolute", bottom: 34, width: "100%", textAlign: "center", fontFamily, fontSize: Math.min(78, 2300 / l.map((w) => w[0]).join(" ").length) }}>
      <span style={{ background: "rgba(255,255,255,.95)", border: "8px solid #ffb6cf", borderRadius: 70, padding: "4px 44px", display: "inline-block" }}>
        {l.map(([word, when], k) => {
          const now = t >= when && (k === l.length - 1 || t < l[k + 1][1]);
          return <span key={k} style={{ display: "inline-block", color: t >= when ? "#ff5d8f" : "#4a3a55", marginRight: k < l.length - 1 ? 30 : 0, transform: `translateY(${now ? -10 : 0}px) scale(${now ? 1.07 : 1})` }}>{word}</span>;
        })}
      </span>
    </div>
  );
};

// title and goodbye: everyone together
const Group = ({ t, from, text, pets }: { t: number; from: number; text: string; pets?: boolean }) => (
  <g>
    <Garden t={t} />
    {pets ? (["kucing", "anjing", "sapi", "kambing"] as Species[]).map((a, i) => <At key={a} x={570 + i * 260} y={900 + (i % 2) * 30} s={0.54}><Pet t={t} kind={a} happy={(t * 0.7 + i) % 3 < 1} /></At>)
      : (["kucing", "anjing"] as Species[]).map((a, i) => <At key={a} x={780 + i * 360} y={930} s={0.62}><Pet t={t} kind={a} /></At>)}
    <At x={230} y={1030} s={0.82}><Kid t={t} girl mouth={0} armR={84 + Math.sin(t * 8) * 14} /></At>
    <At x={1690} y={1030} s={0.82}><Kid t={t} mouth={0} armL={84 - Math.sin(t * 8) * 14} /></At>
    <g transform={`translate(960 270) scale(${pop(t, from, 8)}) rotate(${Math.sin(t * 2.5) * 2})`}>
      <rect x={-590} y={-150} width={1180} height={280} rx={130} fill="#fff" stroke="#ffb6cf" strokeWidth={20} />
      <text y={42} textAnchor="middle" fontFamily={fontFamily} fontSize={Math.min(136, 1750 / text.length)} fill="#2fa35a">{text}</text>
      <Heart x={-550} y={-130} s={2} /><Heart x={550} y={120} s={1.6} fill="#ffb627" />
    </g>
    <Twinkles t={t} />
  </g>
);

export const Video = () => {
  const t = useCurrentFrame() / FPS;
  const n = START.filter((x) => t >= x).length - 1;
  const last = t >= BYE ? BYE : n >= 0 ? START[n] : -9;
  const Draw = SCENES[Math.max(0, n)].Draw;
  return (
    <AbsoluteFill>
      <Audio src={staticFile("song.mp3")} />
      <svg viewBox="0 0 1920 1080">
        <Defs />
        {n < 0 ? <Group t={t} from={0} text={song.title} /> : t >= BYE ? <Group t={t} from={BYE} text={song.goodbye} pets /> : <Draw t={t} />}
        {t - last < 0.35 && <rect width={1920} height={1080} fill="#fff" opacity={ease(t - last, 0, 0.35, 0.8, 0)} />}
        {t > DURATION - 1 && <rect width={1920} height={1080} fill="#fff" opacity={ease(t, DURATION - 1, DURATION - 0.1, 0, 1)} />}
      </svg>
      <Lyrics t={t} />
    </AbsoluteFill>
  );
};
