'use client';

import { usePathname, useRouter } from 'next/navigation';
import { useEffect, useRef, useState } from 'react';

// The short artificial loader from the RAPID site (Dragan's pattern, 16 Nov 2026): the page softens
// a little, a small glass plate shows the lamp and a hairline that fills for 350 ms, then the next
// page is there. Never a blank or whited-out frame. On first load the same element is a plain ink
// sheet that lifts after 350 ms. Only links to the site's own pages get it (here: the language
// switch); anchors on the same page, files, external links and new-tab clicks go straight through.

const DELAY_MS = 350;

type State = 'intro' | 'idle' | 'leaving';

export function PageTransition() {
  const router = useRouter();
  const pathname = usePathname();
  const [state, setState] = useState<State>('intro');
  const pushed = useRef(false);

  // The new page is in: lift the veil once it has been painted. A timer, so it clears in a background tab too.
  useEffect(() => {
    if (!pushed.current) return;
    pushed.current = false;
    const id = window.setTimeout(() => setState('idle'), 30);
    return () => window.clearTimeout(id);
  }, [pathname]);

  useEffect(() => {
    let timer = 0;
    let safety = 0;
    const calm = window.matchMedia('(prefers-reduced-motion: reduce)');
    const onClick = (e: MouseEvent) => {
      if (calm.matches || e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      const a = (e.target as Element | null)?.closest?.('a');
      if (!a || a.hasAttribute('download') || (a.target && a.target !== '_self')) return;
      const url = new URL(a.href, window.location.href);
      const isFile = /\.[a-z0-9]+$/i.test(url.pathname);
      if (url.origin !== window.location.origin || url.pathname === window.location.pathname || isFile) return;
      e.preventDefault();
      e.stopPropagation();
      setState('leaving');
      window.clearTimeout(timer);
      window.clearTimeout(safety);
      timer = window.setTimeout(() => {
        pushed.current = true;
        router.push(url.pathname + url.search + url.hash);
      }, DELAY_MS);
      // Never leave the veil up if the navigation does not happen.
      safety = window.setTimeout(() => {
        pushed.current = false;
        setState('idle');
      }, 5000);
    };
    // Capture on window runs before Next.js's own link handling.
    window.addEventListener('click', onClick, true);
    return () => {
      window.removeEventListener('click', onClick, true);
      window.clearTimeout(timer);
      window.clearTimeout(safety);
    };
  }, [router]);

  const cls = state === 'leaving' ? 'page-loader is-on' : state === 'intro' ? 'page-loader is-intro' : 'page-loader';
  return (
    <div className={cls} aria-hidden="true">
      <div className="page-loader__plate">
        <img src="/mark.svg" alt="" width={26} height={33} />
        <span className="page-loader__bar" />
      </div>
    </div>
  );
}
