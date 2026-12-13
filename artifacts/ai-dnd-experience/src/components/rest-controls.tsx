import { useId } from 'react';
import type { GameState } from '@workspace/api-client-react';
import { KitapDugme } from '@/components/kitap/kontroller';

const SHORT_REST = 'Bir saat kısa dinleniyorum.';
const LONG_REST = '8 saat uyuyarak uzun dinlenme yapıyorum.';

/**
 * Short and long rest as buttons. They send the same words a player may type, so the engine path is unchanged
 * and the typed phrase keeps working. Hidden in combat and while the character is down or dead. `blocked`: why no move
 * can go out now; the buttons are closed and the reason stands under them.
 */
export function RestControls({ state, onSend, blocked }: {
  state: GameState;
  onSend: (message: string) => void;
  blocked?: string;
}) {
  const neden = useId();
  if (state.combat.active || state.character.current_hp <= 0 || state.death_state?.status === 'dead') return null;
  return (
    <div className="rest-controls" role="group" aria-label="Dinlenme" data-testid="rest-controls">
      <KitapDugme disabled={Boolean(blocked)} aria-describedby={blocked ? neden : undefined} data-testid="button-rest-short" onClick={() => onSend(SHORT_REST)}>Kısa dinlenme</KitapDugme>
      <KitapDugme disabled={Boolean(blocked)} aria-describedby={blocked ? neden : undefined} data-testid="button-rest-long" onClick={() => onSend(LONG_REST)}>Uzun dinlenme</KitapDugme>
      {blocked && <p className="kitap-etiket kitap-tam-satir" id={neden} data-testid="text-rest-blocked">{blocked}</p>}
    </div>
  );
}
