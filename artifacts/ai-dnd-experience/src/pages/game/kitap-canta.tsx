// A2.10 (target image 04): the Çanta bookmark. What the engine lists, as dotted-leader lines: worn things with their
// state, carried things with a count when the same thing is listed more than once, and the purse by hand.
import type { GameState } from '@workspace/api-client-react';
import { BolumBasligi, BosSatirlar } from '@/components/kitap/kontroller';
import { coinText } from '@/lib/coins';
import { inventoryDisplay } from '@/lib/inventory-display';
import { trName } from '@/lib/tr-names';

interface Satir { ad: string; sira: number; durum?: string }

function Satirlar({ satirlar }: { satirlar: Satir[] }) {
  return (
    <ul className="kitap-liste-duz">
      {satirlar.map(({ ad, sira, durum }) => (
        <li key={sira} className="kitap-esya" data-testid={`item-inventory-${sira}`}>
          <span className="kitap-esya-adi">{ad}</span>
          {durum && <><span className="kitap-noktali" aria-hidden="true" /><span className="kitap-esya-durum">{durum}</span></>}
        </li>
      ))}
    </ul>
  );
}

export function KitapCanta({ state }: { state: Pick<GameState, 'inventory' | 'wallet'> }) {
  const ustunde: Satir[] = [];
  const cantada = new Map<string, Satir & { adet: number }>();
  state.inventory.forEach((etiket, sira) => {
    const esya = inventoryDisplay(etiket);
    const ad = trName(esya.name, 'items');
    if (esya.equipped) { ustunde.push({ ad, sira, durum: 'kuşanılmış' }); return; }
    const ayni = cantada.get(ad);
    if (ayni) ayni.adet += 1;
    else cantada.set(ad, { ad, sira, adet: 1 });
  });
  const tasinan = [...cantada.values()].map(({ ad, sira, adet }) => ({ ad, sira, durum: adet > 1 ? String(adet) : undefined }));
  const kese = state.wallet?.total_cp;
  return (
    <section className="kitap-canta" data-testid="panel-inventory">
      <BolumBasligi yan="Taşıdığın her şey">Çanta</BolumBasligi>
      {state.inventory.length === 0 && <BosSatirlar satir={3} etiket="Çanta boş" />}
      {ustunde.length > 0 && <section className="kitap-blok"><BolumBasligi duzey={3}>Üstünde</BolumBasligi><Satirlar satirlar={ustunde} /></section>}
      {tasinan.length > 0 && <section className="kitap-blok">
        {ustunde.length > 0 && <BolumBasligi duzey={3}>Çantada</BolumBasligi>}
        <Satirlar satirlar={tasinan} />
      </section>}
      {typeof kese === 'number' && <section className="kitap-blok">
        <BolumBasligi duzey={3}>Kese</BolumBasligi>
        <p className="kitap-kese kitap-el" data-testid="text-inventory-purse">{coinText(kese)}</p>
      </section>}
      <div className="kitap-cizgili" aria-hidden="true" />
    </section>
  );
}
