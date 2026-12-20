'use client';

import { useState, type CSSProperties } from 'react';
import type { Dict } from '@/content/types';

// Live Macedonian text in Kandilo or Kandilo Sans: size, weight, optical size (Kandilo only), roman or italic.

const clampOpsz = (px: number) => Math.round(Math.min(60, Math.max(8, px)));

export function TypeTester({ t }: { t: Dict['tester'] }) {
  const [sans, setSans] = useState(false);
  const [size, setSize] = useState(56);
  const [weight, setWeight] = useState(400);
  const [autoOpsz, setAutoOpsz] = useState(true);
  const [opsz, setOpsz] = useState(20);
  const [italic, setItalic] = useState(true);
  const [round, setRound] = useState(0); // a new key puts the sample text back

  const style: CSSProperties = {
    fontFamily: sans ? 'var(--sans)' : undefined,
    fontSize: `${size}px`,
    fontWeight: weight,
    fontStyle: italic ? 'italic' : 'normal',
    fontOpticalSizing: autoOpsz ? 'auto' : 'none',
    fontVariationSettings: autoOpsz || sans ? 'normal' : `"opsz" ${opsz}`,
  };

  return (
    <div className="tester">
      <div className="tester__controls">
        <div className="ctl ctl--family">
          <span className="ctl__label">{t.family}</span>
          <div className="seg" role="group" aria-label={t.family}>
            <button type="button" aria-pressed={!sans} onClick={() => setSans(false)}>
              {t.serifName}
            </button>
            <button type="button" aria-pressed={sans} onClick={() => setSans(true)} className="seg__sans">
              {t.sansName}
            </button>
          </div>
        </div>

        <label className="ctl">
          <span className="ctl__label">
            {t.size} <output className="num">{size} px</output>
          </span>
          <input type="range" min={12} max={160} value={size} onChange={(e) => setSize(Number(e.target.value))} />
        </label>

        <label className="ctl">
          <span className="ctl__label">
            {t.weight} <output className="num">{weight}</output>
          </span>
          <input type="range" min={200} max={900} value={weight} onChange={(e) => setWeight(Number(e.target.value))} />
        </label>

        {/* Kandilo Sans has no optical size, so the control rests while it is chosen. */}
        <div className={sans ? 'ctl is-off' : 'ctl'}>
          <span className="ctl__label">
            {t.opsz}{' '}
            {!sans && <output className="num">{autoOpsz ? clampOpsz(size) : opsz}</output>}
          </span>
          <div className="ctl__row">
            <input
              type="range"
              min={8}
              max={60}
              value={autoOpsz ? clampOpsz(size) : opsz}
              disabled={autoOpsz || sans}
              aria-label={t.opsz}
              onChange={(e) => setOpsz(Number(e.target.value))}
            />
            <label className="check">
              <input
                type="checkbox"
                checked={autoOpsz}
                disabled={sans}
                onChange={(e) => {
                  setAutoOpsz(e.target.checked);
                  if (!e.target.checked) setOpsz(clampOpsz(size));
                }}
              />
              {t.auto}
            </label>
          </div>
        </div>

        <div className="ctl">
          <span className="ctl__label">{t.style}</span>
          <div className="seg" role="group" aria-label={t.style}>
            <button type="button" aria-pressed={!italic} onClick={() => setItalic(false)}>
              {t.upright}
            </button>
            <button type="button" aria-pressed={italic} onClick={() => setItalic(true)} className="seg__italic">
              {t.italic}
            </button>
          </div>
        </div>

      </div>

      <div
        key={round}
        className="tester__text"
        lang="mk"
        style={style}
        contentEditable
        suppressContentEditableWarning
        spellCheck={false}
        role="textbox"
        aria-multiline="true"
        aria-label={t.area}
      >
        {t.sample}
      </div>

      <div className="tester__foot">
        <button type="button" className="text-button" onClick={() => setRound(round + 1)}>
          {t.reset}
        </button>
      </div>
    </div>
  );
}
