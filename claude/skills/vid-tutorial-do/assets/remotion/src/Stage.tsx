// The parts every recorded tutorial shares. What is particular to one video lives in Overlay.tsx.
import { Video as Clip } from "@remotion/media";
import { staticFile, useCurrentFrame } from "remotion";
import { ProfessorIO } from "./characters/professor-io/ProfessorIO";
import { mix, pop, ramp } from "./kit/anim";
import { loud } from "./kit/mouth";
import { Backdrop, C, LookDefs, Ui } from "./look";
import type { Act } from "./rig/pose";
import { SCREEN, TAPS } from "./screen";
import { timing } from "./timing";

/** Frame at which word `i` of a line is spoken. */
export const w = (line: keyof typeof timing.words, i: number) => timing.words[line][i];
export const page: React.CSSProperties = { position: "absolute", width: 1920, height: 1080 };

/** Recording point (x, y) is shown at page point (sx, 540), enlarged z times. Points are always in recording pixels. */
export type Cam = readonly [x: number, y: number, z: number, sx: number];
/** Camera moves in time order: [frame, length, target]. The camera rests between them. */
export type Moves = readonly [frame: number, len: number, to: Cam][];
const SX = SCREEN.phone ? 760 : 960;
/** The whole recording: a phone standing left of the host, or a desktop filling the page. */
export const WHOLE: Cam = [SCREEN.w / 2, SCREEN.h / 2, SCREEN.phone ? 1036 / SCREEN.h : 1920 / SCREEN.w, SX];
/** Close on a point. A phone stays centred and only slides up or down, so pass its y; a desktop shot stays inside the recording. */
export const close = (x: number, y: number, z: number): Cam => {
  if (SCREEN.phone) return [SCREEN.w / 2, y, z, SX];
  const hw = 960 / z;
  const hh = 540 / z;
  return [Math.min(SCREEN.w - hw, Math.max(hw, x)), Math.min(SCREEN.h - hh, Math.max(hh, y)), z, SX];
};
export const camera = (moves: Moves, f: number) => {
  let c: readonly number[] = moves[0][2];
  for (const [at, len, to] of moves) c = c.map((v, i) => mix(v, to[i], ramp(f, at, at + len)));
  const [x, y, z, sx] = c;
  return { x: sx - x * z, y: 540 - y * z, z };
};
/** Children are drawn on the recording and move with it. */
export const OnScreen: React.FC<{ moves: Moves; children: React.ReactNode }> = ({ moves, children }) => {
  const c = camera(moves, useCurrentFrame());
  return <g transform={`translate(${c.x} ${c.y}) scale(${c.z})`}>{children}</g>;
};
/** Background, phone body and the real recording. */
export const Recording: React.FC<{ moves: Moves }> = ({ moves }) => {
  const { x, y, z } = camera(moves, useCurrentFrame());
  return (
    <>
      <svg viewBox="0 0 1920 1080" style={page}>
        <LookDefs />
        <Backdrop x={SX} />
        {SCREEN.phone ? (
          <g transform={`translate(${x} ${y}) scale(${z})`}>
            <rect x={-34} y={-34} width={SCREEN.w + 68} height={SCREEN.h + 68} rx={110} fill="#05070d" stroke="#6b7488" strokeWidth={8} />
          </g>
        ) : null}
      </svg>
      <Clip
        src={staticFile("record.mp4")}
        muted
        style={{ position: "absolute", left: 0, top: 0, width: SCREEN.w, height: SCREEN.h, maxWidth: "none", borderRadius: SCREEN.phone ? 76 : 0, transformOrigin: "0 0", transform: `translate(${x}px, ${y}px) scale(${z})` }}
      />
    </>
  );
};
/** A mark where each real tap or click lands. Goes inside OnScreen. */
export const Taps: React.FC = () => {
  const f = useCurrentFrame();
  const r = SCREEN.phone ? 46 : 30;
  return (
    <>
      {TAPS.filter(([a]) => f >= a - 7 && f < a + 12).map(([a, x, y]) => {
        const out = ramp(f, a, a + 12);
        return (
          <g key={a} transform={`translate(${x} ${y})`}>
            <circle r={r * (1 + out * 1.5)} fill="none" stroke={C.yellow} strokeWidth={r * 0.2 * (1 - out)} />
            {SCREEN.phone ? <circle r={mix(70, 42, ramp(f, a - 7, a))} fill={C.yellow} opacity={0.62 * ramp(f, a - 7, a - 2) * (1 - ramp(f, a + 3, a + 12))} /> : null}
          </g>
        );
      })}
    </>
  );
};
export type Step = { t: string; on: number; done: number };
/** The steps of the tutorial with ticks: a column beside a phone, a row along the bottom of a desktop. */
export const Steps: React.FC<{ steps: Step[] }> = ({ steps }) => {
  const f = useCurrentFrame();
  const from = steps[0].on - 6;
  const wide = SCREEN.phone ? 400 : 280;
  return (
    <g opacity={ramp(f, from, from + 12)}>
      {steps.map((s, i) => {
        const on = f >= s.on;
        const done = f >= s.done;
        const [x, y] = SCREEN.phone ? [1390, 52 + i * 76] : [60 + i * 300, 992];
        return (
          <g key={s.t} transform={`translate(${x} ${y}) scale(${0.7 + 0.3 * pop(f, from + i * 4, 10)})`}>
            <rect width={wide} height={64} rx={32} fill={on ? "#252c40" : C.panel} stroke={C.line} strokeWidth={2} />
            <circle cx={36} cy={32} r={22} fill={done ? C.green : on ? C.violet : "#59627a"} />
            {done ? <path d="M26 32L34 40L48 24" fill="none" stroke={C.ink} strokeWidth={6} strokeLinecap="round" strokeLinejoin="round" /> : <Ui x={36} y={42} size={28} anchor="middle" bold>{i + 1}</Ui>}
            <Ui x={74} y={44} size={wide / 12 + 4} bold o={on ? 1 : 0.6}>{s.t}</Ui>
          </g>
        );
      })}
    </g>
  );
};
/** What is typed or done, large enough for a small phone: [from, to, text]. One at a time. */
export const Code: React.FC<{ items: [from: number, to: number, text: string][] }> = ({ items }) => {
  const f = useCurrentFrame();
  const a = items.find((q) => f >= q[0] && f < q[1]);
  if (!a) return null;
  const k = ramp(f, a[0], a[0] + 8) * (1 - ramp(f, a[1] - 6, a[1]));
  const max = SCREEN.phone ? 430 : 1060;
  const size = Math.min(SCREEN.phone ? 54 : 66, max / (a[2].length * 0.61));
  const wide = SCREEN.phone ? 470 : a[2].length * size * 0.61 + 90;
  const [x, y] = SCREEN.phone ? [1390, 366] : [60, 860];
  return (
    <g opacity={k} transform={`translate(${x} ${y + (1 - k) * 20})`}>
      <rect width={wide} height={100} rx={20} fill="#05070d" stroke={C.yellow} strokeWidth={3} />
      <text x={wide / 2} y={50 + size * 0.34} textAnchor="middle" fontSize={size} fontFamily="monospace" fontWeight={700} fill={C.yellow} xmlSpace="preserve">{a[2]}</text>
    </g>
  );
};
/** Professor IO beside the recording, bottom right; his beak follows the voice. `acts` are in video frames. */
export const Host: React.FC<{ acts: Act[]; x?: number; scale?: number }> = ({ acts, x = SCREEN.phone ? 1630 : 1670, scale = 1.1 }) => {
  const f = useCurrentFrame();
  return (
    <g filter="url(#sticker)">
      <g transform={`translate(0 ${(1 - pop(f, 4, 14)) * 800})`}>
        <ProfessorIO x={x} y={1050} scale={scale} flip shadow={false} talk={loud} acts={acts} />
      </g>
    </g>
  );
};
