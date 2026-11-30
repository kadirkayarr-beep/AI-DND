import type { ShopCounterResponse } from '@workspace/api-client-react';
import { shopReasonText } from '@/lib/shop-controllers';

/** Count per good key; one good is bought per trade, so at most one key is set. */
export type ShopCounts = Record<string, number>;

const capital = (text: string) => text.slice(0, 1).toLocaleUpperCase('tr-TR') + text.slice(1);
const purseText = (purse: ShopCounterResponse['purse']) => `${purse.gp} altın ${purse.sp} gümüş ${purse.cp} bakır`;

export function ShopCounterCard({ counter, counts, onCounts, onConfirm, onClose, disabled = false, notice = null }: {
  counter: ShopCounterResponse; counts: ShopCounts; onCounts: (counts: ShopCounts) => void;
  onConfirm: (text: string) => void; onClose: () => void; disabled?: boolean; notice?: string | null;
}) {
  // Close stays usable while a trade is on its way: it only drops the card, never the sent turn.
  const close = <button type="button" className="dnd-button secondary" data-testid="button-close-shop" onClick={onClose}>Kapat</button>;
  if (counter.status !== 'ready' || !counter.vendor) {
    return <div role="status" data-testid="shop-unavailable"><p>{shopReasonText(counter.reason)}</p>{close}</div>;
  }
  const vendor = counter.vendor;
  const chosen = counter.lines.find(line => (counts[line.key] ?? 0) > 0);
  const count = chosen ? counts[chosen.key] : 0;
  const held = counter.held;
  const tipped = !!chosen && count === 1 && held?.count === 1
    && held.npc_id === vendor.npc_id && held.key === chosen.key;
  const total = tipped ? held.total_cp : chosen ? chosen.unit_cp * count : 0;
  const affordable = total <= counter.purse.total_cp;
  const valid = !!chosen && count >= 1 && count <= chosen.stock && affordable;
  const step = (key: string, next: number, stock: number) => {
    const bounded = Math.max(0, Math.min(next, stock));
    onCounts(bounded > 0 ? { [key]: bounded } : {});
  };
  return <><fieldset disabled={disabled} data-testid="shop-counter">
    <legend>{vendor.name} · tezgâh</legend>
    <p>Kesende: {purseText(counter.purse)}</p>
    <ul className="space-y-2">
      {counter.lines.map(line => {
        const n = counts[line.key] ?? 0;
        return <li key={line.key} className="flex items-center gap-2" data-testid={`shop-line-${line.key}`}>
          <span className="flex-1">{capital(line.label)} — {line.unit_cp} bakır{line.discount_cp > 0 ? ` (${line.discount_cp} bakır indirimli)` : ''} · kalan {line.stock}</span>
          <button type="button" className="dnd-button secondary" data-testid={`shop-less-${line.key}`} aria-label={`${capital(line.label)} azalt`} disabled={disabled || n < 1} onClick={() => step(line.key, n - 1, line.stock)}>−</button>
          <span aria-live="polite">{n}</span>
          <button type="button" className="dnd-button secondary" data-testid={`shop-more-${line.key}`} aria-label={`${capital(line.label)} artır`} disabled={disabled || n >= line.stock} onClick={() => step(line.key, n + 1, line.stock)}>+</button>
        </li>;
      })}
    </ul>
    {notice && <p role="alert" data-testid="shop-notice">{notice}</p>}
    {chosen && !affordable && <p role="status">{shopReasonText('insufficient_funds')}</p>}
    {tipped ? <p>Toplam: {chosen!.unit_cp} + bahşiş {held.tip_cp} = {total} bakır.</p>
      : <p>Toplam: {total} bakır. Para üstü verilmez; ödeme bakır karşılığıyla düşülür.</p>}
    <button type="button" className="dnd-button" data-testid="button-confirm-shop" disabled={disabled || !valid} onClick={() => {
      if (disabled || !valid || !chosen) return;
      onConfirm(`/item shop_buy ${vendor.npc_id} ${chosen.key} ${count} ${counter.seq} ${total}`);
    }}>Onayla ({total} bakır)</button>
  </fieldset>{close}</>;
}
