import type { GameState } from '@workspace/api-client-react';

// The creatures the breath can be aimed at: the fight's other active participants (the server checks the reach).
export function breathTargets(state: GameState): { id: string; name: string }[] {
  if (!state.combat.active) return [];
  return (state.combat.participant_records ?? [])
    .filter((item) => item.kind === 'npc' && item.status === 'active')
    .map((item) => ({ id: item.id, name: item.name }));
}

// The breath takes one attack's place (as the server's _attack_left): the next attack of an Attack action already taken,
// or the Attack action itself still legal. No action economy in the state is no evidence of either.
export function breathAttackLeft(state: Pick<GameState, 'combat'>): boolean {
  const player = (state.combat.action_economy as { actors?: Record<string, {
    attack_action?: { remaining_attacks: number } | null; legal_actions?: { kind: string; legal: boolean }[];
  }> } | null | undefined)?.actors?.player;
  if (!player) return false;
  return (player.attack_action?.remaining_attacks ?? 0) > 0
    || (player.legal_actions ?? []).some((item) => item.kind === 'attack' && item.legal);
}

type HitDiceOffer = { die: number; remaining: number; total: number };

// D-154: the offer is the engine's word in the state (character.hit_dice): `open` is true only while it would take a die.
export function readHitDiceOffer(raw: Partial<GameState['character']['hit_dice']> | null): HitDiceOffer | null {
  if (!raw || typeof raw !== 'object') return null;
  const { die, remaining, total, open } = raw;
  if (open !== true || typeof die !== 'number' || typeof remaining !== 'number' || typeof total !== 'number' || remaining <= 0) return null;
  return { die, remaining, total };
}

export function hitDiceReceiptText(effects: Record<string, unknown> | undefined): string | null {
  const hitDice = effects?.hit_dice as Record<string, unknown> | undefined;
  const roll = Array.isArray(effects?.dice) ? effects.dice[0] : undefined;
  if (!hitDice || typeof roll !== 'number' || typeof effects?.healing !== 'number') return null;
  const { modifier, healing } = effects;
  const named = typeof modifier === 'number';
  // The engine's two limits, said only when they changed the sum: a die heals at least 1, and never past full health.
  const limit = !named || healing === roll + modifier ? '' : healing > roll + modifier ? ' (en az 1)' : ' (canın doldu)';
  return `d${hitDice.die} zarı: ${roll}${named ? `, Dayanıklılık ${modifier < 0 ? `−${-modifier}` : `+${modifier}`}` : ''}`
    + ` · ${healing} can yenilendi${limit} · ${hitDice.remaining} / ${hitDice.total} zar kaldı`;
}
