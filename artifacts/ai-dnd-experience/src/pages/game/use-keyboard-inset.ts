import { useEffect } from 'react';
import { clippedControlOverflow, keyboardInset } from '@/lib/play-viewport';

/**
 * Keeps the send button above the on-screen keyboard: the book shrinks by the keyboard's height and scrolls the clipped
 * control into view. The book mounts only once the state has loaded, so it is looked up on every viewport change.
 */
export function useKeyboardInset(phase: string, sessionId: string) {
  useEffect(() => {
    if (phase !== 'adventure' || !sessionId) return;
    const viewport = window.visualViewport;
    if (!viewport) return;
    const apply = () => {
      const shell = document.querySelector<HTMLElement>('.kitap-oyun');
      if (!shell) return;
      const inset = keyboardInset(window.innerHeight, viewport.height, viewport.offsetTop);
      shell.style.setProperty('--keyboard-inset', `${inset}px`);
      if (inset <= 0) {
        shell.scrollTop = 0;
        return;
      }
      window.requestAnimationFrame(() => {
        const send = shell.querySelector<HTMLElement>('[data-testid="button-send-turn"]');
        if (!send) return;
        const overflow = clippedControlOverflow(
          send.getBoundingClientRect().bottom,
          shell.getBoundingClientRect().bottom,
          window.innerHeight - inset,
        );
        if (overflow > 1) shell.scrollTop += overflow;
      });
    };
    apply();
    viewport.addEventListener('resize', apply);
    viewport.addEventListener('scroll', apply);
    return () => {
      viewport.removeEventListener('resize', apply);
      viewport.removeEventListener('scroll', apply);
    };
  }, [phase, sessionId]);
}
