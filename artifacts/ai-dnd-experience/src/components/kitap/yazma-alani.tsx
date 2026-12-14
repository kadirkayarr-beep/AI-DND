import { useLayoutEffect, useRef, type KeyboardEvent, type RefObject } from 'react';
import { CornerDownLeft, Mic } from 'lucide-react';
import { Textarea } from '@/components/ui/textarea';
import { Toggle } from '@/components/ui/toggle';
import { KalemUcu } from '@/components/kitap/cizimler/kalem-ucu';
import { KitapDugme, SeciciGrup } from '@/components/kitap/kontroller';
import './kitap.css';

export type YazmaKipi = 'yap' | 'soyle' | 'sor';
const KIPLER: ReadonlyArray<{ deger: YazmaKipi; etiket: string }> = [
  { deger: 'yap', etiket: 'yap' },
  { deger: 'soyle', etiket: 'söyle' },
  { deger: 'sor', etiket: 'anlatıcıya sor' },
];

/** Microphone toggle (toggle.tsx); not rendered when the browser cannot listen. */
export function Mikrofon({ destek, dinliyor, degisince, disabled }: { destek: boolean; dinliyor: boolean; degisince: (v: boolean) => void; disabled?: boolean }) {
  if (!destek) return null;
  return (
    <Toggle pressed={dinliyor} onPressedChange={degisince} disabled={disabled} aria-label="Sesle yaz" className="kitap-dugme kitap-dugme-kare kitap-mikrofon">
      <Mic aria-hidden="true" />
    </Toggle>
  );
}

/** Touch keyboards and narrow screens write a new line with Enter; their send key sends. */
function enterYeniSatir(): boolean {
  return Boolean(window.matchMedia?.('(pointer: coarse)')?.matches || window.matchMedia?.('(max-width: 760px)')?.matches) || navigator.maxTouchPoints > 0;
}

/**
 * Writing line: pen nib, gold rule, the player's hand; three modes below; microphone left of Gönder. The play screen
 * passes its field ref, the field's id, test id and length cap (girdi) and the send button's test id; kipKapali locks
 * the modes alone (a fight takes "yap" only).
 */
export function YazmaAlani({ kip, kipDegisince, metin, metinDegisince, gonder, mikrofonDestegi, dinliyor = false, dinlemeDegisince = () => {}, disabled, gonderKapali = false, kipKapali, alanRef, girdi, gonderKimligi, yerTutucu = 'Ne yapıyorsun?' }: {
  kip: YazmaKipi; kipDegisince: (k: YazmaKipi) => void; metin: string; metinDegisince: (v: string) => void; gonder: () => void;
  mikrofonDestegi: boolean; dinliyor?: boolean; dinlemeDegisince?: (v: boolean) => void; disabled?: boolean;
  /** Sending only is off (the text is over its cap): the field stays open so the player can shorten it. */
  gonderKapali?: boolean; kipKapali?: boolean; alanRef?: RefObject<HTMLTextAreaElement | null>;
  girdi?: { id?: string; 'data-testid'?: string; maxLength?: number }; gonderKimligi?: string; yerTutucu?: string;
}) {
  // The field grows line by line with the text (review finding 2); CSS caps it at 40% of the screen.
  const alan = useRef<HTMLTextAreaElement>(null);
  const alanBagla = (el: HTMLTextAreaElement | null) => { alan.current = el; if (alanRef) alanRef.current = el; };
  useLayoutEffect(() => {
    const el = alan.current;
    if (!el) return;
    el.style.height = 'auto';
    el.style.height = `${el.scrollHeight}px`;
  }, [metin]);
  const yolla = (e?: { preventDefault(): void }) => { e?.preventDefault(); if (metin.trim() && !disabled && !gonderKapali) gonder(); };
  const tus = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key !== 'Enter' || e.shiftKey) return;
    // An input method still composing a word owns its Enter.
    if (e.nativeEvent.isComposing || e.nativeEvent.keyCode === 229 || enterYeniSatir()) return;
    e.preventDefault();
    if (!e.repeat) yolla();
  };
  return (
    <form className="kitap-yaz" onSubmit={yolla}>
      <div className="kitap-yaz-sira">
        <KalemUcu />
        <Textarea {...girdi} ref={alanBagla} rows={1} value={metin} onChange={(e) => metinDegisince(e.target.value)} onKeyDown={tus} disabled={disabled}
          aria-label={yerTutucu} placeholder={yerTutucu} className="kitap-yaz-girdi" />
        <Mikrofon destek={mikrofonDestegi} dinliyor={dinliyor} degisince={dinlemeDegisince} disabled={disabled} />
        <KitapDugme tur="ana" type="submit" disabled={disabled || gonderKapali || !metin.trim()} data-testid={gonderKimligi}>
          <CornerDownLeft aria-hidden="true" className="kitap-gonder-simge" />
          <span className="kitap-gonder-metin">Gönder</span>
        </KitapDugme>
      </div>
      <SeciciGrup etiket="Söyleyiş biçimi" tur="cizgi" deger={kip} degisince={kipDegisince} secenekler={KIPLER} className="kitap-kipler" disabled={kipKapali} />
    </form>
  );
}
