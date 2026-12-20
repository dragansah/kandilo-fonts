import { Fragment, type ReactNode } from 'react';

// `_г, д_` in the copy becomes <em lang="mk">г, д</em>: letters set in the Macedonian italic inside
// running text, so a sentence about the forms shows them.
export function rich(text: string): ReactNode[] {
  return text.split(/_([^_]+)_/).map((part, i) =>
    i % 2 ? (
      <em key={i} className="mk-italic" lang="mk">
        {part}
      </em>
    ) : (
      <Fragment key={i}>{part}</Fragment>
    ),
  );
}
