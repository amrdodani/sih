import { Easing, continueRender, delayRender, staticFile } from "remotion";

// Fonts are bundled locally in public/fonts (variable woff2), so rendering needs no network.
const display = { fontFamily: "Space Grotesk" };
const body = { fontFamily: "Inter" };
const handle = delayRender("fonts");
Promise.all([
  new FontFace("Space Grotesk", `url(${staticFile("fonts/SpaceGrotesk-700.woff2")})`, { weight: "300 700" }).load(),
  new FontFace("Inter", `url(${staticFile("fonts/Inter-400.woff2")})`, { weight: "100 900" }).load(),
]).then((faces) => { faces.forEach((f) => document.fonts.add(f)); continueRender(handle); })
  .catch((e) => { console.error("font load failed", e); continueRender(handle); });

// Single source of truth. Warm premium palette, ONE hero color (amber).
export const theme = {
  colors: {
    bg: "#1A120B",
    bgAlt: "#241912",
    primary: "#E8A33D", // hero, max one element per frame
    accent: "#F4E9DA",
    text: "#F4E9DA",
    textDim: "#B3A38C",
    glow: "rgba(232, 163, 61, 0.4)",
  },
  fonts: { display: display.fontFamily, body: body.fontFamily, mono: "DejaVu Sans Mono, monospace" },
  ease: {
    out: Easing.bezier(0.16, 1, 0.3, 1),
    inOut: Easing.bezier(0.83, 0, 0.17, 1),
    in: Easing.bezier(0.7, 0, 0.84, 0),
  },
  spring: {
    snappy: { damping: 14, stiffness: 160, mass: 0.6 },
    smooth: { damping: 20, stiffness: 90, mass: 1 },
    bouncy: { damping: 11, stiffness: 170, mass: 0.7 },
  },
  fps: 30,
} as const;
export const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export { display, body };
