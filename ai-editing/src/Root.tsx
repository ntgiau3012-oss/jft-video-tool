import {Composition, staticFile} from 'remotion';
import {Captioned, type CaptionData} from './Captioned';
import {RobotEpisode, plan, type Voice} from './RobotEpisode';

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
    defaultProps={{voice: null as Voice | null}}
    calculateMetadata={async () => {
      const res = await fetch(staticFile('iidesu/voice.json'));
      if (!res.ok) throw new Error('Chưa có giọng đọc - hãy chạy scripts/voice.py episodes/iidesu.json');
      const voice: Voice = await res.json();
      return {durationInFrames: plan(voice).end, props: {voice}};
    }}
  />
  </>
);
