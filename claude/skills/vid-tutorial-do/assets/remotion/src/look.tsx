// The dark "screen recording" look: colours, lettering, annotations and the owl as a sticker.
import { loadFont as loadBig } from "@remotion/google-fonts/Anton";
import { loadFont as loadUi } from "@remotion/google-fonts/Inter";
import { useCurrentFrame } from "remotion";
import { ProfessorIO } from "./characters/professor-io/ProfessorIO";
import { pop, ramp } from "./kit/anim";
import { fontFamily as hand } from "./kit/font";
import { loud } from "./kit/mouth";
import type { Act } from "./rig/pose";
import { timing } from "./timing";

const big = loadBig("normal", { weights: ["400"], subsets: ["latin"] }).fontFamily;
const ui = loadUi("normal", { weights: ["500", "700"], subsets: ["latin"] }).fontFamily;

export const C = {
  bg: "#090b13",
  glow: "#211f45",
  panel: "#141824",
  panel2: "#1c2131",
  line: "#2e3548",
  text: "#eef1f8",
  dim: "#8d95a8",
  red: "#ff3d4d",
  green: "#38d48d",
  yellow: "#ffe04a",
  violet: "#7a6bff",
  ink: "#0f1319",
} as const;

export type ShotId = keyof typeof timing.shots;
/** Frame, inside a shot, at which word `i` of a line is spoken. */
export const word = (shot: ShotId, line: keyof typeof timing.words, i: number) =>
  timing.words[line][i] - timing.shots[shot][0];

type TextProps = {
  x: number;
  y: number;
  size: number;
  c?: string;
  anchor?: "start" | "middle" | "end";
  o?: number;
  bold?: boolean;
  children: React.ReactNode;
};
export const Ui: React.FC<TextProps> = ({ x, y, size, c = C.text, anchor = "start", o = 1, bold, children }) => (
  <text x={x} y={y} fontSize={size} fill={c} textAnchor={anchor} opacity={o} fontFamily={ui} fontWeight={bold ? 700 : 500}>
    {children}
  </text>
);
/** Big bold number or claim, pops in at frame `at`. */
export const Big: React.FC<TextProps & { at: number; rot?: number }> = ({ x, y, size, c = "#ffffff", at, rot = 0, anchor = "middle", children }) => {
  const k = pop(useCurrentFrame(), at, 10);
  return k <= 0 ? null : (
    <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${0.6 + 0.4 * k})`} opacity={Math.min(1, k * 2)}>
      <text textAnchor={anchor} fontFamily={big} fontSize={size} fill={c} stroke={C.bg} strokeWidth={size * 0.12} strokeLinejoin="round" paintOrder="stroke">
        {children}
      </text>
    </g>
  );
};
/** Handwritten note that writes itself from left to right. */
export const Note: React.FC<{ x: number; y: number; at: number; size?: number; c?: string; rot?: number; children: string }> = ({ x, y, at, size = 62, c = "#ffffff", rot = -4, children }) => {
  const f = useCurrentFrame();
  const n = Math.floor(Math.max(0, f - at) * 1.3);
  return n <= 0 ? null : (
    <g transform={`translate(${x} ${y}) rotate(${rot})`}>
      <text fontFamily={hand} fontWeight={700} fontSize={size} fill={c} stroke={C.bg} strokeWidth={size * 0.16} strokeLinejoin="round" paintOrder="stroke">
        {children.slice(0, n)}
      </text>
    </g>
  );
};
/** A stroke that draws itself. */
export const Draw: React.FC<{ d: string; at: number; len?: number; c?: string; w?: number }> = ({ d, at, len = 12, c = C.red, w = 9 }) => {
  const k = ramp(useCurrentFrame(), at, at + len);
  return k <= 0 ? null : (
    <path d={d} pathLength={1} strokeDasharray="1 1.2" strokeDashoffset={1 - k} fill="none" stroke={c} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round" />
  );
};
/** Red marker circle, slightly open like a hand-drawn one. */
export const Circle: React.FC<{ x: number; y: number; rx: number; ry: number; at: number; c?: string }> = ({ x, y, rx, ry, at, c }) => (
  <Draw
    at={at}
    c={c}
    d={`M${x + rx * 0.75} ${y - ry * 0.85} C${x - rx * 0.2} ${y - ry * 1.35} ${x - rx * 1.15} ${y - ry * 0.8} ${x - rx} ${y + ry * 0.1} C${x - rx * 0.85} ${y + ry * 1.2} ${x + rx * 0.7} ${y + ry * 1.25} ${x + rx} ${y + ry * 0.15} C${x + rx * 1.12} ${y - ry * 0.6} ${x + rx * 0.6} ${y - ry * 1.1} ${x + rx * 0.2} ${y - ry * 1.12}`}
  />
);
/** Darkens everything but one rounded window. */
export const Spot: React.FC<{ x: number; y: number; w: number; h: number; k: number }> = ({ x, y, w, h, k }) => (
  <path
    fillRule="evenodd"
    fill={C.bg}
    opacity={0.78 * k}
    d={`M-2000 -2000H4000V4000H-2000Z M${x + 20} ${y}h${w - 40}q20 0 20 20v${h - 40}q0 20 -20 20h${40 - w}q-20 0 -20 -20v${40 - h}q0 -20 20 -20Z`}
  />
);
export const Panel: React.FC<{ x: number; y: number; w: number; h: number; c?: string; s?: string; children?: React.ReactNode }> = ({ x, y, w, h, c = C.panel, s = C.line, children }) => (
  <>
    <rect x={x} y={y} width={w} height={h} rx={18} fill={c} stroke={s} strokeWidth={2.5} />
    {children}
  </>
);
/** Near-black navy room with a soft violet glow. */
export const Backdrop: React.FC<{ x?: number; y?: number }> = ({ x = 960, y = 520 }) => (
  <>
    <rect x={-400} y={-400} width={2720} height={1880} fill={C.bg} />
    <ellipse cx={x} cy={y} rx={1150} ry={720} fill="url(#glow)" />
  </>
);
export const LookDefs: React.FC = () => (
  <defs>
    <radialGradient id="glow">
      <stop offset="0%" stopColor={C.glow} />
      <stop offset="100%" stopColor={C.glow} stopOpacity={0} />
    </radialGradient>
    <filter id="sticker" filterUnits="userSpaceOnUse" x={-400} y={-400} width={2720} height={1880} colorInterpolationFilters="sRGB">
      <feMorphology in="SourceAlpha" operator="dilate" radius={6} result="fat" />
      <feGaussianBlur in="fat" stdDeviation={1.2} result="soft" />
      <feComponentTransfer in="soft" result="edge">
        <feFuncA type="linear" slope={3} intercept={-1} />
      </feComponentTransfer>
      <feFlood floodColor="#ffffff" />
      <feComposite in2="edge" operator="in" result="white" />
      <feMerge>
        <feMergeNode in="white" />
        <feMergeNode in="SourceGraphic" />
      </feMerge>
    </filter>
  </defs>
);
/** Professor IO with the white sticker outline; pops up from below at frame `at`. His beak follows the narration. */
export const Owl: React.FC<{ shot: ShotId; x: number; y: number; scale: number; acts: Act[]; flip?: boolean; at?: number }> = ({ shot, x, y, scale, acts, flip, at }) => {
  const f = useCurrentFrame();
  const from = timing.shots[shot][0];
  const k = at === undefined ? 1 : pop(f, at, 13);
  return (
    <g filter="url(#sticker)">
      <g transform={`translate(0 ${(1 - k) * (1250 - y + 420 * scale)})`}>
        <ProfessorIO x={x} y={y} scale={scale} flip={flip} acts={acts} talk={(q) => loud(q + from)} shadow={false} />
      </g>
    </g>
  );
};
