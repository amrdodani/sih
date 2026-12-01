import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { theme } from "../theme";
import { Entrance, Label, SceneExit, WordReveal } from "../components/layers";

const BAR_W = 1300;
export const S4Power: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const shrink = spring({ frame: frame - 36, fps, config: { damping: 24, stiffness: 70 } });
  const pct = interpolate(shrink, [0, 1], [100, 100 / Math.pow(1.03, 10)]);
  const cap = spring({ frame: frame - 66, fps, config: theme.spring.smooth });
  const Row: React.FC<{ label: string; w: number; fill: string; value: string; delay: number }> = ({ label, w, fill, value, delay }) => (
    <Entrance delay={delay} from={30}>
      <div style={{ display: "flex", alignItems: "center", gap: 40 }}>
        <div style={{ width: 150, fontFamily: theme.fonts.mono, fontSize: 28, color: theme.colors.textDim }}>{label}</div>
        <div style={{ width: BAR_W, height: 92, borderRadius: 24, background: "rgba(244,233,218,0.06)", overflow: "hidden" }}>
          <div style={{ width: `${w}%`, height: "100%", background: fill, borderRadius: 24 }} />
        </div>
        <div style={{ fontFamily: theme.fonts.display, fontWeight: 700, fontSize: 64, color: theme.colors.text, fontVariantNumeric: "tabular-nums", width: 190 }}>{value}</div>
      </div>
    </Entrance>
  );
  return (
    <SceneExit>
      <AbsoluteFill style={{ padding: "190px 120px 0 160px" }}>
        <Label delay={2}>Flip it around</Label>
        <div style={{ height: 22 }} />
        <WordReveal text="What your $100 can buy" delay={6} per={3}
          style={{ fontFamily: theme.fonts.display, fontWeight: 700, fontSize: 96, letterSpacing: "-0.03em", lineHeight: 1.05 }} />
        <div style={{ display: "flex", flexDirection: "column", gap: 34, marginTop: 70 }}>
          <Row label="Year 0" w={100} fill="rgba(244,233,218,0.55)" value="100%" delay={20} />
          <Row label="Year 10" w={pct} fill={theme.colors.primary} value={`${pct.toFixed(1)}%`} delay={28} />
        </div>
        <div style={{ opacity: cap, transform: `translateY(${interpolate(cap, [0, 1], [24, 0])}px)`, marginTop: 56,
          fontFamily: theme.fonts.display, fontWeight: 600, fontSize: 52, color: theme.colors.text }}>
          Same $100. About 26% less stuff.
        </div>
      </AbsoluteFill>
    </SceneExit>
  );
};
