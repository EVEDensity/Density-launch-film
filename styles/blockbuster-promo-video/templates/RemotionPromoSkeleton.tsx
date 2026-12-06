import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Composition,
  Easing,
  OffthreadVideo,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';

/**
 * QINGZHAN · 澄观 — 55s Fusion Brand Film (1920x1080 @ 30fps, 1650 frames)
 * Fuses OpenAI IPO dynamic Swiss typography rhythm with《山河入盏》AI material morphs.
 *
 * Timeline:
 *  Act 1 (0–8s,   frames    0–240): Letter-mask opening ("ORIGIN") zooming into live tea ripple
 *  Act 2 (8–16s,  frames  240–480): Word-by-word whitespace kinetic beats + macro drop flash
 *  Act 3 (16–26s, frames  480–780): AI Material Morph I (Ripple -> Terraces) + Monospace Path HUD
 *  Act 4 (26–36s, frames  780–1080): AI Material Morph II (Terrace -> Gold Embroidery) + HUD
 *  Act 5 (36–46s, frames 1080–1380): AI Material Morph III (Gold Thread -> Mountain Ridge) + HUD
 *  Act 6 (46–55s, frames 1380–1650): Return to cup reflection -> Ending Capsule Video Window
 */

const PALETTE = {
  ivory: '#F4F3EE',
  ink: '#141517',
  muted: '#75736C',
  tealDeep: '#0B2228',
  amberGold: '#F0C674',
  white: '#FFFFFF',
};

const FONT_SANS = '"Inter Display", "Inter", "Noto Sans CJK SC", sans-serif';
const FONT_SERIF = '"Noto Serif CJK SC", Georgia, serif';
const FONT_MONO = '"Noto Sans Mono", "JetBrains Mono", monospace';

export interface PromoProps {
  brandName: string;
  brandSub: string;
  openingWord: string;
  outroHeadline: string;
  rippleClipSrc: string;
  terraceMorphSrc: string;
  silkMorphSrc: string;
  ridgeMorphSrc: string;
  returnClipSrc: string;
  bgmSrc?: string;
}

export const defaultPromoProps: PromoProps = {
  brandName: 'QINGZHAN · 澄观',
  brandSub: '一滴入微，万象澄明',
  openingWord: 'ORIGIN',
  outroHeadline: 'Built for stillness.',
  rippleClipSrc: staticFile('clips/act1_ripple.mp4'),
  terraceMorphSrc: staticFile('clips/act3_ripple_to_terrace.mp4'),
  silkMorphSrc: staticFile('clips/act4_terrace_to_silk.mp4'),
  ridgeMorphSrc: staticFile('clips/act5_silk_to_ridge.mp4'),
  returnClipSrc: staticFile('clips/act6_horizon_in_cup.mp4'),
  bgmSrc: staticFile('audio/ambient_soundscape.wav'),
};

/* -------------------------------------------------------------------------- */
/* Act 1: Letter-Mask Opening (0–8s, 240 frames)                              */
/* -------------------------------------------------------------------------- */
const LetterMaskIntro: React.FC<{
  word: string;
  sub: string;
  videoSrc: string;
}> = ({ word, sub, videoSrc }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const enterScale = spring({
    frame,
    fps,
    config: { damping: 18, stiffness: 90 },
  });

  // Exponential zoom-through into the letterform at frames 170–240
  const zoomProgress = interpolate(frame, [165, 240], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.in(Easing.exp),
  });
  const maskScale = 0.92 + enterScale * 0.08 + zoomProgress * 18;
  const subOpacity = interpolate(frame, [20, 45, 155, 175], [0, 1, 1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <AbsoluteFill style={{ backgroundColor: PALETTE.ivory }}>
      {/* Live AI video masked inside massive SVG letterforms */}
      <svg
        viewBox="0 0 1920 1080"
        style={{
          position: 'absolute',
          inset: 0,
          width: '100%',
          height: '100%',
        }}
      >
        <defs>
          <mask id="letter-video-mask">
            <rect width="1920" height="1080" fill="black" />
            <g
              transform={`translate(960 540) scale(${maskScale}) translate(-960 -540)`}
            >
              <text
                x="960"
                y="565"
                textAnchor="middle"
                dominantBaseline="middle"
                fill="white"
                fontFamily={FONT_SANS}
                fontWeight={900}
                fontSize={310}
                letterSpacing="-10"
              >
                {word}
              </text>
            </g>
          </mask>
        </defs>
        <foreignObject
          width="1920"
          height="1080"
          mask="url(#letter-video-mask)"
        >
          <div style={{ width: 1920, height: 1080, background: PALETTE.tealDeep }}>
            <OffthreadVideo
              src={videoSrc}
              style={{ width: '100%', height: '100%', objectFit: 'cover' }}
            />
          </div>
        </foreignObject>
      </svg>

      {/* Minimalist subtitle below letter mask */}
      <div
        style={{
          position: 'absolute',
          bottom: 140,
          width: '100%',
          textAlign: 'center',
          opacity: subOpacity,
          fontFamily: FONT_SERIF,
          fontSize: 30,
          letterSpacing: '0.22em',
          color: PALETTE.muted,
        }}
      >
        {sub}
      </div>
    </AbsoluteFill>
  );
};

/* -------------------------------------------------------------------------- */
/* Act 2: Word-by-Word Whitespace Kinetic Typography (8–16s, 240 frames)      */
/* -------------------------------------------------------------------------- */
const WordBeatCanvas: React.FC<{
  words: string[];
  chineseSub: string;
  tag: string;
}> = ({ words, chineseSub, tag }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  return (
    <AbsoluteFill
      style={{
        backgroundColor: PALETTE.ivory,
        justifyContent: 'center',
        alignItems: 'center',
        padding: 120,
      }}
    >
      <div
        style={{
          position: 'absolute',
          top: 64,
          left: 80,
          fontFamily: FONT_MONO,
          fontSize: 20,
          color: PALETTE.muted,
          letterSpacing: '0.08em',
        }}
      >
        {tag}
      </div>

      <div style={{ display: 'flex', gap: 28, alignItems: 'baseline' }}>
        {words.map((word, idx) => {
          const delay = idx * 14;
          const progress = spring({
            frame: frame - delay,
            fps,
            config: { damping: 20, stiffness: 140 },
          });
          const translateY = interpolate(progress, [0, 1], [36, 0]);
          const opacity = interpolate(frame - delay, [0, 10], [0, 1], {
            extrapolateLeft: 'clamp',
            extrapolateRight: 'clamp',
          });
          return (
            <span
              key={word + idx}
              style={{
                display: 'inline-block',
                fontFamily: FONT_SANS,
                fontWeight: idx === words.length - 1 ? 700 : 400,
                fontSize: 108,
                letterSpacing: '-0.03em',
                color: PALETTE.ink,
                opacity,
                transform: `translateY(${translateY}px)`,
              }}
            >
              {word}
            </span>
          );
        })}
      </div>

      <div
        style={{
          marginTop: 40,
          fontFamily: FONT_SERIF,
          fontSize: 32,
          letterSpacing: '0.18em',
          color: PALETTE.muted,
          opacity: interpolate(frame, [24, 42], [0, 1], {
            extrapolateLeft: 'clamp',
            extrapolateRight: 'clamp',
          }),
        }}
      >
        {chineseSub}
      </div>
    </AbsoluteFill>
  );
};

/* -------------------------------------------------------------------------- */
/* Acts 3–5: AI Material Morph + Monospace Path HUD                           */
/* -------------------------------------------------------------------------- */
const MaterialMorphScene: React.FC<{
  videoSrc: string;
  pathLabel: string;
  actCode: string;
  captionEn: string;
  captionZh: string;
  durationInFrames: number;
}> = ({ videoSrc, pathLabel, actCode, captionEn, captionZh, durationInFrames }) => {
  const frame = useCurrentFrame();
  const morphPct = Math.round(
    interpolate(frame, [20, durationInFrames - 20], [0, 100], {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
    })
  );

  // Typewriter reveal for monospace path tag
  const visibleChars = Math.min(
    pathLabel.length,
    Math.floor(interpolate(frame, [6, 42], [0, pathLabel.length], { extrapolateRight: 'clamp' }))
  );
  const hudOpacity = interpolate(
    frame,
    [0, 15, durationInFrames - 15, durationInFrames],
    [0, 1, 1, 0],
    { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
  );

  return (
    <AbsoluteFill style={{ backgroundColor: PALETTE.tealDeep }}>
      <OffthreadVideo
        src={videoSrc}
        style={{ width: '100%', height: '100%', objectFit: 'cover' }}
      />

      {/* Subtle gradient scrim for HUD legibility */}
      <AbsoluteFill
        style={{
          background:
            'linear-gradient(180deg, rgba(11,34,40,0.45) 0%, rgba(11,34,40,0) 24%, rgba(11,34,40,0) 72%, rgba(11,34,40,0.58) 100%)',
        }}
      />

      {/* Top-Left Monospace Path Tag */}
      <div
        style={{
          position: 'absolute',
          top: 56,
          left: 72,
          opacity: hudOpacity,
          fontFamily: FONT_MONO,
          fontSize: 22,
          color: PALETTE.amberGold,
          display: 'flex',
          alignItems: 'center',
          gap: 16,
        }}
      >
        <span
          style={{
            width: 10,
            height: 10,
            borderRadius: '50%',
            backgroundColor: PALETTE.amberGold,
            display: 'inline-block',
          }}
        />
        <span>{pathLabel.slice(0, visibleChars)}</span>
      </div>

      {/* Top-Right Morph Progress Indicator */}
      <div
        style={{
          position: 'absolute',
          top: 56,
          right: 72,
          opacity: hudOpacity * 0.85,
          fontFamily: FONT_MONO,
          fontSize: 20,
          color: PALETTE.white,
          letterSpacing: '0.06em',
        }}
      >
        ANCHOR_LOCK · {String(morphPct).padStart(3, '0')}%
      </div>

      {/* Bottom-Left Act Tag + Editorial Caption */}
      <div
        style={{
          position: 'absolute',
          bottom: 64,
          left: 72,
          opacity: hudOpacity,
        }}
      >
        <div
          style={{
            fontFamily: FONT_MONO,
            fontSize: 18,
            color: 'rgba(240, 198, 116, 0.85)',
            letterSpacing: '0.1em',
            marginBottom: 12,
          }}
        >
          {actCode}
        </div>
        <div
          style={{
            fontFamily: FONT_SANS,
            fontSize: 44,
            fontWeight: 500,
            color: PALETTE.white,
            letterSpacing: '-0.02em',
          }}
        >
          {captionEn}{' '}
          <span
            style={{
              fontFamily: FONT_SERIF,
              fontSize: 30,
              fontWeight: 400,
              color: 'rgba(255,255,255,0.78)',
              marginLeft: 14,
            }}
          >
            {captionZh}
          </span>
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* -------------------------------------------------------------------------- */
/* Act 6: Return to Cup -> Ending Capsule Video Window (46–55s, 270 frames)   */
/* -------------------------------------------------------------------------- */
const CapsuleOutro: React.FC<{
  videoSrc: string;
  headline: string;
  brandName: string;
}> = ({ videoSrc, headline, brandName }) => {
  const frame = useCurrentFrame();

  // Frames 0–95: full-bleed return to cup; Frames 95–155: morph to capsule window
  const collapse = interpolate(frame, [95, 155], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.inOut(Easing.cubic),
  });

  const width = interpolate(collapse, [0, 1], [1920, 820]);
  const height = interpolate(collapse, [0, 1], [1080, 260]);
  const borderRadius = interpolate(collapse, [0, 1], [0, 130]);

  const textOpacity = interpolate(frame, [145, 178], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const textShift = interpolate(frame, [145, 178], [20, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <AbsoluteFill
      style={{
        backgroundColor: PALETTE.ivory,
        justifyContent: 'center',
        alignItems: 'center',
      }}
    >
      {/* Headline above capsule */}
      <div
        style={{
          position: 'absolute',
          top: 235,
          opacity: textOpacity,
          transform: `translateY(${textShift}px)`,
          fontFamily: FONT_SANS,
          fontSize: 72,
          fontWeight: 500,
          letterSpacing: '-0.03em',
          color: PALETTE.ink,
        }}
      >
        {headline}
      </div>

      {/* Animated Capsule / Pill Video Window */}
      <div
        style={{
          width,
          height,
          borderRadius,
          overflow: 'hidden',
          boxShadow:
            collapse > 0.2
              ? `0 24px 64px rgba(11, 34, 40, ${0.18 * collapse})`
              : 'none',
        }}
      >
        <OffthreadVideo
          src={videoSrc}
          style={{ width: '100%', height: '100%', objectFit: 'cover' }}
        />
      </div>

      {/* Brand signature + closing monospace path below capsule */}
      <div
        style={{
          position: 'absolute',
          bottom: 205,
          textAlign: 'center',
          opacity: textOpacity,
          transform: `translateY(${-textShift * 0.5}px)`,
        }}
      >
        <div
          style={{
            fontFamily: FONT_SERIF,
            fontSize: 32,
            letterSpacing: '0.26em',
            color: PALETTE.ink,
            marginBottom: 14,
          }}
        >
          {brandName}
        </div>
        <div
          style={{
            fontFamily: FONT_MONO,
            fontSize: 18,
            color: PALETTE.muted,
            letterSpacing: '0.08em',
          }}
        >
          ./05_return/horizon_in_cup.end
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* -------------------------------------------------------------------------- */
/* Main Composition (55s = 1650 frames @ 30fps)                               */
/* -------------------------------------------------------------------------- */
export const QingzhanFusionPromo: React.FC<PromoProps> = (props) => {
  return (
    <AbsoluteFill style={{ backgroundColor: PALETTE.ivory }}>
      {props.bgmSrc ? <Audio src={props.bgmSrc} volume={0.9} /> : null}

      {/* Act 1: 0–8s (0–240) */}
      <Sequence from={0} durationInFrames={240}>
        <LetterMaskIntro
          word={props.openingWord}
          sub={props.brandSub}
          videoSrc={props.rippleClipSrc}
        />
      </Sequence>

      {/* Act 2a: 8–10.5s (240–315) */}
      <Sequence from={240} durationInFrames={75}>
        <WordBeatCanvas
          words={['One', 'drop.']}
          chineseSub="一滴茶，荡开微光"
          tag="./00_init/drop.raw"
        />
      </Sequence>

      {/* Act 2b: 10.5–13.5s (315–405) — Macro drop flash */}
      <Sequence from={315} durationInFrames={90}>
        <AbsoluteFill style={{ backgroundColor: PALETTE.tealDeep }}>
          <OffthreadVideo
            src={props.rippleClipSrc}
            style={{ width: '100%', height: '100%', objectFit: 'cover' }}
          />
        </AbsoluteFill>
      </Sequence>

      {/* Act 2c: 13.5–16s (405–480) */}
      <Sequence from={405} durationInFrames={75}>
        <WordBeatCanvas
          words={['Every', 'horizon.']}
          chineseSub="顺着弧度，长出山河"
          tag="./01_scale/horizon.init"
        />
      </Sequence>

      {/* Act 3: 16–26s (480–780) */}
      <Sequence from={480} durationInFrames={300}>
        <MaterialMorphScene
          videoSrc={props.terraceMorphSrc}
          pathLabel="./01_ripple/arc_anchor.morph"
          actCode="[ ACT 02 · RIPPLE -> TERRACE ]"
          captionEn="From water to earth."
          captionZh="涟漪长成梯田"
          durationInFrames={300}
        />
      </Sequence>

      {/* Act 4: 26–36s (780–1080) */}
      <Sequence from={780} durationInFrames={300}>
        <MaterialMorphScene
          videoSrc={props.silkMorphSrc}
          pathLabel="./02_terrace/s_curve_to_silk.weave"
          actCode="[ ACT 03 · TERRACE -> EMBROIDERY ]"
          captionEn="Woven in light."
          captionZh="田埂抽成金线"
          durationInFrames={300}
        />
      </Sequence>

      {/* Act 5: 36–46s (1080–1380) */}
      <Sequence from={1080} durationInFrames={300}>
        <MaterialMorphScene
          videoSrc={props.ridgeMorphSrc}
          pathLabel="./03_silk/ridge_to_monolith.build"
          actCode="[ ACT 04 · GOLD THREAD -> GREAT RIDGE ]"
          captionEn="Built to endure."
          captionZh="金线沿山脊筑城"
          durationInFrames={300}
        />
      </Sequence>

      {/* Act 6: 46–55s (1380–1650) */}
      <Sequence from={1380} durationInFrames={270}>
        <CapsuleOutro
          videoSrc={props.returnClipSrc}
          headline={props.outroHeadline}
          brandName={props.brandName}
        />
      </Sequence>
    </AbsoluteFill>
  );
};

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="QingzhanFusionPromo"
      component={QingzhanFusionPromo}
      durationInFrames={1650}
      fps={30}
      width={1920}
      height={1080}
      defaultProps={defaultPromoProps}
    />
  );
};