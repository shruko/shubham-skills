// Word times are local to each caption clip. Reopening after a clip move reads its new start.
{
  const tl = window.__timelines.main;
  for (const line of document.querySelectorAll('#root > .caption-line')) {
    const start = Number(line.dataset.start);
    const duration = Number(line.dataset.duration);
    const inlet = Math.min(.26, duration * .35);
    if (line.classList.contains('cinematic-reveal')) {
      tl.fromTo(line, { clipPath: 'inset(0 0 100% 0)', opacity: .25 }, {
        clipPath: 'inset(0 0 0% 0)', opacity: 1, duration: inlet, ease: 'power2.out', immediateRender: false,
      }, start);
    } else if (line.matches('.kinetic-type, .dynamic-stack')) {
      tl.fromTo(line, { scale: .91, y: 13 }, {
        scale: 1, y: 0, duration: inlet, ease: 'back.out(1.3)', immediateRender: false,
      }, start);
    }
    for (const word of line.querySelectorAll('[data-word-start]')) {
      const wordStart = Number(word.dataset.wordStart);
      const wordEnd = Math.min(duration, Number(word.dataset.wordEnd));
      if (line.classList.contains('mono-reveal') && wordStart < wordEnd) {
        tl.set(word, { opacity: 1, '--word-cursor': 1 }, start + wordStart);
        tl.set(word, { '--word-cursor': 0 }, start + wordEnd);
      }
      const keywordOnly = line.classList.contains('keyword');
      const begin = keywordOnly ? Number(word.dataset.accentStart) : wordStart;
      const end = keywordOnly ? Math.min(duration, Number(word.dataset.accentEnd)) : wordEnd;
      if (!(begin < end)) continue;
      const color = getComputedStyle(word).getPropertyValue('--caption-accent').trim() ||
        getComputedStyle(word).getPropertyValue('--active').trim() || '#e2ff70';
      const fill = getComputedStyle(word).getPropertyValue('--active-fill').trim() || 'transparent';
      tl.set(word, { color, '--word-fill': fill }, start + begin);
      tl.set(word, { color: 'var(--word-base)', '--word-fill': 'transparent' }, start + end);
      if (line.matches('.highlight-pop, .condensed-impact, .kinetic-type, .dynamic-stack')) {
        tl.fromTo(word, { scale: 1.09 }, {
          scale: 1, duration: Math.min(.16, end - begin), ease: 'power2.out', immediateRender: false,
        }, start + begin);
      }
    }
  }
}
