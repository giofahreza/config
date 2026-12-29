// What the music does at second t. Every movement that should follow the music comes from here, never from typed seconds.
import data from "./music.json";

type Data = {
  title: string; bpm: number; beat: number; beatsPerBar: number; duration: number;
  sections: { name: string; from: number; to: number; scene: string }[];
  energy: number[]; // loudness 0..1, one value per frame, smooth
  notes: Record<string, number[][]>; // per instrument: [second, length, midi note, velocity]
};
export const M = data as unknown as Data;
export const FPS = 30;

export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const mix = (a: number, b: number, p: number) => a + (b - a) * p;
export const smooth = (t: number, from: number, to: number) => { const p = clamp((t - from) / (to - from)); return p * p * (3 - 2 * p); };
/** The same number between 0 and 1 for the same i, every frame. Use this, never Math.random(). */
export const rnd = (i: number, k = 0) => { const x = Math.sin(i * 127.1 + k * 311.7 + 7.3) * 43758.5453; return x - Math.floor(x); };

/** Beats since the start, e.g. 12.5 */
export const beat = (t: number) => t / M.beat;
/** Swings between -1 and 1, one way per `beats` beats: for breathing, leaning and rocking in time. */
export const sway = (t: number, beats = 4, shift = 0) => Math.sin((beat(t) / beats + shift) * Math.PI);
export const energy = (t: number) => M.energy[clamp(Math.round(t * FPS), 0, M.energy.length - 1)];

const part = (inst: string) => {
  const n = M.notes[inst];
  if (!n) throw new Error(`No instrument "${inst}" in music.json; there are: ${Object.keys(M.notes).join(", ")}`);
  return n;
};
const lastBefore = (n: number[][], t: number) => { let a = 0, b = n.length; while (a < b) { const m = (a + b) >> 1; if (n[m][0] <= t) a = m + 1; else b = m; } return a - 1; };
/** 1 at the moment `inst` plays a note, then fades within `fade` seconds. For lights, ripples, petals. `keys` limits it, e.g. to one drum. */
export const hit = (inst: string, t: number, fade = 0.6, keys?: number[]) => {
  const n = part(inst);
  for (let i = lastBefore(n, t); i >= 0 && n[i][0] > t - fade; i--) if (!keys || keys.includes(n[i][2])) return (1 - (t - n[i][0]) / fade) ** 2;
  return 0;
};
/** The notes of `inst` that began in the last `span` seconds: one drawn thing per note (ripple, spark, bird). `age` in seconds, `i` stays the same for a note, `high` 0..1 is its pitch. */
export const recent = (inst: string, t: number, span: number) => {
  const n = part(inst), out: { i: number; age: number; high: number; vel: number }[] = [], ks = n.map((x) => x[2]), lo = Math.min(...ks), hi = Math.max(...ks);
  for (let i = lastBefore(n, t); i >= 0 && n[i][0] > t - span; i--) out.push({ i, age: t - n[i][0], high: hi > lo ? (n[i][2] - lo) / (hi - lo) : 0.5, vel: n[i][3] / 127 });
  return out;
};
export const section = (name: string) => {
  const s = M.sections.find((x) => x.name === name);
  if (!s) throw new Error(`No section "${name}" in music.json; there are: ${M.sections.map((x) => x.name).join(", ")}`);
  return s;
};
