import { useEffect, useLayoutEffect, useRef, useState, type ReactNode, type Ref } from 'react';
import type { SkillCheckResult } from '@workspace/api-client-react';
import { KenarNotu } from '@/components/kitap/gostergeler';
import { ZarNotu, zarNotuAnahtari } from '@/components/kitap/zar-notu';
import { explorationInputLabel } from '@/lib/exploration-input';
import { hikayeBol } from '@/lib/kitap-hikaye';
import { speciesActionLine } from '@/lib/species-action-lines';
import { useAppearance } from '@/components/appearance-provider';
import { InkText } from '@/components/ink-text';
import { freshInkIndex } from '@/lib/ink-reveal';
import './unwritten-reading.css';

export type TranscriptEntry = {
  kind: 'player' | 'narration';
  text: string;
  skillCheckResult?: SkillCheckResult;
  mode?: 'do' | 'say' | 'ask_dm';
  /** The server's read-time undo flags (receipt-backed): a faded undone turn, a proven undo row, an unprovable target. */
  undone?: boolean;
  undoNote?: boolean;
  undoTargetUnknown?: boolean;
  /** Set only on narration this screen just produced (a turn answer, the opening of a new adventure): an empty transcript may write it out in ink. Never saved, never set on loaded history. */
  live?: boolean;
};

/** Which part of the story a page shows: all of it (one flow), the left page, or the right page (the follow box). */
export type AkisBolumu = 'hepsi' | 'sol' | 'sag';

/** Display only: the stored text stays the command; the player sees a sentence, not the raw slash line. */
function playerDisplayText(text: string): string {
  if (/^\/(?:explore|travel)\b/.test(text)) return explorationInputLabel(text);
  const tur = speciesActionLine(text);
  if (tur) return tur;
  return /^\/item\s+shop_buy\s/.test(text) ? 'Tezgâhtan satın alıyorum.' : text;
}

/** Spoken words stand in typographic quotes (target 01), unless the player already wrote them. */
function sozMetni(entry: TranscriptEntry): string {
  const metin = playerDisplayText(entry.text);
  if (entry.mode !== 'say' || /^["“«]/.test(metin.trim())) return metin;
  return `“${metin}”`;
}

const geriAlindi = (index: number) => <KenarNotu simge="geri" silik><span data-testid={`transcript-undone-${index}`}>Geri alındı.</span></KenarNotu>;

// Narration painted once in ink keeps its place when its page is rebuilt (a bookmark there and back): it is not written again.
const yazilanlar = new WeakSet<TranscriptEntry>();

function PlayerEntry({ entry, index }: { entry: TranscriptEntry; index: number }) {
  // A receipt-proven undo row reads as a margin note; the marker text alone (a player may type it) stays their words.
  if (entry.undoNote) {
    return (
      <div className="kitap-satir kitap-satir-kenarda" data-testid={`transcript-player-${index}`}>
        <KenarNotu simge="geri">Son turu geri aldın.{entry.undoTargetUnknown && <> <span data-testid={`transcript-undo-unknown-${index}`}>Hangi turun geri alındığı bu kayıtta artık doğrulanamıyor.</span></>}</KenarNotu>
      </div>
    );
  }
  const not = entry.undone ? geriAlindi(index) : entry.mode === 'ask_dm' ? <KenarNotu simge="kural">Anlatıcıya sordun.</KenarNotu> : null;
  return (
    <div className="kitap-satir" data-testid={`transcript-player-${index}`}>
      <p className={entry.undone ? 'kitap-soz kitap-soz-silik' : 'kitap-soz'}>{sozMetni(entry)}</p>
      {not}
    </div>
  );
}

function NarrationEntry({ entry, index, ilk, fresh, quill, still, level }: { entry: TranscriptEntry; index: number; ilk: boolean; fresh: boolean; quill: boolean; still: boolean; level: 'low' | 'full' }) {
  const { settings } = useAppearance();
  const [ilkKez] = useState(() => !yazilanlar.has(entry));
  useEffect(() => { yazilanlar.add(entry); }, [entry]);
  const sinif = `kitap-p${ilk ? ' kitap-ilk' : ''}${entry.undone ? ' kitap-soz-silik' : ''}`;
  return (
    <div className="kitap-satir" data-testid={`transcript-narration-${index}`}>
      <InkText className={sinif} text={entry.text} speed={settings.inkRevealSpeed} animate={fresh && ilkKez && !still} quill={quill} still={still} level={level} />
      {entry.undone || entry.skillCheckResult ? (
        <div className="kitap-kenar-yigin">
          {entry.undone ? geriAlindi(index) : null}
          {entry.skillCheckResult ? <ZarNotu result={entry.skillCheckResult} anahtar={zarNotuAnahtari(index, entry.skillCheckResult)} /> : null}
        </div>
      ) : null}
    </div>
  );
}

/**
 * The story on the book's pages. `bolum` picks the part a page shows (hikayeBol splits the two-page story); test ids
 * keep the global entry index on both pages. The one-flow page and the right page are the follow box (scrollRef);
 * the left page of two keeps its own scroll at its end. `sonra` (the action area) follows the last entry in the flow.
 */
export function Transcript({
  entries,
  scrollRef,
  onScroll,
  resultCue = '',
  newResponseEntryIndex,
  onJumpToNewResponse,
  bolum = 'hepsi',
  sonra,
}: {
  entries: TranscriptEntry[];
  scrollRef: Ref<HTMLDivElement>;
  onScroll: () => void;
  resultCue?: string;
  newResponseEntryIndex: number | null;
  onJumpToNewResponse: (focusTarget: boolean) => void;
  bolum?: AkisBolumu;
  sonra?: ReactNode;
}) {
  const { effectsLevel } = useAppearance();
  const still = effectsLevel === 'off';
  // Derived while rendering (no effect, no flash): which entry just arrived. Same length keeps the answer, any other change clears it.
  // A live opening (or first turn) mounts with its text already there, so the first state is computed from an empty list.
  const [arrival, setArrival] = useState<{ entries: TranscriptEntry[]; fresh: number | null }>(() => ({ entries, fresh: freshInkIndex([], entries) }));
  if (arrival.entries !== entries) {
    setArrival({ entries, fresh: entries.length === arrival.entries.length ? arrival.fresh : freshInkIndex(arrival.entries, entries) });
  }
  const freshIndex = arrival.entries === entries ? arrival.fresh : freshInkIndex(arrival.entries, entries);
  const lastIndex = entries.length - 1;
  const ilkAnlati = entries.findIndex((entry) => entry.kind === 'narration');
  const { sagIlk } = hikayeBol(entries);
  const [bas, son] = bolum === 'sol' ? [0, sagIlk] : bolum === 'sag' ? [sagIlk, entries.length] : [0, entries.length];
  const satirlar = entries.slice(bas, son).map((entry, i) => {
    const index = bas + i;
    return entry.kind === 'player'
      ? <PlayerEntry key={`${entry.kind}-${index}`} entry={entry} index={index} />
      : <NarrationEntry key={`${entry.kind}-${index}`} entry={entry} index={index} ilk={index === ilkAnlati} fresh={index === freshIndex} quill={index === lastIndex} still={still} level={effectsLevel === 'low' ? 'low' : 'full'} />;
  });

  // The left page of two opens on its last lines: at its end whenever the split, the layout or the type size moves it. A
  // reader who has scrolled up stays where they are when their own page changes (an opened dice note grows it).
  const solKutu = useRef<HTMLDivElement>(null);
  useLayoutEffect(() => {
    const kutu = solKutu.current;
    if (bolum !== 'sol' || !kutu) return;
    const sonaKaydir = () => { kutu.scrollTop = kutu.scrollHeight; };
    sonaKaydir();
    if (typeof ResizeObserver === 'undefined') return;
    let sonda = true;
    const konumuOku = () => { sonda = kutu.scrollTop + kutu.clientHeight >= kutu.scrollHeight - 2; };
    kutu.addEventListener('scroll', konumuOku, { passive: true });
    const gozcu = new ResizeObserver(() => { if (sonda) sonaKaydir(); });
    gozcu.observe(kutu);
    if (kutu.firstElementChild) gozcu.observe(kutu.firstElementChild);
    return () => { gozcu.disconnect(); kutu.removeEventListener('scroll', konumuOku); };
  }, [bolum, son]);
  // Every branch keeps the same children in the same slots (cue, lines, action area): a bookmark that turns the left page
  // into the one flow (and back) keeps every entry mounted, so an opened dice note stays open and no ink is rebuilt.
  if (bolum === 'sol') {
    return <div className="transcript-region"><div className="transcript-scroll kitap-akis" ref={solKutu} tabIndex={0} aria-label="Hikâyenin önceki satırları">{null}<div className="kitap-oyun-satirlar">{satirlar}</div>{null}</div></div>;
  }

  const cue = <div className="sr-only" role="status" aria-live="polite" data-testid="status-new-result">{resultCue}</div>;
  if (!entries.length) return <div className="transcript-region"><div className="transcript-scroll kitap-akis" ref={scrollRef} onScroll={onScroll} data-testid="transcript-scroll">{cue}<p className="kitap-p" data-testid="empty-transcript">İlk hamleni yaz. Dünya seçiminin ardından karşılık verecek.</p>{sonra}</div></div>;
  return (
    <div className="transcript-region">
      <div className="transcript-scroll kitap-akis" ref={scrollRef} onScroll={onScroll} data-testid="transcript-scroll" tabIndex={0} aria-label="Hikâye akışı" aria-description="Anlatı ve oyuncunun özgün sözleri tek akışta">
        {cue}
        <div className="kitap-oyun-satirlar" data-testid="transcript-local">{satirlar}</div>
        {sonra}
      </div>
      {newResponseEntryIndex !== null && <button type="button" className="new-response-button" data-testid="button-new-response" aria-label="Yeni yanıta git" onMouseDown={(event) => event.preventDefault()} onClick={(event) => onJumpToNewResponse(event.detail === 0)}>↓ Yeni yanıt</button>}
    </div>
  );
}
