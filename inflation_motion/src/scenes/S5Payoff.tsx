import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { theme, clamp } from "../theme";
import { Entrance, Label, WordReveal } from "../components/layers";

export const S5Payoff: React.FC = () => {
  const frame = useCurrentFrame();
  const out = interpolate(frame, [88, 99], [1, 0], clamp);
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", opacity: out }}>
      <div style={{ textAlign: "center", display: "flex", flexDirection: "column", alignItems: "center" }}>
        <Label delay={0}>That's inflation</Label>
        <div style={{ height: 34 }} />
        <WordReveal text="Prices rise. Purchasing power falls." delay={8} per={4} highlight={["falls."]}
          style={{ justifyContent: "center", maxWidth: 1500, fontFamily: theme.fonts.display, fontWeight: 700, fontSize: 132, lineHeight: 1.05, letterSpacing: "-0.03em" }} />
        <Entrance delay={46} from={20} style={{ marginTop: 56 }}>
          <div style={{ fontFamily: theme.fonts.body, fontSize: 28, color: theme.colors.textDim }}>
            Illustrative example: a constant 3% a year. Not a forecast.
          </div>
        </Entrance>
      </div>
    </AbsoluteFill>
  );
};
