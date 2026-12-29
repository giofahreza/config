import { AbsoluteFill, Composition } from "remotion";
import { Video } from "./Video";
import { Watermark } from "./Watermark";
import { FPS, M } from "./music";

const Branded = () => <AbsoluteFill><Video /><Watermark /></AbsoluteFill>;

export const Root = () => (
  <Composition id="video" component={Branded} fps={FPS} width={1920} height={1080} durationInFrames={Math.round(M.duration * FPS)} />
);
