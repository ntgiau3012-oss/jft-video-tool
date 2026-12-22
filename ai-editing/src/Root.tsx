import {Composition, staticFile} from 'remotion';
import {Captioned, type CaptionData} from './Captioned';
import type {Episode, Voice} from './episode';
import {RobotEpisode} from './RobotEpisode';
import {plan} from './plan.mjs';

const FPS = 30;

export const Root = () => (
  <>
  <Composition
    id="Captioned"
    component={Captioned}
    width={1080}
    height={1920}
    fps={FPS}
    durationInFrames={FPS}
    defaultProps={{data: null as CaptionData | null}}
    calculateMetadata={async () => {
      const res = await fetch(staticFile('captions.json'));
      if (!res.ok) {
        throw new Error('Chưa có public/captions.json - hãy chạy: npm run transcribe -- <file>');
      }
      const data: CaptionData = await res.json();
      return {
        durationInFrames: Math.max(1, Math.ceil(data.duration * FPS)),
        props: {data},
      };
    }}
  />
  <Composition
    id="RobotEpisode"
    component={RobotEpisode}
    width={1080}
    height={1920}
    fps={FPS}
    durationInFrames={FPS}
    defaultProps={{slug: 'iidesu', episode: null as Episode | null, voice: null as Voice | null}}
    calculateMetadata={async ({props}) => {
      const res = await fetch(staticFile(`voice/${props.slug}/voice.json`));
      if (!res.ok) throw new Error(`Chưa có giọng đọc - hãy chạy: npm run episode -- ${props.slug}`);
      const {episode, lines}: {episode: Episode; lines: Voice} = await res.json();
      return {durationInFrames: plan(lines).end, props: {...props, episode, voice: lines}};
    }}
  />
  </>
);
