import { AbsoluteFill, Img, staticFile } from "remotion";
import type { Slides } from "./types";

const SHOT_WIDTH = 1080;

// A horizontal band of a real 1080 px wide screenshot.
const Shot = ({
  file,
  crop: [top, bottom],
  width,
  edge,
}: {
  file: string;
  crop: number[];
  width: number;
  edge: string;
}) => {
  const scale = width / SHOT_WIDTH;
  return (
    <div
      style={{
        width,
        height: (bottom - top) * scale,
        overflow: "hidden",
        borderRadius: 24,
        border: `2px solid ${edge}`,
        flexShrink: 0,
      }}
    >
      <Img
        src={staticFile(`shots/${file}`)}
        style={{ width, marginTop: -top * scale, display: "block" }}
      />
    </div>
  );
};

export const Carousel = ({ slide = 0, slides, theme, brand }: Slides) => {
  const s = slides[slide];
  const cover = slide === 0;
  return (
    <AbsoluteFill
      style={{
        backgroundColor: theme.ground,
        color: theme.text,
        fontFamily: "CardRoboto",
        padding: "72px 80px",
      }}
    >
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          fontSize: 30,
          color: theme.accent,
          marginBottom: 40,
        }}
      >
        <span>{brand}</span>
        <span style={{ color: theme.muted }}>
          {slide + 1} / {slides.length}
        </span>
      </div>
      <div
        style={{
          fontSize: cover || s.link ? 100 : 72,
          fontWeight: 700,
          lineHeight: 1.08,
          marginTop: s.link ? 200 : 0,
        }}
      >
        {s.title}
      </div>
      <div
        style={{ fontSize: 36, lineHeight: 1.4, color: theme.muted, marginTop: 26 }}
      >
        {s.body}
      </div>
      {s.shot && s.crop && s.width ? (
        <div
          style={{ display: "flex", justifyContent: "center", marginTop: 48 }}
        >
          <Shot
            file={s.shot}
            crop={s.crop}
            width={s.width}
            edge={theme.edge}
          />
        </div>
      ) : null}
      {s.fan ? (
        <div style={{ display: "flex", gap: 24, marginTop: 72 }}>
          {s.fan.map((file) => (
            <Shot
              key={file}
              file={file}
              crop={[0, 2280]}
              width={290}
              edge={theme.edge}
            />
          ))}
        </div>
      ) : null}
      {s.link ? (
        <div
          style={{
            marginTop: 80,
            alignSelf: "flex-start",
            backgroundColor: theme.button,
            borderRadius: 16,
            padding: "28px 40px",
            fontSize: 44,
          }}
        >
          {s.link}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};
