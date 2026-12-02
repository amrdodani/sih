import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { theme, clamp } from "../theme";
import { Entrance, Label, SceneExit } from "../components/layers";

const RATE = 0.03, YEARS = 10, W = 1040, H = 560, PADL = 90, PADB = 50, Y0 = 100, Y1 = 140;
const level = (t: number) => 100 * Math.pow(1 + RATE, t);
const X = (t: number) => PADL + (t / YEARS) * (W - PADL - 20);
const Y = (v: number) => H - PADB - ((v - Y0) / (Y1 - Y0)) * (H - PADB - 30);
export const DRAW_START = 22, DRAW_END = 128;
export const progressAt = (frame: number) =>
  interpolate(frame, [DRAW_START, DRAW_END], [0, 1], { ...clamp, easing: theme.ease.inOut });
/** Frames (within scene) at which the line reaches each whole year. */
export const yearFrames = Array.from({ length: YEARS }, (_, i) => {
  for (let f = DRAW_START; f <= DRAW_END; f++) if (progressAt(f) * YEARS >= i + 1) return f;
  return DRAW_END;
});

export const S3Chart: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const prog = progressAt(frame);
  const cur = level(prog * YEARS);
  const pts = Array.from({ length: 101 }, (_, i) => `${i === 0 ? "M" : "L"}${X((i / 100) * YEARS).toFixed(1)},${Y(level((i / 100) * YEARS)).toFixed(1)}`).join(" ");
  const grid = [100, 110, 120, 130, 140];
  const note = spring({ frame: frame - 134, fps, config: theme.spring.smooth });
  return (
    <SceneExit>
      <AbsoluteFill style={{ padding: "190px 140px 0 140px" }}>
        <Label delay={2}>Compounding · 3% a year · 10 years</Label>
        <div style={{ display: "flex", alignItems: "flex-start", gap: 70, marginTop: 40 }}>
          <Entrance delay={6} style={{ width: W }}>
            <svg width={W} height={H} style={{ overflow: "visible" }}>
              {grid.map((g) => (
                <g key={g}>
                  <line x1={PADL} x2={W - 20} y1={Y(g)} y2={Y(g)} stroke="rgba(244,233,218,0.1)" strokeWidth={2} />
                  <text x={PADL - 18} y={Y(g) + 8} textAnchor="end" fontFamily={theme.fonts.mono} fontSize={24} fill={theme.colors.textDim}>${g}</text>
                </g>
              ))}
              {[0, 5, 10].map((t) => (
                <text key={t} x={X(t)} y={H - 8} textAnchor="middle" fontFamily={theme.fonts.mono} fontSize={24} fill={theme.colors.textDim}>Year {t}</text>
              ))}
              <path d={pts} pathLength={1} fill="none" stroke={theme.colors.primary} strokeWidth={9} strokeLinecap="round" strokeLinejoin="round"
                strokeDasharray={1} strokeDashoffset={1 - prog} style={{ filter: `drop-shadow(0 0 18px ${theme.colors.glow})` }} />
              {Array.from({ length: YEARS + 1 }, (_, i) => {
                const s = i === 0 ? 1 : spring({ frame: frame - yearFrames[i - 1], fps, config: theme.spring.snappy });
                return <circle key={i} cx={X(i)} cy={Y(level(i))} r={11 * s} fill={theme.colors.accent} />;
              })}
            </svg>
          </Entrance>
          <div style={{ paddingTop: 30, width: 520 }}>
            <Entrance delay={14}>
              <div style={{ fontFamily: theme.fonts.body, fontWeight: 500, fontSize: 30, color: theme.colors.textDim }}>The same $100 basket costs</div>
              <div style={{ fontFamily: theme.fonts.display, fontWeight: 700, fontSize: 138, letterSpacing: "-0.04em", lineHeight: 1.05,
                fontVariantNumeric: "tabular-nums", color: theme.colors.text }}>${cur.toFixed(2)}</div>
              <div style={{ fontFamily: theme.fonts.body, fontWeight: 500, fontSize: 30, color: theme.colors.textDim }}>
                at year {(prog * YEARS).toFixed(1)}
              </div>
            </Entrance>
            <div style={{ opacity: note, transform: `translateY(${interpolate(note, [0, 1], [24, 0])}px)`, marginTop: 40,
              fontFamily: theme.fonts.display, fontWeight: 600, fontSize: 44, lineHeight: 1.15, color: theme.colors.text }}>
              About 34% more, with no single big jump.
            </div>
          </div>
        </div>
      </AbsoluteFill>
    </SceneExit>
  );
};
