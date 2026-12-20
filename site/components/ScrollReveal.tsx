'use client';

import { useEffect } from 'react';

// Blocks below the fold fade and rise into place as they scroll into view; items of a grid or a list
// of rows follow one another by 70 ms. Nothing is hidden in the HTML itself: this script hides a block
// only while it is still below the screen, so the page reads normally without JavaScript and for
// people who ask for less motion. Blocks taller than the screen are never hidden (RAPID lesson).

const GROUP = '.grid, .rows';
const STEP_MS = 70;

export function ScrollReveal() {
  useEffect(() => {
    if (!('IntersectionObserver' in window) || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

    const targets: HTMLElement[] = [];
    const fold = window.innerHeight * 0.94;
    const add = (el: Element) => {
      if (!(el instanceof HTMLElement)) return;
      const box = el.getBoundingClientRect();
      if (box.top < fold || box.height > window.innerHeight) return;
      el.classList.add('rv');
      targets.push(el);
    };
    const collect = (parent: Element) => {
      for (const child of Array.from(parent.children)) {
        if (child.matches(GROUP)) Array.from(child.children).forEach(add);
        else if (child.querySelector(GROUP)) collect(child);
        else add(child);
      }
    };
    // The hero has its own entrance (CSS), so it is left out.
    document.querySelectorAll('main .section > .wrap').forEach(collect);

    const observer = new IntersectionObserver(
      (entries) => {
        entries
          .filter((entry) => entry.isIntersecting)
          .forEach((entry, i) => {
            const el = entry.target as HTMLElement;
            el.style.setProperty('--rv-delay', `${Math.min(i, 6) * STEP_MS}ms`);
            el.classList.add('is-in');
            observer.unobserve(el);
          });
      },
      { rootMargin: '0px 0px -7% 0px', threshold: 0 },
    );
    targets.forEach((el) => observer.observe(el));

    return () => {
      observer.disconnect();
      targets.forEach((el) => {
        el.classList.remove('rv', 'is-in');
        el.style.removeProperty('--rv-delay');
      });
    };
  }, []);

  return null;
}
