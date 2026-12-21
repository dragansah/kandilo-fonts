// The shape of the site's copy. content/mk.ts and content/en.ts fill it in.
// In any text, _г_ marks letters to set in the Macedonian italic (see components/rich.tsx).
// Macedonian only: the site names and shows no other language (Dragan, 18 Dec 2026).

export type Lang = 'mk' | 'en';

export type Card = { glyph: string; text: string };
export type CharsetRow = { label: string; text: string; lang?: string; italic?: boolean; figures?: 'lining' | 'oldstyle' };
export type UseItem = { title: string; text: string[]; code?: string };

export type Dict = {
  lang: Lang;
  brand: string;
  meta: { title: string; description: string; ogAlt: string };
  skip: string;
  nav: { label: string; forms: string; try: string; family: string; sans: string; use: string; download: string };
  switchLang: { href: string; label: string; name: string; lang: Lang };
  hero: { kicker: string; lead: string; download: string; try: string; facts: string[] };
  forms: { eyebrow: string; title: string; intro: string[]; letters: string; words: string; cards: Card[] };
  tester: {
    eyebrow: string;
    title: string;
    intro: string;
    sample: string;
    size: string;
    weight: string;
    opsz: string;
    auto: string;
    style: string;
    upright: string;
    italic: string;
    family: string;
    serifName: string;
    sansName: string;
    reset: string;
    area: string;
  };
  family: {
    eyebrow: string;
    title: string;
    intro: string;
    weightSample: string;
    opszTitle: string;
    opszIntro: string;
    opszSample: string;
    charsetTitle: string;
    charset: CharsetRow[];
  };
  sans: { eyebrow: string; title: string; intro: string[]; weightsTitle: string; pairTitle: string; pairIntro: string };
  use: { eyebrow: string; title: string; items: UseItem[] };
  name: { eyebrow: string; title: string; definition: string };
  download: {
    eyebrow: string;
    title: string;
    text: string[];
    button: string;
    // under the button: what the zip holds
    safe: string;
    contentsTitle: string;
    contents: string[];
    license: string;
    source: string;
    creditsTitle: string;
    credits: string[];
    trademark: string;
    // the zip's SHA-256 and signature; {file}, {link}, {version} and {author} are filled in
    check: {
      title: string;
      sum: string;
      github: string;
      githubLink: string;
      signed: string;
      signature: string;
      key: string;
      how: string;
      howSum: string;
      howSig: string;
    };
  };
  // credit and profile frame the author's name; the name links to the LinkedIn address in font.toml
  author: { name: string; credit: string; profile: string };
  footer: { setIn: string; version: string; license: string };
};
