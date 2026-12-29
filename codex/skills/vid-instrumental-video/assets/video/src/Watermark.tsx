import { Img, staticFile } from "remotion";

/** The artist's logo, white with a soft shadow so that it is readable on light and dark. Same place and size in every video. */
export const Watermark = ({ width = 190, right = 56, top = 48, opacity = 0.7 }: { width?: number; right?: number; top?: number; opacity?: number }) => (
  <Img src={staticFile("watermark.png")} style={{ position: "absolute", right, top, width, opacity, filter: "drop-shadow(0 1px 5px rgba(0,0,0,.6))" }} />
);
