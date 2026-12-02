import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { theme, clamp } from "../theme";

export const BgMesh: React.FC = () => {
  const frame = useCurrentFrame();
  const d1 = Math.sin(frame / 55) * 50, d2 = Math.cos(frame / 70) * 40;
  return (
    <AbsoluteFill style={{ background: theme.colors.bg }}>
      <div style={{ position: "absolute", width: 1300, height: 1300, borderRadius: "50%", top: -600, left: -300 + d1,
        filter: "blur(50px)", background: `radial-gradient(circle, ${theme.colors.primary}2E, transparent 62%)` }} />
      <div style={{ position: "absolute", width: 1000, height: 1000, borderRadius: "50%", bottom: -480, right: -250 - d2,
        filter: "blur(70px)", background: `radial-gradient(circle, ${theme.colors.accent}14, transparent 65%)` }} />
    </AbsoluteFill>
  );
};

export const Grade: React.FC = () => (
  <AbsoluteFill style={{ pointerEvents: "none" }}>
    <AbsoluteFill style={{ backgroundColor: theme.colors.primary, mixBlendMode: "soft-light", opacity: 0.18 }} />
    <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.10), transparent 28%, transparent 72%, rgba(0,0,0,0.2))" }} />
  </AbsoluteFill>
);

export const Grain: React.FC = () => {
  const frame = useCurrentFrame();
  const noise = `url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='220' height='220'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2'/%3E%3C/filter%3E%3Crect width='220' height='220' filter='url(%23n)' opacity='0.5'/%3E%3C/svg%3E")`;
  return <AbsoluteFill style={{ pointerEvents: "none", backgroundImage: noise, backgroundSize: "220px",
    backgroundPosition: `${(frame * 7) % 220}px ${(frame * 13) % 220}px`, opacity: 0.06, mixBlendMode: "overlay" }} />;
};

export const Vignette: React.FC = () => (
  <AbsoluteFill style={{ pointerEvents: "none", background: "radial-gradient(ellipse at center, transparent 56%, rgba(0,0,0,0.3) 100%)" }} />
);

/** Entrance: opacity + rise + scale, spring driven. */
export const Entrance: React.FC<{ delay?: number; from?: number; children: React.ReactNode; style?: React.CSSProperties }> =
  ({ delay = 0, from = 40, children, style }) => {
    const frame = useCurrentFrame();
    const { fps } = useVideoConfig();
    const p = spring({ frame: frame - delay, fps, config: theme.spring.smooth });
    return (
      <div style={{ opacity: p, transform: `translateY(${interpolate(p, [0, 1], [from, 0])}px) scale(${interpolate(p, [0, 1], [0.94, 1])})`, ...style }}>
        {children}
      </div>
    );
  };

export const WordReveal: React.FC<{ text: string; delay?: number; per?: number; highlight?: string[]; style?: React.CSSProperties }> =
  ({ text, delay = 0, per = 3, highlight = [], style }) => {
    const frame = useCurrentFrame();
    const { fps } = useVideoConfig();
    return (
      <div style={{ display: "flex", flexWrap: "wrap", columnGap: 22, rowGap: 6, ...style }}>
        {text.split(" ").map((word, i) => {
          const p = spring({ frame: frame - delay - i * per, fps, config: theme.spring.snappy });
          const hot = highlight.includes(word);
          return (
            <span key={i} style={{ display: "inline-block", opacity: p, transform: `translateY(${interpolate(p, [0, 1], [30, 0])}px)`,
              color: hot ? theme.colors.primary : theme.colors.text,
              textShadow: hot ? `0 0 40px ${theme.colors.glow}` : undefined }}>{word}</span>
          );
        })}
      </div>
    );
  };

/** Wraps a scene: exits fast (10 frames) at the end of its Sequence. */
export const SceneExit: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const t = [durationInFrames - 10, durationInFrames - 1];
  const o = interpolate(frame, t, [1, 0], clamp);
  const y = interpolate(frame, t, [0, -36], { ...clamp, easing: theme.ease.in });
  return <AbsoluteFill style={{ opacity: o, transform: `translateY(${y}px)` }}>{children}</AbsoluteFill>;
};

export const Label: React.FC<{ children: React.ReactNode; delay?: number }> = ({ children, delay = 0 }) => (
  <Entrance delay={delay} from={20}>
    <div style={{ fontFamily: theme.fonts.mono, fontSize: 26, letterSpacing: "0.28em", color: theme.colors.textDim, textTransform: "uppercase" }}>
      {children}
    </div>
  </Entrance>
);
