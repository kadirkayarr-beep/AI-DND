import { useEffect, useRef } from 'react';
import type { GameState } from '@workspace/api-client-react';
import { KenarNotu } from '@/components/kitap/gostergeler';
import { KitapDugme } from '@/components/kitap/kontroller';
import { SpeciesActionStatus } from '@/components/species-action-status';
import { hitDiceReceiptText, readHitDiceOffer } from '@/lib/species-trait-state';
import type { SpeciesAction } from '@/lib/use-species-action';

/**
 * Spending Hit Dice, under the rest buttons. The offer is the engine's own (`character.hit_dice.open`), so it is there after
 * any rest, a reload or a loaded save, and goes when the window closes. The roll (the receipt) stays until the next turn, also
 * across a bookmark change. A refusal and a stuck spend show only while this page is open; a stuck spend is also kept by
 * `pending-action` and named on the other pages (`game-browser`). `blocked`: no action can go out now; the rest buttons above say why.
 */
export function HitDiceControls({ state, action, blocked }: { state: GameState; action: SpeciesAction; blocked: boolean }) {
  const { sending, retryInput, feedback, failure, send, forget } = action;
  const failedIn = useRef({ failure, turn: state.turn_index });
  if (failedIn.current.failure !== failure) failedIn.current = { failure, turn: state.turn_index };
  const offer = readHitDiceOffer(state.character.hit_dice);
  const receipt = feedback && feedback.state.turn_index === state.turn_index ? hitDiceReceiptText(feedback.result.effects) : null;
  const failed = Boolean(failure) && failedIn.current.turn === state.turn_index;
  // The receipt belongs to the turn it was rolled in: when the turn number moves it is forgotten, not only hidden.
  const staleReceipt = Boolean(feedback) && feedback?.state.turn_index !== state.turn_index;
  useEffect(() => { if (staleReceipt) forget(); }, [staleReceipt, forget]);
  if (!offer && !receipt && !failed && retryInput?.action !== 'spend_hit_die') return null;
  // The server refuses Geri Al once a die is spent, so the line stays as long as the offer or the receipt does.
  return (
    <div className="hit-dice-controls" role="group" aria-label="Can zarı" data-testid="hit-dice-controls">
      {offer && (
        <KitapDugme disabled={blocked || sending || Boolean(retryInput)} aria-busy={sending} data-testid="species-action-spend-hit-die" onClick={() => send({ action: 'spend_hit_die' })}>
          Can zarı harca · d{offer.die} · {offer.remaining} / {offer.total} zar
        </KitapDugme>
      )}
      {(offer || receipt) && <p className="kitap-etiket" data-testid="hit-dice-undo-note">Harcanan zar geri alınamaz; önceki turun Geri Al hakkı da kapanır.</p>}
      <SpeciesActionStatus action={action} showFailure={failed} />
      <div aria-live="polite" data-testid="species-action-hit-dice-receipt">{receipt && <KenarNotu simge="zar">{receipt}</KenarNotu>}</div>
    </div>
  );
}
