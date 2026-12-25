import React from "react";
import { AbsoluteFill, Audio, interpolate, spring, staticFile, useCurrentFrame, Easing } from "remotion";
import { loadFont } from "@remotion/google-fonts/Fredoka";
import song from "./song.json";
import { Animal, Bush, Defs, Garden, Heart, Sparkle, Species, Toddler } from "./art";

const { fontFamily } = loadFont("normal", { weights: ["700"], subsets: ["latin"] });

export const FPS = 30;
const BEAT = 60 / song.bpm, BAR = 4 * BEAT, LINE = 2 * BAR, VERSE = 10 * BAR, INTRO = song.intro_bars * BAR;
export const DURATION = INTRO + song.verses.length * VERSE + song.outro_bars * BAR + 1;
const ANIMALS = song.verses.map((v) => v.art as Species);
const lineData = song.lines as unknown as Record<string, { words: [string, number][]; syllables: [string, string, string, number, number][] }>;

// every line's words and syllable times, from the same song.json the voice was made from
const VERSES = song.verses.map((v, k) => {
  const start = INTRO + k * VERSE;
  const lines = v.lines.map((name, i) => {
    const { words, syllables } = lineData[name];
    let at = start + i * LINE, n = 0;
    return words.map(([word, count]) => ({ word, syl: syllables.slice(n, (n += count)).map((s) => { const x = { start: at, len: s[4] * BEAT }; at += x.len; return x; }) }));
  });
  return { animal: v.art as Species, start, lines, syllables: lines.flat().flatMap((w) => w.syl) };
});
const END = INTRO + song.verses.length * VERSE;
const PASTEL = ["#ff6b9a", "#ff9f1c", "#8a6bff", "#19b37b"];

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ease = (t: number, a: number, b: number, from: number, to: number) =>
  interpolate(t, [a, b], [from, to], { ...clamp, easing: Easing.inOut(Easing.quad) });
const pop = (t: number, at: number, damping = 9) => spring({ frame: Math.round((t - at) * FPS), fps: FPS, config: { damping } });
const blink = (t: number, o: number) => (t + o) % 2.6 < 0.13;

// hop on the beat with squash on landing and stretch in the air
const Bouncy = ({ t, h, phase = 0, children }: { t: number; h: number; phase?: number; children: React.ReactNode }) => {
  const up = Math.abs(Math.sin((t / BEAT + phase) * Math.PI));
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

const Scene = ({ t, v }: { t: number; v: (typeof VERSES)[number] }) => {
  const a = v.animal, u = t - v.start;
  const line = Math.min(4, Math.floor(u / LINE));
  const syl = v.syllables.find((x) => t >= x.start && t < x.start + x.len);
  const m = syl ? Math.sin(Math.PI * Math.min(1, (t - syl.start) / Math.min(syl.len, 0.55))) : 0;
  const sway = Math.sin((t / BEAT) * Math.PI);
  const kid = (girl: boolean, props: Partial<React.ComponentProps<typeof Toddler>> = {}) => (
    <Bouncy t={t} h={34} phase={girl ? 0 : 0.5}>
      <Toddler girl={girl} mouth={m} blink={blink(t, girl ? 0 : 1.4)} tilt={sway * (girl ? 8 : -8)} armL={14 + sway * 16} armR={14 - sway * 16} {...props} />
    </Bouncy>
  );
  const pet = (props: Partial<React.ComponentProps<typeof Animal>> = {}, h = 40) => (
    <Bouncy t={t} h={h}>
      <Animal kind={a} mouth={0} blink={blink(t, 0.7)} tail={sway * 22} tilt={sway * 10} {...props} />
    </Bouncy>
  );

  if (line === 0) {                       // kids skip in, the animal pops up from behind the bush
    const x = ease(u, -0.2, 2 * BEAT, -240, 440);
    const up = pop(t, v.start + 2 * BEAT);
    const walking = u < 2 * BEAT;
    const step = walking ? Math.sin(u * 14) * 24 : 0;
    return (
      <Cam x={ease(u, 2 * BEAT, LINE, 960, 1070)} y={ease(u, 2 * BEAT, LINE, 540, 590)} s={ease(u, 2 * BEAT, LINE, 1, 1.16)}>
        <Garden t={t} />
        <At x={1430} y={940 - up * 150} s={0.82}>{pet({ happy: up > 0.5 && u < 5 * BEAT }, 0)}</At>
        <Bush x={1430} y={1000} s={1.25} />
        <At x={x - 100} y={985} s={0.9}>{kid(true, { step, ...(walking ? {} : { armR: ease(u, 2 * BEAT, 3 * BEAT, 14, 85) }) })}</At>
        <At x={x + 270} y={1000} s={0.9}>{kid(false, { step: -step })}</At>
        {u > 2 * BEAT && [[1210, 480], [1660, 440], [1450, 300]].map(([sx, sy], i) => <Sparkle key={sx} x={sx} y={sy} s={pop(t, v.start + (2 + i * 0.3) * BEAT) * 1.4} />)}
      </Cam>
    );
  }
  if (line === 1) {                       // close-up: one word pops out per sound
    const spots = [[360, 300], [1560, 270], [330, 610], [1600, 590], [620, 150], [1300, 140], [300, 460], [1620, 430]];
    return (
      <g>
        <Cam x={960} y={640} s={ease(u, LINE, 2 * LINE, 1.42, 1.62) + (syl ? 0.035 * m : 0)}>
          <Garden t={t} />
          <At x={960} y={850} s={1.05}>{pet({ mouth: m }, 30)}</At>
        </Cam>
        {v.lines[1].map((w, i) => {
          if (t < w.syl[0].start) return null;
          const [x, y] = spots[i % spots.length], s = pop(t, w.syl[0].start, 8);
          return (
            <g key={i} transform={`translate(${x} ${y}) rotate(${i % 2 ? 11 : -11}) scale(${s})`}>
              <text textAnchor="middle" fontFamily={fontFamily} fontSize={124} fill={PASTEL[i % 4]} stroke="#fff" strokeWidth={20} paintOrder="stroke">{w.word}!</text>
              <Heart x={w.word.length * 36 + 40} y={-70} s={0.8} />
            </g>
          );
        })}
      </g>
    );
  }
  if (line === 2) {                       // hug time: kids lean in with happy eyes
    const lean = ease(u, 2 * LINE, 2 * LINE + 2 * BEAT, 0, 1);
    return (
      <g>
        <Cam x={960} y={640} s={ease(u, 2 * LINE, 3 * LINE, 1.2, 1.34)}>
          <Garden t={t} />
          <At x={960} y={950} s={0.9}>{pet({ happy: true }, 26)}</At>
          <At x={520 + lean * 130} y={975}>{kid(true, { armR: 80 + sway * 14, happy: u > 3 * LINE - 4 * BEAT })}</At>
          <At x={1400 - lean * 130} y={975}>{kid(false, { armL: 80 - sway * 14, happy: u > 3 * LINE - 4 * BEAT })}</At>
        </Cam>
        <Floating t={t} />
      </g>
    );
  }
  const party = line === 4;               // line 3: stroll across the garden; line 4: cheer with the reply
  return (
    <g>
      <Cam x={party ? 960 : ease(u, 3 * LINE, 4 * LINE, 800, 1120)} y={600} s={party ? 1.1 + 0.04 * Math.abs(sway) : 1.04}>
        <Garden t={t} />
        <At x={500} y={965} s={0.9}>{kid(true, party ? { armL: 112 + sway * 24, armR: 112 - sway * 24, happy: true, mouth: 0.6 } : {})}</At>
        <At x={960} y={975} s={0.78}>{pet(party ? { happy: true, mouth: Math.abs(Math.sin(t * 9)) } : {}, party ? 130 : 40)}</At>
        <At x={1420} y={965} s={0.9}>{kid(false, party ? { armL: 112 - sway * 24, armR: 112 + sway * 24, happy: true, mouth: 0.6 } : {})}</At>
      </Cam>
      {party ? Array.from({ length: 80 }, (_, i) => {
        const x = (i * 263) % 1920, y = (((t - v.start - 4 * LINE) * (280 + (i % 5) * 60) + i * 137) % 1180) - 60;
        return i % 4 ? <rect key={i} x={x} y={y} width={20} height={30} rx={8} fill={PASTEL[i % 4]} transform={`rotate(${t * 200 + i * 40} ${x + 10} ${y + 15})`} />
          : <Heart key={i} x={x} y={y} s={0.6} />;
      }) : <Twinkles t={t} />}
    </g>
  );
};

const Lyrics = ({ t, v }: { t: number; v: (typeof VERSES)[number] }) => {
  const i = v.lines.findIndex((l) => t >= l[0].syl[0].start - 0.25 && t < l[0].syl[0].start - 0.25 + LINE);
  if (i < 0) return null;
  const l = v.lines[i];
  return (
    <div style={{ position: "absolute", bottom: 40, width: "100%", textAlign: "center", fontFamily, fontSize: 82 }}>
      <span style={{ background: "rgba(255,255,255,.95)", border: "8px solid #ffb6cf", borderRadius: 70, padding: "8px 44px", display: "inline-block" }}>
        {l.map((w, k) => {
          const now = t >= w.syl[0].start && (k === l.length - 1 || t < l[k + 1].syl[0].start);
          return (
            <span key={k} style={{ display: "inline-block", color: t >= w.syl[0].start ? "#ff5d8f" : "#4a3a55", marginRight: k < l.length - 1 ? 30 : 0, transform: `translateY(${now ? -14 : 0}px) scale(${now ? 1.07 : 1})` }}>{w.word}</span>
          );
        })}
      </span>
    </div>
  );
};

// title at the start, goodbye at the end: everyone together
const Group = ({ t, at, text }: { t: number; at: number; text: string }) => (
  <svg viewBox="0 0 1920 1080">
    <Defs />
    <Garden t={t} />
    {ANIMALS.map((a, i) => (
      <At key={i} x={960 + (i - (ANIMALS.length - 1) / 2) * Math.min(270, 810 / Math.max(1, ANIMALS.length - 1))} y={900 + (i % 2) * 30} s={0.56}>
        <Bouncy t={t} h={46} phase={i * 0.25}><Animal kind={a} mouth={0} blink={blink(t, i)} tail={Math.sin(t * 6 + i) * 20} happy={(t * 0.7 + i) % 3 < 1} /></Bouncy>
      </At>
    ))}
    <At x={250} y={1030} s={0.82}><Bouncy t={t} h={30}><Toddler girl mouth={0} blink={blink(t, 0)} armR={110 + Math.sin(t * 8) * 25} /></Bouncy></At>
    <At x={1670} y={1030} s={0.82}><Bouncy t={t} h={30} phase={0.5}><Toddler mouth={0} blink={blink(t, 1.4)} armL={110 - Math.sin(t * 8) * 25} /></Bouncy></At>
    <g transform={`translate(960 270) scale(${pop(t, at, 8)}) rotate(${Math.sin(t * 2.5) * 2})`}>
      <rect x={-590} y={-150} width={1180} height={280} rx={130} fill="#fff" stroke="#ffb6cf" strokeWidth={20} />
      <text y={42} textAnchor="middle" fontFamily={fontFamily} fontSize={136} fill="#2fa35a">{text}</text>
      <Heart x={-550} y={-130} s={2} />
      <Heart x={550} y={120} s={1.6} fill="#ffb627" />
    </g>
    <Twinkles t={t} />
  </svg>
);

export const Video = () => {
  const t = useCurrentFrame() / FPS;
  const v = [...VERSES].reverse().find((x) => t >= x.start - 0.25);
  return (
    <AbsoluteFill>
      <Audio src={staticFile("song.mp3")} />
      {!v ? <Group t={t} at={0} text={song.title} /> : t >= END ? <Group t={t} at={END} text={song.goodbye} /> : (
        <>
          <svg viewBox="0 0 1920 1080">
            <Defs />
            <Scene t={t} v={v} />
            {/* star-burst flash when a new animal begins */}
            {t - v.start < 0.35 && <rect width={1920} height={1080} fill="#fff" opacity={ease(t - v.start, -0.25, 0.35, 0.8, 0)} />}
          </svg>
          <Lyrics t={t} v={v} />
        </>
      )}
    </AbsoluteFill>
  );
};
