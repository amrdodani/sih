import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { theme, clamp } from "../theme";
import { Label, SceneExit, WordReveal } from "../components/layers";

const Coin: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = spring({ frame, fps, config: theme.spring.bouncy });
  const rot = spring({ frame, fps, config: theme.spring.smooth });
  const breathe = 1 + Math.sin(frame / 22) * 0.015;
  const float = Math.sin(frame / 30) * 6;
  const size = 440;
  return (
    <div style={{ position: "relative", width: size, height: size, transform: `translateY(${float}px) scale(${p * breathe}) rotate(${interpolate(rot, [0, 1], [-40, 0])}deg)` }}>
      {[0, 1].map((i) => {
        const r = spring({ frame: frame - 6 - i * 6, fps, config: theme.spring.smooth });
        return <div key={i} style={{ position: "absolute", inset: -40 - i * 50, borderRadius: "50%",
          border: `2px solid ${theme.colors.primary}`, opacity: (1 - r) * 0.5 + 0.08, transform: `scale(${0.8 + r * 0.2})` }} />;
      })}
      <div style={{ position: "absolute", inset: 0, borderRadius: "50%",
        background: `radial-gradient(circle at 35% 30%, #F6C877, ${theme.colors.primary} 55%, #B8741A)`,
        boxShadow: `0 0 60px ${theme.colors.primary}66, 0 0 120px ${theme.colors.primary}33, inset 0 -20px 40px rgba(0,0,0,0.25)` }} />
      <div style={{ position: "absolute", inset: 34, borderRadius: "50%", border: "6px solid rgba(26,18,11,0.35)" }} />
      <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center",
        fontFamily: theme.fonts.display, fontWeight: 700, fontSize: 150, color: "#1A120B", letterSpacing: "-0.03em" }}>$100</div>
    </div>
  );
};

export const S1Hook: React.FC = () => {
  const frame = useCurrentFrame();
  const shift = interpolate(frame, [0, 90], [0, -24], { ...clamp, easing: theme.ease.inOut });
  return (
    <SceneExit>
      <AbsoluteFill style={{ flexDirection: "row", alignItems: "center", justifyContent: "space-between", padding: "0 150px 0 160px" }}>
        <div style={{ width: 960, transform: `translateX(${shift}px)` }}>
          <Label delay={2}>Inflation, explained</Label>
          <div style={{ height: 28 }} />
          <WordReveal text="Why does your money buy less every year?" delay={8} per={3}
            style={{ fontFamily: theme.fonts.display, fontWeight: 700, fontSize: 112, lineHeight: 1.05, letterSpacing: "-0.03em" }} />
        </div>
        <Coin />
      </AbsoluteFill>
    </SceneExit>
  );
};
