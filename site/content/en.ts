import { charset, WEB_SNIPPET } from './shared';
import type { Dict } from './types';

export const en: Dict = {
  lang: 'en',
  brand: 'Kandilo',
  meta: {
    title: 'Kandilo · serif and sans-serif typefaces with a Macedonian italic',
    description:
      'A free serif typeface with a true Macedonian italic, and its sans-serif companion, Kandilo Sans: г, д, п, т and ѓ take the shapes taught in Macedonian schools. Weights 200 to 900, and optical sizes 8 to 60 in Kandilo.',
    ogAlt: 'Kandilo, serif and sans-serif typefaces with a Macedonian italic',
  },
  skip: 'Skip to content',
  nav: { label: 'Main menu', forms: 'The italic', try: 'Try it', family: 'The family', sans: 'Kandilo Sans', use: 'Using it', download: 'Download' },
  switchLang: { href: '/', label: 'МК', name: 'Македонски', lang: 'mk' },
  hero: {
    kicker: 'Serif and sans-serif typefaces',
    lead: 'A free serif typeface with a true Macedonian italic, and its sans-serif companion, Kandilo Sans. The letters _г, д, п, т_ and _ѓ_ take the shapes Macedonian schools teach.',
    download: 'Download',
    try: 'Try it',
    facts: ['Macedonian alphabet', 'Serif and sans-serif', 'Weights 200 to 900', 'SIL Open Font License'],
  },
  forms: {
    eyebrow: 'The italic',
    title: 'The Macedonian italic',
    intro: [
      'In the Macedonian italic, _п_ is an и with a bar above and _т_ is a ш with a bar.',
      'Kandilo switches these shapes on in any text tagged as Macedonian. The two rows below are the same text, in roman and in italic.',
    ],
    letters: 'б г д п т ѓ ш',
    words: 'патот, градот, дете, меѓу, потпис',
    cards: [
      { glyph: 'г', text: 'Gets a bar above.' },
      { glyph: 'д', text: 'The tail goes down, below the line.' },
      { glyph: 'п', text: 'Written as и with a bar above.' },
      { glyph: 'т', text: 'Written as ш with a bar above.' },
      { glyph: 'ѓ', text: 'Drawn as a letter of its own: _г_ with a mark above. Copied out of a PDF, it stays ѓ.' },
      { glyph: 'б', text: 'Stays the ordinary б in italic too.' },
    ],
  },
  tester: {
    eyebrow: 'Try it',
    title: 'Type in Kandilo',
    intro: 'Click into the text and type. Switch between roman and italic and watch _г, д, п_ and _т_ change.',
    sample: 'Меѓу градовите и селата, патот води до манастирот. Пред иконата тивко гори кандилото.',
    size: 'Size',
    weight: 'Weight',
    opsz: 'Optical size',
    auto: 'automatic',
    style: 'Style',
    upright: 'Roman',
    italic: 'Italic',
    family: 'Family',
    serifName: 'Kandilo',
    sansName: 'Kandilo Sans',
    reset: 'Reset the text',
    area: 'Text to try',
  },
  family: {
    eyebrow: 'The family',
    title: 'Every weight, every size',
    intro:
      'Kandilo is a variable font: the weight runs from 200 to 900 without steps. App menus also list the six named weights.',
    weightSample: 'Кандило',
    opszTitle: 'Optical sizes',
    opszIntro:
      'Small text gets sturdier strokes and more room, headings more contrast. On the web this happens by itself, following the size of the type. The rows below share one size, to show the difference.',
    opszSample: 'Пред иконата гори кандило.',
    charsetTitle: 'Characters',
    charset: charset({
      alphabet: 'Alphabet',
      italic: 'Italic',
      figures: 'Figures',
      oldstyle: 'Oldstyle figures',
      punctuation: 'Punctuation',
    }),
  },
  sans: {
    eyebrow: 'Kandilo Sans',
    title: 'The sans-serif companion',
    intro: [
      "Kandilo Sans is made from Adobe's Source Sans 3, the sans-serif partner of Source Serif 4. It has the same Macedonian italic as Kandilo: _г, д, п, т_ and _ѓ_ take their Macedonian shapes, and б stays the ordinary б.",
      'Use it for headings, menus and signs, and Kandilo for the text. Weights run from 200 to 900.',
    ],
    weightsTitle: 'Weights',
    pairTitle: 'Headings and text',
    pairIntro: 'The heading is in Kandilo Sans, the text in Kandilo.',
  },
  use: {
    eyebrow: 'Using it',
    title: 'Macedonian forms in every app',
    items: [
      {
        title: 'Web',
        text: [
          'Tag the page as Macedonian with lang="mk". Browsers switch to the Macedonian forms by themselves. The web fonts are in the package.',
        ],
        code: WEB_SNIPPET,
      },
      {
        title: 'InDesign, Figma, Word',
        text: [
          'These apps cannot tag text as Macedonian. Install the Kandilo MK and Kandilo Sans MK editions: their Macedonian forms are the default.',
          'In regular Kandilo, stylistic set 4 switches on the same forms, and in Kandilo Sans stylistic set 11.',
        ],
      },
      {
        title: 'LibreOffice',
        text: ['Set the text language to Macedonian. LibreOffice then switches to the Macedonian forms by itself.'],
      },
    ],
  },
  name: {
    eyebrow: 'The name',
    title: 'Why Kandilo',
    definition:
      'A kandilo (кандило) is a small oil lamp with a floating wick. It burns before the icon at home, in church and on graves.',
  },
  download: {
    eyebrow: 'Download',
    title: 'Free for everyone',
    text: [
      'The package also holds Kandilo Sans, the sans-serif companion to Kandilo, for headings, with the same Macedonian italic.',
      'Both are licensed under the SIL Open Font License 1.1. Use them in print, on the web and in apps, including commercial work. Embed them and modify them. Modified versions stay under the same licence.',
    ],
    button: 'Download Kandilo {version}',
    safe: 'The package holds only fonts and text files, no programs.',
    contentsTitle: 'In the package',
    contents: [
      'Kandilo and Kandilo Sans, roman and italic: variable TTF',
      'Kandilo MK and Kandilo Sans MK, for InDesign, Figma and Word',
      'Web fonts, WOFF2',
      'fontconfig rules, for Linux',
      'The licence, OFL.txt',
    ],
    license: 'Read the licence',
    source: 'Source code on GitHub',
    creditsTitle: 'Credits',
    credits: ['Source Serif 4: Frank Grießhammer for Adobe, 2014 to 2023.', 'Source Sans 3: Paul D. Hunt for Adobe, 2010 to 2024.'],
    trademark: 'Source is a trademark of Adobe in the United States and/or other countries.',
    check: {
      title: 'Check the download',
      sum: 'Checksum (SHA-256) of {file}:',
      github: 'GitHub shows the same checksum on {link}.',
      githubLink: 'the release page for {version}',
      signed: "The package is signed with {author}'s key. Key fingerprint:",
      signature: 'Signature',
      key: 'Public key',
      how: 'How to check',
      howSum: 'Compute the checksum of the downloaded file and compare it with the one above:',
      howSig: 'Check the signature, with the signature and the public key in the same folder:',
    },
  },
  author: { name: 'Dragan Shahpaski', credit: 'Author', profile: 'LinkedIn profile' },
  footer: { setIn: 'Set in Kandilo.', version: 'Version', license: 'SIL Open Font License 1.1' },
};
