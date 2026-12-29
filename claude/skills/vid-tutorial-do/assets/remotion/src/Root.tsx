import { Composition } from "remotion";
import { timing } from "./timing";
import { Audit } from "./kit/Audit";
import { Picture, Video } from "./Video";

const Audited: React.FC<{ frames: number[] }> = ({ frames }) => (
  <Audit frames={frames}>
    <Picture />
  </Audit>
);

const page = { durationInFrames: timing.durationInFrames, fps: timing.fps, width: 1920, height: 1080 };
export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="Video" component={Video} {...page} />
    <Composition id="Audit" component={Audited} defaultProps={{ frames: [0] }} {...page} />
  </>
);
