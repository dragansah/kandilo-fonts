import { PAIRING } from '@/content/shared';
import type { Dict } from '@/content/types';
import { RELEASE, RELEASE_URL, SOURCE_URL } from '@/lib/site';
import { PageTransition } from './PageTransition';
import { rich } from './rich';
import { ScrollReveal } from './ScrollReveal';
import { TypeTester } from './TypeTester';

// The whole site is this one page, in Macedonian at / and in English at /en/.
// Every specimen carries its own lang attribute, so the Macedonian forms show on both.
// Macedonian only: no other language is named or shown (Dragan, 18 Dec 2026).

// The same Macedonian text in roman and in italic; the labels are the tester's.
const STYLES = [
  { key: 'upright', italic: false },
  { key: 'italic', italic: true },
] as const;

const WEIGHTS = [
  { name: 'ExtraLight', value: 200 },
  { name: 'Light', value: 300 },
  { name: 'Regular', value: 400 },
  { name: 'Semibold', value: 600 },
  { name: 'Bold', value: 700 },
  { name: 'Black', value: 900 },
];

// The named weights of Kandilo Sans, as Source Sans 3 has them.
const SANS_WEIGHTS = [
  { name: 'ExtraLight', value: 200 },
  { name: 'Light', value: 300 },
  { name: 'Regular', value: 400 },
  { name: 'Medium', value: 500 },
  { name: 'Semibold', value: 600 },
  { name: 'Bold', value: 700 },
  { name: 'Black', value: 900 },
];

// The named optical sizes of Source Serif 4, which Kandilo keeps.
const OPTICAL = [
  { name: 'Caption', value: 8 },
  { name: 'SmText', value: 16 },
  { name: 'Text', value: 20 },
  { name: 'Subhead', value: 32 },
  { name: 'Display', value: 60 },
];

const megabytes = (bytes: number, lang: Dict['lang']) =>
  `${(bytes / 1e6).toFixed(1).replace('.', lang === 'mk' ? ',' : '.')} MB`;

export function Site({ t }: { t: Dict }) {
  return (
    <>
      <a className="skip" href="#main">
        {t.skip}
      </a>
      <Header t={t} />
      <main id="main">
        <Hero t={t} />
        <Forms t={t} />
        <Try t={t} />
        <Family t={t} />
        <Sans t={t} />
        <Use t={t} />
        <Name t={t} />
        <Download t={t} />
      </main>
      <Footer t={t} />
      <ScrollReveal />
      <PageTransition />
    </>
  );
}

function Header({ t }: { t: Dict }) {
  return (
    <header className="site-header">
      <div className="wrap site-header__bar">
        <a className="brand" href="#top">
          <img src="/mark.svg" alt="" width={16} height={20} />
          <span lang={t.lang}>{t.brand}</span>
        </a>
        <nav className="nav" aria-label={t.nav.label}>
          <a href="#forms">{t.nav.forms}</a>
          <a href="#try">{t.nav.try}</a>
          <a href="#family">{t.nav.family}</a>
          <a href="#sans">{t.nav.sans}</a>
          <a href="#use">{t.nav.use}</a>
        </nav>
        <div className="site-header__end">
          <a className="btn btn--small btn--flame" href="#download">
            {t.nav.download}
          </a>
          <a className="lang-switch" href={t.switchLang.href} hrefLang={t.switchLang.lang} lang={t.switchLang.lang} title={t.switchLang.name}>
            {t.switchLang.label}
          </a>
        </div>
      </div>
    </header>
  );
}

function Hero({ t }: { t: Dict }) {
  return (
    <section className="hero" id="top">
      <div className="hero__glow" aria-hidden="true" />
      <div className="wrap hero__inner">
        <p className="eyebrow">
          {t.hero.kicker} · <span className="num">{RELEASE.version}</span>
        </p>
        <h1 className="wordmark" lang="mk">
          кандило
        </h1>
        <p className="hero__lead">{rich(t.hero.lead)}</p>
        <div className="hero__actions">
          <a className="btn btn--flame" href="#download">
            {t.hero.download}
          </a>
          <a className="btn btn--ghost" href="#try">
            {t.hero.try}
          </a>
        </div>
        <ul className="hero__facts">
          {t.hero.facts.map((fact) => (
            <li key={fact}>{fact}</li>
          ))}
        </ul>
      </div>
    </section>
  );
}

function Head({ eyebrow, title, intro }: { eyebrow: string; title: string; intro?: string[] }) {
  return (
    <div className="head">
      <p className="eyebrow">{eyebrow}</p>
      <h2>{title}</h2>
      {intro?.map((p) => (
        <p className="intro" key={p}>
          {rich(p)}
        </p>
      ))}
    </div>
  );
}

function Forms({ t }: { t: Dict }) {
  const f = t.forms;
  return (
    <section className="section section--paper" id="forms">
      <div className="wrap">
        <Head eyebrow={f.eyebrow} title={f.title} intro={f.intro} />
        <div className="compare rows">
          {STYLES.map((s) => (
            <div className={`compare__row ${s.italic ? 'is-italic' : 'is-upright'}`} key={s.key}>
              <p className="compare__label">{t.tester[s.key]}</p>
              <p className="compare__letters" lang="mk">
                {f.letters}
              </p>
              <p className="compare__words" lang="mk">
                {f.words}
              </p>
            </div>
          ))}
        </div>
        <div className="cards grid">
          {f.cards.map((c) => (
            <article className="glyph-card" key={c.glyph}>
              <div className="glyph-card__pair">
                <span className="glyph-card__mk" lang="mk">
                  {c.glyph}
                </span>
                <span className="glyph-card__upright">
                  <span lang="mk">{c.glyph}</span>
                  <small>{t.tester.upright}</small>
                </span>
              </div>
              <p>{rich(c.text)}</p>
            </article>
          ))}
        </div>
      </div>
    </section>
  );
}

function Try({ t }: { t: Dict }) {
  return (
    <section className="section section--parchment" id="try">
      <div className="wrap">
        <Head eyebrow={t.tester.eyebrow} title={t.tester.title} intro={[t.tester.intro]} />
        <TypeTester t={t.tester} />
      </div>
    </section>
  );
}

function Family({ t }: { t: Dict }) {
  const f = t.family;
  return (
    <section className="section section--paper" id="family">
      <div className="wrap">
        <Head eyebrow={f.eyebrow} title={f.title} intro={[f.intro]} />
        <div className="specimen rows">
          {WEIGHTS.map((w) => (
            <div className="specimen__row" key={w.value}>
              <p className="row-label">
                {w.name} <span className="num">{w.value}</span>
              </p>
              <p className="weights__sample" lang="mk" style={{ fontWeight: w.value }}>
                {f.weightSample} <i>{f.weightSample}</i>
              </p>
            </div>
          ))}
        </div>

        <div className="subhead">
          <h3>{f.opszTitle}</h3>
          <p className="intro">{f.opszIntro}</p>
        </div>
        <div className="specimen rows">
          {OPTICAL.map((o) => (
            <div className="specimen__row" key={o.value}>
              <p className="row-label">
                {o.name} <span className="num">{o.value}</span>
              </p>
              <p className="optical__sample" lang="mk" style={{ fontVariationSettings: `"opsz" ${o.value}` }}>
                {f.opszSample}
              </p>
            </div>
          ))}
        </div>

        <div className="subhead">
          <h3>{f.charsetTitle}</h3>
        </div>
        <dl className="charset rows">
          {f.charset.map((row, i) => (
            <div className="charset__row" key={i}>
              <dt className="row-label">{row.label}</dt>
              <dd
                lang={row.lang}
                className={[row.italic && 'is-italic', row.figures && `is-${row.figures}`].filter(Boolean).join(' ') || undefined}
              >
                {row.text}
              </dd>
            </div>
          ))}
        </dl>
      </div>
    </section>
  );
}

// Kandilo Sans: the same Macedonian italic in the sans-serif, its weights, and a heading over text in Kandilo.
function Sans({ t }: { t: Dict }) {
  const s = t.sans;
  return (
    <section className="section section--parchment sans-section" id="sans">
      <div className="wrap">
        <Head eyebrow={s.eyebrow} title={s.title} intro={s.intro} />
        <div className="compare rows is-sans">
          {STYLES.map((st) => (
            <div className={`compare__row ${st.italic ? 'is-italic' : 'is-upright'}`} key={st.key}>
              <p className="compare__label">{t.tester[st.key]}</p>
              <p className="compare__letters" lang="mk">
                {t.forms.letters}
              </p>
              <p className="compare__words" lang="mk">
                {t.forms.words}
              </p>
            </div>
          ))}
        </div>

        <div className="subhead">
          <h3>{s.weightsTitle}</h3>
        </div>
        <div className="specimen rows is-sans">
          {SANS_WEIGHTS.map((w) => (
            <div className="specimen__row" key={w.value}>
              <p className="row-label">
                {w.name} <span className="num">{w.value}</span>
              </p>
              <p className="weights__sample" lang="mk" style={{ fontWeight: w.value }}>
                {t.family.weightSample} <i>{t.family.weightSample}</i>
              </p>
            </div>
          ))}
        </div>

        <div className="subhead">
          <h3>{s.pairTitle}</h3>
          <p className="intro">{s.pairIntro}</p>
        </div>
        <div className="pairing" lang="mk">
          <p className="pairing__heading">{PAIRING.heading}</p>
          <p className="pairing__dek">{PAIRING.dek}</p>
          <p className="pairing__text">{PAIRING.text}</p>
        </div>
      </div>
    </section>
  );
}

function Use({ t }: { t: Dict }) {
  return (
    <section className="section section--ink" id="use">
      <div className="wrap">
        <Head eyebrow={t.use.eyebrow} title={t.use.title} />
        <div className="use grid">
          {t.use.items.map((item) => (
            <article className="use-card" key={item.title}>
              <h3>{item.title}</h3>
              {item.text.map((p) => (
                <p key={p}>{rich(p)}</p>
              ))}
              {item.code && (
                <pre className="code" lang="en">
                  <code>{item.code}</code>
                </pre>
              )}
            </article>
          ))}
        </div>
      </div>
    </section>
  );
}

function Name({ t }: { t: Dict }) {
  return (
    <section className="section section--paper" id="name">
      <div className="wrap name">
        <div className="name__lamp" aria-hidden="true">
          <img src="/mark.svg" alt="" width={112} height={140} />
        </div>
        <div>
          <Head eyebrow={t.name.eyebrow} title={t.name.title} />
          <p className="name__definition">{rich(t.name.definition)}</p>
        </div>
      </div>
    </section>
  );
}

function Download({ t }: { t: Dict }) {
  const d = t.download;
  return (
    <section className="section section--ink download" id="download">
      <div className="download__glow" aria-hidden="true" />
      <div className="wrap">
        <div className="download__card">
          <p className="eyebrow">{d.eyebrow}</p>
          <h2>{d.title}</h2>
          {d.text.map((p) => (
            <p className="body" key={p}>
              {p}
            </p>
          ))}
          <a className="btn btn--flame btn--big" href={RELEASE.zip} download>
            <span>{d.button.replace('{version}', RELEASE.version)}</span>
            <small>ZIP · {megabytes(RELEASE.zipBytes, t.lang)}</small>
          </a>
          <p className="download__note">{d.safe}</p>
          <div className="download__cols">
            <div>
              <h3>{d.contentsTitle}</h3>
              <ul>
                {d.contents.map((c) => (
                  <li key={c}>{c}</li>
                ))}
              </ul>
              <ul>
                <li>
                  <a className="text-link" href={RELEASE.ofl}>
                    {d.license}
                  </a>
                </li>
                <li>
                  <a className="text-link" href={SOURCE_URL}>
                    {d.source}
                  </a>
                </li>
              </ul>
            </div>
            <div>
              <h3>{d.creditsTitle}</h3>
              <ul>
                <li>
                  {t.author.credit}: <AuthorLink t={t} />, 2026.
                </li>
                {d.credits.map((c) => (
                  <li key={c}>{c}</li>
                ))}
              </ul>
              <p className="trademark">
                {d.trademark}
              </p>
            </div>
          </div>
          <DownloadCheck t={t} />
        </div>
      </div>
    </section>
  );
}

// The zip's SHA-256, the one GitHub also shows, and once the release is signed its signature, with
// the commands that check them.
function DownloadCheck({ t }: { t: Dict }) {
  const c = t.download.check;
  const file = RELEASE.zip.split('/').pop() ?? '';
  const [before, after] = c.github.split('{link}');
  const width = `certutil -hashfile ${file} SHA256`.length + 3;
  const sumCommands = [
    [`shasum -a 256 ${file}`, 'Mac'],
    [`sha256sum ${file}`, 'Linux'],
    [`certutil -hashfile ${file} SHA256`, 'Windows'],
  ]
    .map(([command, system]) => `${command.padEnd(width)}# ${system}`)
    .join('\n');
  const sig = RELEASE.signature;
  return (
    <div className="download__check">
      <h3>{c.title}</h3>
      <p>{c.sum.replace('{file}', file)}</p>
      {/* the break opportunity splits the hash into even halves when it doesn't fit on one line */}
      <p className="hash" lang="en">
        <code>
          {RELEASE.zipSha256.slice(0, 32)}
          <wbr />
          {RELEASE.zipSha256.slice(32)}
        </code>
      </p>
      <p>
        {before}
        <a className="text-link" href={RELEASE_URL}>
          {c.githubLink.replace('{version}', RELEASE.version)}
        </a>
        {after}
      </p>
      {sig && (
        <>
          <p>{c.signed.replace('{author}', t.author.name)}</p>
          <p className="hash" lang="en">
            <code>{sig.fingerprint}</code>
          </p>
          <p className="download__links">
            <a className="text-link" href={sig.zip}>
              {c.signature}
            </a>
            <a className="text-link" href={sig.key}>
              {c.key}
            </a>
          </p>
        </>
      )}
      <details className="download__how">
        <summary>{c.how}</summary>
        <p>{c.howSum}</p>
        <pre className="code" lang="en">
          <code>{sumCommands}</code>
        </pre>
        {sig && (
          <>
            <p>{c.howSig}</p>
            <pre className="code" lang="en">
              <code>{`gpg --import ${sig.key.split('/').pop()}\ngpg --verify ${file}.asc ${file}`}</code>
            </pre>
          </>
        )}
      </details>
    </div>
  );
}

function Footer({ t }: { t: Dict }) {
  return (
    <footer className="site-footer">
      <div className="wrap site-footer__bar">
        <a className="brand" href="#top">
          <img src="/mark.svg" alt="" width={14} height={18} />
          <span lang={t.lang}>{t.brand}</span>
        </a>
        <p>{t.footer.setIn}</p>
        <p>
          {t.footer.version} <span className="num">{RELEASE.version}</span> · {t.footer.license}
        </p>
        <a href={SOURCE_URL}>GitHub</a>
        <p>
          © 2026 <AuthorLink t={t} />
        </p>
        <a href={t.switchLang.href} hrefLang={t.switchLang.lang} lang={t.switchLang.lang}>
          {t.switchLang.name}
        </a>
      </div>
    </footer>
  );
}

// The author's name, linked to his LinkedIn profile.
function AuthorLink({ t }: { t: Dict }) {
  return (
    <a className="author-link" href={RELEASE.authorUrl} rel="author" title={t.author.profile}>
      {t.author.name}
    </a>
  );
}
