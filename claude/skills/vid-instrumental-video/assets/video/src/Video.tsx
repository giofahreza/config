import React from "react";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame } from "remotion";
import { loadFont } from "@remotion/google-fonts/Quicksand";
import { FPS, M, clamp, energy, recent, section, smooth, sway } from "./music";
import { Layer, SceneProps, view } from "./camera";
import { C2, Clouds, Disc, Film, Glow, Grass, Hills, House, Sky, Stars, Tree, Water, hillY } from "./nature";

const { fontFamily } = loadFont("normal", { weights: ["500", "600"], subsets: ["latin"] });

// STARTER ONLY, replace it with the scenes of the plan. It shows how layers, light and music go together.
const DUSK: C2 = ["#26345f", "#8a6a94", "#f0a878"];
const Lake = ({ t, p }: SceneProps) => {
  const v = view([930, 560, 1.06], [1000, 530, 1.16], p), lead = Object.keys(M.notes)[0];
  return (
    <g>
      <Layer v={v} depth={0.1}><Sky c={DUSK} /><Stars t={t} o={0.6} /><Disc x={1360} y={300} r={56} c="#ffe9c4" /></Layer>
      <Layer v={v} depth={0.25}><Clouds t={t} y={330} c="#e6a7a0" o={0.55} speed={7} /></Layer>
      <Layer v={v} depth={0.45}><Hills y={660} h={230} c="#6c5f8d" seed={2} to="#8f7598" /></Layer>
      <Layer v={v} depth={0.7}><Hills y={730} h={150} c="#3f4a72" seed={5} /></Layer>
      <Layer v={v}>
        <Water t={t} y={700} h={420} c={["#9a7391", "#28385f"]} shine="#ffe3bd" light={1360} />
        {/* one ripple for every note of the leading instrument */}
        {recent(lead, t, 3).map((n) => <ellipse key={n.i} cx={760 + n.high * 760} cy={820 + (n.i % 5) * 34} rx={18 + n.age * 60} ry={(18 + n.age * 60) * 0.24} fill="none" stroke="#ffe3bd" strokeWidth={4} opacity={(1 - n.age / 3) * 0.75} />)}
        <Hills y={905} h={210} c="#25304d" seed={1.2} />
        <House x={330} y={hillY(330, 905, 210, 1.2) + 14} s={1.05} wall="#5a4a63" roof="#2d2c46" lit={0.55 + 0.45 * energy(t)} />
        <Tree x={620} y={hillY(620, 905, 210, 1.2) + 8} s={1.15} c="#3d5470" dark="#2c3f5b" trunk="#22243a" lean={sway(t, 8) * 1.6} />
      </Layer>
      <Layer v={v} depth={1.5}><Grass t={t} y={1110} c="#141b30" h={150} n={90} /><Glow x={330} y={760} r={420} c="#ffb765" o={0.25} /></Layer>
    </g>
  );
};

/** Which scene plays from which section of the music. Every `at` is a section name in music.json; a section left out stays in the scene before it. */
const SCENES: { at: string; Draw: React.FC<SceneProps> }[] = [{ at: M.sections[0].name, Draw: Lake }];
/** Two scenes overlap this long, ending on the first beat of the new section. */
const FADE = Math.min(2.4, M.beat * 4);

const Title = ({ t }: { t: number }) => {
  const from = 1, to = Math.max(6, Math.min(9, M.sections[0].to)), o = smooth(t, from, from + 1.6) * (1 - smooth(t, to - 1.6, to));
  return o <= 0 ? null : <text x={960} y={250} textAnchor="middle" fontFamily={fontFamily} fontWeight={600} fontSize={Math.min(104, 2300 / M.title.length)} letterSpacing={6} fill="#fff" opacity={o} style={{ textShadow: "0 3px 26px rgba(0,0,0,.55)" }}>{M.title}</text>;
};

export const Video = () => {
  const frame = useCurrentFrame(), t = frame / FPS;
  const start = SCENES.map((s) => section(s.at).from), end = [...start.slice(1), M.duration];
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Audio src={staticFile("music.mp3")} />
      <svg viewBox="0 0 1920 1080">
        {SCENES.map(({ at, Draw }, i) => {
          const a = i ? start[i] - FADE : 0;
          return t < a || t >= end[i] ? null : <g key={at} opacity={i ? smooth(t, a, start[i]) : 1}><Draw t={t} p={clamp((t - a) / (end[i] - a))} /></g>;
        })}
        <Film frame={frame} dark={0.36} />
        <Title t={t} />
        <rect width={1920} height={1080} fill="#000" opacity={Math.max(1 - smooth(t, 0, 1.5), smooth(t, M.duration - 3.5, M.duration - 0.2))} />
      </svg>
    </AbsoluteFill>
  );
};
