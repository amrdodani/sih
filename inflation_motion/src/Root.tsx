import React from "react";
import { AbsoluteFill, Audio, Composition, Sequence, staticFile } from "remotion";
import { BgMesh, Grade, Grain, Vignette } from "./components/layers";
import { S1Hook } from "./scenes/S1Hook";
import { S2Define } from "./scenes/S2Define";
import { S3Chart, yearFrames } from "./scenes/S3Chart";
import { S4Power } from "./scenes/S4Power";
import { S5Payoff } from "./scenes/S5Payoff";
import { theme } from "./theme";

const FPS = theme.fps;
const T = { s1: 0, s2: 90, s3: 230, s4: 400, s5: 500, end: 600 };
const sfx = (name: string, at: number, volume = 0.7) => (
  <Sequence key={`${name}-${at}`} from={Math.max(0, at)} durationInFrames={Math.ceil(FPS * 1.2)}>
    <Audio src={staticFile(`sfx/${name}.wav`)} volume={volume} />
  </Sequence>
);

// Narration (Piper, en_US-lessac-medium). [file, start frame, length in frames]
const VOICE: [string, number, number][] = [
  ["n1", 10, 72], ["n2", 104, 118], ["n3", 266, 122], ["n4", 420, 82], ["n5", 512, 78],
];

const Inflation: React.FC = () => (
  <AbsoluteFill style={{ background: theme.colors.bg }}>
    <BgMesh />
    <Sequence from={T.s1} durationInFrames={T.s2 - T.s1}><S1Hook /></Sequence>
    <Sequence from={T.s2} durationInFrames={T.s3 - T.s2}><S2Define /></Sequence>
    <Sequence from={T.s3} durationInFrames={T.s4 - T.s3}><S3Chart /></Sequence>
    <Sequence from={T.s4} durationInFrames={T.s5 - T.s4}><S4Power /></Sequence>
    <Sequence from={T.s5} durationInFrames={T.end - T.s5}><S5Payoff /></Sequence>
    <Grade />
    <Grain />
    <Vignette />
    <Sequence from={0} durationInFrames={T.end}><Audio src={staticFile("sfx/pad.wav")} volume={0.12} /></Sequence>
    {sfx("thump", 0, 0.8)}
    {sfx("whoosh", 6, 0.5)}
    {[T.s2, T.s3, T.s4, T.s5].map((s) => sfx("whoosh", s - 3, 0.55))}
    {sfx("pop", T.s2 + 78, 0.7)}
    {yearFrames.map((f) => sfx("tick", T.s3 + f - 1, 0.35))}
    {sfx("pop", T.s3 + 134, 0.6)}
    {sfx("pop", T.s4 + 66, 0.6)}
    {sfx("thump", T.s5 + 8, 0.7)}
    {VOICE.map(([n, from, len]) => (
      <Sequence key={n} from={from} durationInFrames={len}>
        <Audio src={staticFile(`voice/${n}.wav`)} volume={1} />
      </Sequence>
    ))}
  </AbsoluteFill>
);

export const Root: React.FC = () => (
  <Composition id="Inflation" component={Inflation} durationInFrames={T.end} fps={FPS} width={1920} height={1080} />
);
