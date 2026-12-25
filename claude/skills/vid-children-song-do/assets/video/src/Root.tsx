import { Composition } from "remotion";
import { Video, FPS, DURATION } from "./Video";

export const Root = () => (
  <Composition id="song" component={Video} fps={FPS} width={1920} height={1080} durationInFrames={Math.ceil(DURATION * FPS)} />
);
