import { Audio } from "@remotion/media";
import { AbsoluteFill, staticFile } from "remotion";
import { C } from "./look";
import { MOVES, Overlay } from "./Overlay";
import { Recording } from "./Stage";

export const Picture: React.FC = () => <Overlay />;
export const Video: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: C.bg, overflow: "hidden" }}>
    <Recording moves={MOVES} />
    <Overlay />
    <Audio src={staticFile("audio/narration.mp3")} />
    <Audio src={staticFile("audio/music.mp3")} />
    <Audio src={staticFile("audio/sfx.mp3")} />
  </AbsoluteFill>
);
