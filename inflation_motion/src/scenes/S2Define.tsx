import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { theme } from "../theme";
import { Entrance, Label, SceneExit, WordReveal } from "../components/layers";

export const S2Define: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const count = spring({ frame: frame - 44, fps, config: { damping: 30, stiffness: 60 } });
  const price = interpolate(count, [0, 1], [100, 103]);
  const pill = spring({ frame: frame - 78, fps, config: theme.spring.bouncy });
  const float = Math.sin(frame / 30) * 4;
  const row: React.CSSProperties = { display: "flex", alignItems: "baseline", justifyContent: "space-between" };
  const num: React.CSSProperties = { fontFamily: theme.fonts.display, fontWeight: 700, fontSize: 92, letterSpacing: "-0.03em", fontVariantNumeric: "tabular-nums" };
  const cap: React.CSSProperties = { fontFamily: theme.fonts.body, fontWeight: 500, fontSize: 30, color: theme.colors.textDim };
  return (
    <SceneExit>
      <AbsoluteFill style={{ flexDirection: "row", alignItems: "center", justifyContent: "space-between", padding: "0 150px 0 160px" }}>
        <div style={{ width: 800 }}>
          <Label delay={2}>The definition</Label>
          <div style={{ height: 26 }} />
          <WordReveal text="Inflation is a general rise in prices over time." delay={6} per={3}
            style={{ fontFamily: theme.fonts.display, fontWeight: 700, fontSize: 88, lineHeight: 1.06, letterSpacing: "-0.03em" }} />
        </div>
        <Entrance delay={26} style={{ width: 720 }}>
          <div style={{ transform: `translateY(${float}px)`, background: theme.colors.bgAlt, borderRadius: 36, padding: "48px 56px",
            border: "1px solid rgba(244,233,218,0.08)", boxShadow: "0 40px 80px -20px rgba(0,0,0,0.6)" }}>
            <div style={{ ...cap, letterSpacing: "0.04em", marginBottom: 30 }}>Same basket of everyday goods</div>
            <div style={row}><span style={cap}>Today</span><span style={{ ...num, color: theme.colors.text }}>$100.00</span></div>
            <div style={{ height: 2, background: "rgba(244,233,218,0.1)", margin: "22px 0" }} />
            <div style={row}><span style={cap}>One year later</span>
              <span style={{ ...num, color: theme.colors.text }}>${price.toFixed(2)}</span></div>
            <div style={{ marginTop: 34, display: "flex", alignItems: "center", justifyContent: "space-between" }}>
              <div style={{ fontFamily: theme.fonts.mono, fontSize: 26, color: theme.colors.textDim }}>rate = (new − old) ÷ old</div>
              <div style={{ opacity: pill, transform: `scale(${interpolate(pill, [0, 1], [0.6, 1])})`, background: theme.colors.primary, color: "#1A120B",
                fontFamily: theme.fonts.display, fontWeight: 700, fontSize: 46, padding: "8px 28px", borderRadius: 999,
                boxShadow: `0 0 60px ${theme.colors.primary}66, 0 0 120px ${theme.colors.primary}33` }}>+3.0%</div>
            </div>
          </div>
        </Entrance>
      </AbsoluteFill>
    </SceneExit>
  );
};
