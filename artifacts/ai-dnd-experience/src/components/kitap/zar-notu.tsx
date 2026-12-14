import { createContext, useContext, useId, useMemo, useState, type ReactNode } from 'react';
import type { SkillCheckResult } from '@workspace/api-client-react';
import { SkillCheckResultCard } from '@/components/skill-check-result';
import { KenarNotu, Zar } from '@/components/kitap/gostergeler';
import { zarNotuMetni } from '@/lib/kitap-hikaye';
import './kitap.css';

// Which notes the player opened lives above both pages (ZarNotlari, one per campaign's play screen), not in the note: a
// bookmark moves the latest entries to the left page's flow (the note remounts), and every turn, Undo or cache read
// rebuilds the entry objects from the server's history. A note's key is its place in the story plus its own check, so a
// different turn that later takes that place starts closed. Nothing outlives the play screen.
type NotDurumu = { acikMi: (anahtar: string) => boolean; ayarla: (anahtar: string, acik: boolean) => void };
const NotBaglami = createContext<NotDurumu | null>(null);

export function ZarNotlari({ children }: { children: ReactNode }) {
  const [acik, setAcik] = useState<ReadonlySet<string>>(() => new Set());
  const deger = useMemo<NotDurumu>(() => ({
    acikMi: (anahtar) => acik.has(anahtar),
    ayarla: (anahtar, ac) => setAcik((once) => {
      const sonra = new Set(once);
      if (ac) sonra.add(anahtar); else sonra.delete(anahtar);
      return sonra;
    }),
  }), [acik]);
  return <NotBaglami.Provider value={deger}>{children}</NotBaglami.Provider>;
}

/** A note's key: the entry's global index and the check itself (a different roll at that index is another note). */
export function zarNotuAnahtari(index: number, r: SkillCheckResult): string {
  return [index, r.skill, r.ability, r.d20, r.total, r.dc ?? '', r.outcome ?? ''].join('|');
}

/**
 * A2.7: the rule voice beside the paragraph a dice check belongs to. One sentence, the d20 the engine kept (no other
 * value is ever drawn), and a button that opens the whole check.
 */
export function ZarNotu({ result, anahtar }: { result: SkillCheckResult; anahtar?: string }) {
  // Without ZarNotlari (unit tests, the gallery) or a key, the note keeps its own state.
  const notlar = useContext(NotBaglami);
  const [yerel, setYerel] = useState(false);
  const ortak = notlar !== null && anahtar !== undefined;
  const acik = ortak ? notlar.acikMi(anahtar) : yerel;
  const setAcik = (deger: boolean) => { if (ortak) notlar.ayarla(anahtar, deger); else setYerel(deger); };
  const kimlik = useId();
  const d20 = typeof result.d20 === 'number' && Number.isFinite(result.d20) ? result.d20 : undefined;
  return (
    <div className="kitap-zar-notu">
      <KenarNotu simge="zar">{zarNotuMetni(result)}</KenarNotu>
      <div className="kitap-zar-notu-sira">
        {d20 === undefined ? null : <Zar yuz={20} deger={d20} en={36} />}
        <button type="button" className="kitap-zar-notu-dugme" aria-expanded={acik} aria-controls={kimlik} onClick={() => setAcik(!acik)}>
          {acik ? 'Ayrıntıyı kapat' : 'Zarın ayrıntısı'}
        </button>
      </div>
      <div id={kimlik} hidden={!acik}>
        <SkillCheckResultCard result={result} />
      </div>
    </div>
  );
}
