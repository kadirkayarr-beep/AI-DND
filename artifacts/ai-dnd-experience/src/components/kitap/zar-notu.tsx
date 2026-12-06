import { useId, useState } from 'react';
import type { SkillCheckResult } from '@workspace/api-client-react';
import { SkillCheckResultCard } from '@/components/skill-check-result';
import { KenarNotu, Zar } from '@/components/kitap/gostergeler';
import { zarNotuMetni } from '@/lib/kitap-hikaye';
import './kitap.css';

// Whether a note is open lives with its check, not in the note: a bookmark moves the latest entries from the right page
// to the left page's flow (another tree, so the note remounts), and the player's open note must stay open there.
const acikNotlar = new WeakMap<SkillCheckResult, boolean>();

/**
 * A2.7: the rule voice beside the paragraph a dice check belongs to. One sentence, the d20 the engine kept (no other
 * value is ever drawn), and a button that opens the whole check.
 */
export function ZarNotu({ result }: { result: SkillCheckResult }) {
  const [acik, setAcikYerel] = useState(() => acikNotlar.get(result) ?? false);
  const setAcik = (deger: boolean) => { acikNotlar.set(result, deger); setAcikYerel(deger); };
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
