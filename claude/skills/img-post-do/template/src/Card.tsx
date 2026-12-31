import { AbsoluteFill } from "remotion";
import type { Compare } from "./types";

// Shrinks a line until it fits its box.
const fit = (text: string, size: number, weight: number, max: number) => {
  const ctx = document.createElement("canvas").getContext("2d")!;
  ctx.font = `${weight} ${size}px CardSans`;
  return Math.min(size, (size * max) / ctx.measureText(text).width);
};

export const Line = ({
  text,
  y,
  size,
  weight = 400,
  x = 79,
  max = 1042,
}: {
  text: string;
  y: number;
  size: number;
  weight?: number;
  x?: number;
  max?: number;
}) => (
  <text
    x={x}
    y={y}
    fontSize={fit(text, size, weight, max)}
    fontWeight={weight}
    fill="#f4f2f1"
  >
    {text}
  </text>
);

const TOKEN =
  /(\/\/.*|'[^']*'|\b(?:function|const|let|var|return|if)\b|\b\d+\b)/g;
const color = (t: string) => {
  if (t.startsWith("//")) return "#c29490";
  if (t.startsWith("'")) return "#e9c48f";
  if (/^\d/.test(t)) return "#e9a06a";
  if (/^(function|const|let|var|return|if)$/.test(t)) return "#f08a78";
  return "#f4e6e4";
};

const Node = ({
  x,
  y,
  label,
  leaf,
}: {
  x: number;
  y: number;
  label: string;
  leaf?: boolean;
}) => (
  <g>
    <rect
      x={x}
      y={y}
      width={130}
      height={46}
      rx={5}
      fill={leaf ? "#d3c19d" : "#728b9c"}
    />
    <text
      x={x + 65}
      y={y + 31}
      textAnchor="middle"
      fontSize={23}
      fontWeight={600}
      fill="#16222c"
    >
      {label}
    </text>
  </g>
);

const WIRE = { stroke: "#c0b399", strokeWidth: 2, fill: "none" };
const COLUMN_X = [658, 886];
const COLUMN_Y = 548;

// Two fixed boxes on top, then one indented list per column: [depth, label].
const Tree = ({ tree }: { tree: Compare["tree"] }) => {
  const columns = tree.columns as [number, string][][];
  return (
    <g>
      <path d="M837 431V458M837 504V526M723 548V526H951V548" {...WIRE} />
      {tree.top.map((label, i) => (
        <Node key={label} x={772} y={385 + i * 73} label={label} />
      ))}
      {columns.map((rows, c) =>
        rows.map(([depth, label], i) => {
          const x = COLUMN_X[c] + depth * 38;
          const y = COLUMN_Y + i * 70;
          // The parent is the nearest earlier row one level up.
          const parent = rows.slice(0, i).map((r) => r[0]).lastIndexOf(depth - 1);
          return (
            <g key={`${c}-${label}`}>
              {parent >= 0 ? (
                <path
                  d={`M${x - 20} ${COLUMN_Y + parent * 70 + 46}V${y + 23}H${x}`}
                  {...WIRE}
                />
              ) : null}
              <Node
                x={x}
                y={y}
                label={label}
                leaf={!rows[i + 1] || rows[i + 1][0] <= depth}
              />
            </g>
          );
        }),
      )}
    </g>
  );
};

const Callout = ({
  x,
  edge,
  title,
  body,
}: {
  x: number;
  edge: string;
  title: string;
  body: string;
}) => (
  <g>
    <path
      d={`M${x + 20} 884H${x + 50}L${x + 78} 855L${x + 106} 884H${x + 490}Q${x + 510} 884 ${x + 510} 904V1060Q${x + 510} 1080 ${x + 490} 1080H${x + 20}Q${x} 1080 ${x} 1060V904Q${x} 884 ${x + 20} 884Z`}
      fill="#160f11"
      stroke={edge}
      strokeWidth={1.5}
    />
    <Line x={x + 35} y={967} size={50} weight={700} max={440} text={title} />
    <Line x={x + 35} y={1032} size={38} max={440} text={body} />
  </g>
);

export const Card = (p: Compare) => (
  <AbsoluteFill>
    <svg viewBox="0 0 1200 1200" fontFamily="CardSans">
      <defs>
        <pattern
          id="grid"
          width={14}
          height={14}
          patternUnits="userSpaceOnUse"
        >
          <path d="M14 0H0V14" fill="none" stroke="#fff" strokeOpacity={0.045} />
        </pattern>
        <radialGradient id="red" cx=".15" cy=".05" r="1.1">
          <stop offset="0" stopColor="#722124" />
          <stop offset=".6" stopColor="#47191a" />
          <stop offset="1" stopColor="#351617" />
        </radialGradient>
        <linearGradient id="blue" x1="0" y1="1" x2="1" y2="0">
          <stop offset="0" stopColor="#374652" />
          <stop offset="1" stopColor="#2a3f4e" />
        </linearGradient>
        <clipPath id="left">
          <path d="M79 355H653L534 845H79Z" />
        </clipPath>
      </defs>

      <rect width={1200} height={1200} fill="#120d0e" />
      <circle cx={62} cy={58} r={215} fill="#4a1215" opacity={0.75} />
      <circle cx={1150} cy={610} r={180} fill="#57151a" opacity={0.85} />
      <circle cx={800} cy={985} r={200} fill="#641a1f" opacity={0.85} />
      <rect width={1200} height={1200} fill="url(#grid)" />
      <path
        d="M1066 16l18-18M1080 16l18-18M1094 16l18-18"
        stroke="#8e2a30"
        strokeWidth={2}
      />

      <Line y={152} size={66} weight={800} text={p.headline} />
      <Line y={228} size={60} weight={700} text={p.subheadline} />
      <Line y={305} size={43} text={p.tagline} />

      <path
        d="M91 355H653L534 845H91Q79 845 79 833V367Q79 355 91 355Z"
        fill="url(#red)"
        stroke="#8a3236"
        strokeWidth={1.5}
      />
      <path
        d="M666 355H1109Q1121 355 1121 367V833Q1121 845 1109 845H547Z"
        fill="url(#blue)"
        stroke="#55707f"
        strokeWidth={1.5}
      />
      {["#d0524c", "#8d7270", "#8d7270"].map((c, i) => (
        <circle key={i} cx={102 + i * 19} cy={381} r={5.5} fill={c} />
      ))}

      <g clipPath="url(#left)">
        <g
          transform="translate(106 455) rotate(-3)"
          fontFamily="CardMono"
          fontSize={26}
          style={{ fontVariantLigatures: "none" }}
        >
          {p.code.map((line, i) => (
            <text key={i} y={i * 42} style={{ whiteSpace: "pre" }}>
              {line.split(TOKEN).map((t, j) => (
                <tspan key={j} fill={color(t)}>
                  {t}
                </tspan>
              ))}
            </text>
          ))}
        </g>
      </g>

      <Tree tree={p.tree} />

      <Callout x={79} edge="#7a3034" {...p.old} />
      <Callout x={611} edge="#4d6a7b" {...p.new} />

      <path d="M79 1116H1121" stroke="#6a2a2e" strokeWidth={1.5} />
      <Line y={1150} size={26} text={p.footer} />
    </svg>
  </AbsoluteFill>
);
