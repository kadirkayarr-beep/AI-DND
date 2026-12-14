/**
 * The left page of two keeps its own scroll at its end while the reader has not moved it. Only a scroll the layout cannot
 * explain (the reader's own) stops the following: the scroll event our own jump queued can arrive after the text grew or
 * the box shrank again, and it must not read as "the reader left the end" (same rule as layoutExplainsPosition in
 * use-story-scroll.ts, which works on that hook's own state).
 */
export function solSayfayiTakipEt(kutu: HTMLElement, yer: { current: number | null } = { current: null }): () => void {
  const oku = () => ({ width: kutu.clientWidth, height: kutu.clientHeight, contentHeight: kutu.scrollHeight });
  let onceki = oku();
  // `yer` holds where a reader who had scrolled up left this page; a box rebuilt by a bookmark round trip gets the place back.
  let sonda = yer.current === null;
  const sonaKaydir = () => { kutu.scrollTop = kutu.scrollHeight; };
  if (sonda) sonaKaydir(); else kutu.scrollTop = yer.current as number;
  if (typeof ResizeObserver === 'undefined') return () => {};
  const konumuOku = () => {
    const simdi = oku();
    const degisti = simdi.width !== onceki.width || simdi.height !== onceki.height || simdi.contentHeight !== onceki.contentHeight;
    const izin = Math.abs(simdi.height - onceki.height) + Math.abs(simdi.contentHeight - onceki.contentHeight);
    const uzak = simdi.contentHeight - kutu.scrollTop - simdi.height;
    if (degisti && uzak <= izin) return; // the layout moved it
    sonda = uzak < 2;
    yer.current = sonda ? null : kutu.scrollTop;
  };
  kutu.addEventListener('scroll', konumuOku, { passive: true });
  const gozcu = new ResizeObserver(() => { onceki = oku(); if (sonda) sonaKaydir(); });
  gozcu.observe(kutu);
  if (kutu.firstElementChild) gozcu.observe(kutu.firstElementChild);
  return () => { gozcu.disconnect(); kutu.removeEventListener('scroll', konumuOku); };
}
