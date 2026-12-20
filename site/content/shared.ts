import type { CharsetRow } from './types';

// Text that is the same in both languages: the specimen alphabets and the web snippet.

export const ALPHABET_UPPER = 'А Б В Г Д Ѓ Е Ж З Ѕ И Ј К Л Љ М Н Њ О П Р С Т Ќ У Ф Х Ц Ч Џ Ш';
export const ALPHABET_LOWER = 'а б в г д ѓ е ж з ѕ и ј к л љ м н њ о п р с т ќ у ф х ц ч џ ш';

export const charset = (labels: {
  alphabet: string;
  italic: string;
  figures: string;
  oldstyle: string;
  punctuation: string;
}): CharsetRow[] => [
  { label: labels.alphabet, text: ALPHABET_UPPER, lang: 'mk' },
  { label: '', text: ALPHABET_LOWER, lang: 'mk' },
  { label: labels.italic, text: ALPHABET_LOWER, lang: 'mk', italic: true },
  { label: labels.figures, text: '0 1 2 3 4 5 6 7 8 9', figures: 'lining' },
  { label: labels.oldstyle, text: '0 1 2 3 4 5 6 7 8 9', figures: 'oldstyle' },
  { label: labels.punctuation, text: '„ “ ‚ ‘ « » ‹ › ( ) [ ] ! ? … – § № € & *', lang: 'mk' },
];

// The heading-and-text specimen for Kandilo Sans: the heading and its line in Kandilo Sans, the text in Kandilo.
export const PAIRING = {
  heading: 'Патот до манастирот',
  dek: 'Меѓу градовите и селата, патот води до манастирот.',
  text: 'Пред иконата тивко гори кандилото. Монахот ја отвора старата книга и чита на глас, полека, ред по ред.',
};

export const WEB_SNIPPET = `<html lang="mk">

@font-face {
  font-family: "Kandilo";
  src: url("Kandilo%5Bopsz,wght%5D.woff2") format("woff2");
  font-weight: 200 900;
}
@font-face {
  font-family: "Kandilo";
  src: url("Kandilo-Italic%5Bopsz,wght%5D.woff2") format("woff2");
  font-weight: 200 900;
  font-style: italic;
}`;
