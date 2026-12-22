import {AbsoluteFill, Html5Audio, OffthreadVideo, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

export type CaptionData = {
  media: string;
  hasVideo: boolean;
  duration: number;
  segments: {start: number; end: number; text: string}[];
};

export const Captioned = ({data}: {data: CaptionData | null}) => {
  const time = useCurrentFrame() / useVideoConfig().fps;
  if (!data) return null;
  const caption = data.segments.find((s) => time >= s.start && time < s.end);
  const src = staticFile(data.media);

  return (
    <AbsoluteFill style={{background: 'linear-gradient(#12263f, #0b1420)'}}>
      {data.hasVideo ? (
        <OffthreadVideo src={src} style={{width: '100%', height: '100%', objectFit: 'contain'}} />
      ) : (
        <Html5Audio src={src} />
      )}
      <AbsoluteFill style={{justifyContent: 'flex-end', alignItems: 'center', padding: '0 80px 420px'}}>
        {caption && (
          <div
            style={{
              fontFamily: '"Segoe UI", "Yu Gothic", "Noto Sans CJK JP", Arial, sans-serif',
              fontSize: 64,
              fontWeight: 700,
              lineHeight: 1.35,
              textAlign: 'center',
              color: 'white',
              background: 'rgba(0,0,0,.65)',
              borderRadius: 24,
              padding: '20px 36px',
            }}
          >
            {caption.text}
          </div>
        )}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
