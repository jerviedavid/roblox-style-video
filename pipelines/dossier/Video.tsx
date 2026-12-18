import React from "react";
import { AbsoluteFill, Audio, staticFile } from "remotion";
import { T } from "../../styles/dossier/tokens";
import { FilmLayer, Gate, K, TypeLabel, WorldCam, WorldDesk, WPrint } from "../../styles/dossier/kit";
import timeline from "./timeline.json";

type Card = { t: number; title: string; detail: string; image?: string };
const story: { slug: string; title: string; duration: number; cards: Card[] } = timeline;
const points: K[] = [
  { t: 0, x: 960, y: 540, z: 1 },
  ...story.cards.flatMap((card, i): K[] => {
    const x = 960 + i * 1500;
    return [
      { t: Math.max(0.01, card.t), x, y: 540, z: 0.94 },
      { t: Math.min(story.duration, card.t + 0.8), x, y: 540, z: 1.02 },
    ];
  }),
  { t: story.duration, x: 960 + (story.cards.length - 1) * 1500, y: 540, z: 1.05 },
];

export const Video: React.FC = () => (
  <AbsoluteFill style={{ background: T.color.desk }}>
    <Gate>
      <WorldCam keys={points}>
        <WorldDesk w={story.cards.length * 1500 + 3000} h={1800} />
        {story.cards.map((card, i) => {
          const x = 960 + i * 1500;
          return <React.Fragment key={i}>
            {card.image && <WPrint src={`${story.slug}/${card.image}`} aspect={1.5} w={600}
              keys={[{ t: card.t, x: x + 250, y: 680, s: 1, r: i % 2 ? 3 : -3 }]}
              t0={card.t} />}
            <TypeLabel text={card.title} t={card.t} cps={20} size={48}
              style={{ left: x - 650, top: card.image ? 190 : 350, color: T.color.title }} />
            <TypeLabel text={card.detail} t={card.t + 0.5} cps={26} size={27}
              style={{ left: x - 650, top: card.image ? 275 : 440 }} />
          </React.Fragment>;
        })}
      </WorldCam>
    </Gate>
    <FilmLayer />
    <Audio src={staticFile(`${story.slug}/mix.wav`)} />
  </AbsoluteFill>
);
