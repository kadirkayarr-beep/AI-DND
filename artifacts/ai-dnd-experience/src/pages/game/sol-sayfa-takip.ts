/**
 * The left page of two keeps its own scroll at its end while the reader has not moved it. Only a scroll the layout cannot
 * explain (the reader's own) stops the following: the scroll event our own jump queued can arrive after the text grew or
 * the box shrank again, and it must not read as "the reader left the end" (same rule as layoutExplainsPosition in
 * use-story-scroll.ts, which works on that hook's own state).
 */
export function solSayfayiTakipEt(kutu: HTMLElement): () => void {
  const oku = () => ({ width: kutu.clientWidth, height: kutu.clientHeight, contentHeight: kutu.scrollHeight });
  let onceki = oku();
  let sonda = true;
  const sonaKaydir = () => { kutu.scrollTop = kutu.scrollHeight; };
  sonaKaydir();
  if (typeof ResizeObserver === 'undefined') return () => {};
  const konumuOku = () => {
    const simdi = oku();
    const degisti = simdi.width !== onceki.width || simdi.height !== onceki.height || simdi.contentHeight !== onceki.contentHeight;
    const izin = Math.abs(simdi.height - onceki.height) + Math.abs(simdi.contentHeight - onceki.contentHeight);
    const uzak = simdi.contentHeight - kutu.scrollTop - simdi.height;
    if (degisti && uzak <= izin) return; // the layout moved it
    sonda = uzak < 80;
  };
  kutu.addEventListener('scroll', konumuOku, { passive: true });
  const gozcu = new ResizeObserver(() => { onceki = oku(); if (sonda) sonaKaydir(); });
  gozcu.observe(kutu);
  if (kutu.firstElementChild) gozcu.observe(kutu.firstElementChild);
  return () => { gozcu.disconnect(); kutu.removeEventListener('scroll', konumuOku); };
}
