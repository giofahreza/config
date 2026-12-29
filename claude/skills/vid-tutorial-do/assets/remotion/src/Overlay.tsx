// This video's own drawing: camera, marks, captions and the host's acting. A starter for the example tutorial.json: replace its content.
// Frames come from the words (`w("n002", 3)`) and the shots (`S.ask[0]`), so a new voice take moves everything along.
import { Sequence, useCurrentFrame } from "remotion";
import { ramp } from "./kit/anim";
import { Big, C, Circle, LookDefs, Note, Owl } from "./look";
import { close, Code, Host, type Moves, OnScreen, page, Steps, Taps, w, WHOLE } from "./Stage";
import { timing } from "./timing";

const S = timing.shots;

export const MOVES: Moves = [
  [0, 1, WHOLE],
  [w("n002", 1), 20, close(900, 500, 1.1)],
];

const Marks: React.FC = () => {
  const f = useCurrentFrame();
  const during = (a: number, b: number, n: React.ReactNode) => (f >= a && f < b ? n : null);
  return <>{during(w("n003", 0), S.ask[0], <Circle x={900} y={500} rx={90} ry={44} at={w("n003", 0)} c={C.green} />)}</>;
};

const Ask: React.FC = () => {
  const f = useCurrentFrame();
  const at = (i: number) => w("n004", i) - S.ask[0];
  return (
    <>
      <rect width={1920} height={1080} fill={C.bg} opacity={0.94 * ramp(f, 0, 10)} />
      <Owl shot="ask" x={440} y={1040} scale={2.05} at={2} acts={[{ at: 0, do: "wave" }, { at: 40, do: "point" }]} />
      <Big x={1350} y={480} size={150} at={at(0)} c={C.yellow}>COBA SENDIRI</Big>
      <Note x={980} y={700} at={at(2)} size={60}>Apa hasilmu?</Note>
    </>
  );
};

export const Overlay: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <svg viewBox="0 0 1920 1080" style={page}>
      <LookDefs />
      {f < S.ask[0] ? <OnScreen moves={MOVES}><Marks /><Taps /></OnScreen> : null}
      {f < S.ask[0] ? <Steps steps={[{ t: "Langkah 1", on: S.step[0], done: w("n003", 0) }]} /> : null}
      <Code items={[[w("n002", 2), S.ask[0], "=B2-C2"]]} />
      {f < S.ask[0] + 8 ? <Host acts={[{ at: 0, do: "explain" }, { at: S.step[0], do: "point" }, { at: w("n003", 0), do: "cheer" }]} /> : null}
      <Sequence layout="none" from={S.ask[0]}><Ask /></Sequence>
    </svg>
  );
};
