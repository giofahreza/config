import React from "react";
import { mix } from "./music";

/** Slow camera: from one view to another over the scene. x, y is what stands in the middle, z the zoom (1..1.4). */
export type View = readonly [x: number, y: number, z: number];
/** A layer of the scene. depth 0 = sky (stands still), 1 = the main things, 1.5 = close to the lens. */
export const Layer = ({ v, depth = 1, children }: { v: View; depth?: number; children: React.ReactNode }) => {
  const z = 1 + (v[2] - 1) * depth;
  return <g transform={`translate(960 540) scale(${z}) translate(${-960 - (v[0] - 960) * depth} ${-540 - (v[1] - 540) * depth})`}>{children}</g>;
};
export const view = (a: View, b: View, p: number): View => [mix(a[0], b[0], p), mix(a[1], b[1], p), mix(a[2], b[2], p)];

/** t: second of the video. p: 0..1 through this scene. */
export type SceneProps = { t: number; p: number };
