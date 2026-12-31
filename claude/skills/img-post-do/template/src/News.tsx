import { AbsoluteFill } from "remotion";
import { Line } from "./Card";
import type { List } from "./types";

const WHITE = "#f4f2f1";
const MUTED = "#b9a9a9";
const RED = "#c8323c";
const BAR_WIDTH = 440;

export const News = (p: List) => {
  const max = Math.max(...p.items.map((r) => r.value ?? 0));
  return (
    <AbsoluteFill>
      <svg viewBox="0 0 1080 1350" fontFamily="CardSans">
        <rect width={1080} height={1350} fill="#120d0e" />
        <circle cx={60} cy={40} r={230} fill="#3d1013" opacity={0.7} />

        {p.title.map((t, i) => (
          <Line key={i} x={72} max={936} y={140 + i * 92} size={84} weight={800} text={t} />
        ))}
        <Line x={72} max={936} y={300} size={36} text={p.subtitle} />

        {p.items.map((r, i) => {
          const y = 350 + i * 222;
          return (
            <g key={r.name}>
              <path d={`M72 ${y}H1008`} stroke="#4a2a2d" strokeWidth={2} />
              <text x={72} y={y + 62} fontSize={46} fontWeight={700} fill={WHITE}>
                {r.name}
              </text>
              <text x={1008} y={y + 62} fontSize={30} fill={MUTED} textAnchor="end">
                {r.meta}
              </text>
              <text x={72} y={y + 112} fontSize={32} fill={MUTED}>
                {r.note}
              </text>
              {r.value === undefined ? null : (
                <rect x={72} y={y + 146} width={(BAR_WIDTH * r.value) / max} height={36} rx={4} fill={RED} />
              )}
              <text x={1008} y={y + 176} fontSize={36} fontWeight={600} fill={WHITE} textAnchor="end">
                {r.label}
              </text>
            </g>
          );
        })}

        <path d="M72 1238H1008" stroke="#4a2a2d" strokeWidth={2} />
        <Line x={72} max={936} y={1276} size={24} text={p.source} />
        <Line x={72} max={936} y={1318} size={26} text={p.footer} />
      </svg>
    </AbsoluteFill>
  );
};
