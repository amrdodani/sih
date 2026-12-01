// Synthesizes a tiny deterministic SFX kit as 16-bit mono WAVs. No downloads.
import fs from "node:fs";
const SR = 44100;
let seed = 7;
const rnd = () => ((seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296) * 2 - 1;
const write = (name, samples) => {
  const buf = Buffer.alloc(44 + samples.length * 2);
  buf.write("RIFF", 0); buf.writeUInt32LE(36 + samples.length * 2, 4); buf.write("WAVEfmt ", 8);
  buf.writeUInt32LE(16, 16); buf.writeUInt16LE(1, 20); buf.writeUInt16LE(1, 22);
  buf.writeUInt32LE(SR, 24); buf.writeUInt32LE(SR * 2, 28); buf.writeUInt16LE(2, 32);
  buf.writeUInt16LE(16, 34); buf.write("data", 36); buf.writeUInt32LE(samples.length * 2, 40);
  samples.forEach((s, i) => buf.writeInt16LE(Math.max(-1, Math.min(1, s)) * 32767, 44 + i * 2));
  fs.writeFileSync(`public/sfx/${name}.wav`, buf);
};
const gen = (sec, fn) => Array.from({ length: Math.floor(sec * SR) }, (_, i) => fn(i / SR, i));
// whoosh: band-swept noise
{ let lp = 0; write("whoosh", gen(0.7, (t) => { const k = 0.02 + 0.5 * Math.sin(Math.PI * t / 0.7) ** 2;
  lp += k * (rnd() - lp); return lp * 3.5 * Math.sin(Math.PI * t / 0.7) ** 1.5 * 0.7; })); }
// pop: pitch-drop sine
{ let ph = 0; write("pop", gen(0.25, (t) => { ph += 2 * Math.PI * (700 * Math.exp(-t * 22) + 140) / SR;
  return Math.sin(ph) * Math.exp(-t * 14) * 0.8; })); }
// tick
write("tick", gen(0.05, (t) => Math.sin(2 * Math.PI * 1800 * t) * Math.exp(-t * 90) * 0.5));
// thump: sine kick
{ let ph = 0; write("thump", gen(0.6, (t) => { ph += 2 * Math.PI * (120 * Math.exp(-t * 9) + 42) / SR;
  return Math.sin(ph) * Math.exp(-t * 6) * 0.95; })); }
// pad: detuned sines, 20s, slow swell, A minor-ish chord
write("pad", gen(20, (t) => { const env = Math.min(1, t / 2) * Math.min(1, (20 - t) / 2);
  const f = [110, 164.81, 220, 261.63]; let s = 0;
  f.forEach((fr, i) => { s += Math.sin(2 * Math.PI * fr * t) + Math.sin(2 * Math.PI * fr * 1.004 * t + i); });
  return (s / 8) * env * (0.8 + 0.2 * Math.sin(t * 0.8)); }));
