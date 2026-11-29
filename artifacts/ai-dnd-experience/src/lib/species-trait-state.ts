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

// D-154: the server opens a Hit Dice window when a Short Rest finishes and reports it in effects.hit_dice.
export function readHitDiceOffer(effects: Record<string, unknown> | undefined): HitDiceOffer | null {
  const raw = effects?.hit_dice as Record<string, unknown> | undefined;
  if (!raw || typeof raw !== 'object') return null;
  const { die, remaining, total, can_spend: canSpend } = raw;
  if (canSpend !== true || typeof die !== 'number' || typeof remaining !== 'number' || typeof total !== 'number' || remaining <= 0) return null;
  return { die, remaining, total };
}

// The server keeps the window open only in the second the rest finished, out of combat, with the same Hit Points; mirror that against the live state.
export function hitDiceWindowStillOpen(offered: GameState | undefined, now: GameState): boolean {
  if (!offered || now.combat.active || offered.combat.active) return false;
  return offered.character.current_hp === now.character.current_hp
    && JSON.stringify(offered.campaign_time) === JSON.stringify(now.campaign_time);
}

export function hitDiceReceiptText(effects: Record<string, unknown> | undefined): string | null {
  const hitDice = effects?.hit_dice as Record<string, unknown> | undefined;
  const roll = Array.isArray(effects?.dice) ? effects.dice[0] : undefined;
  if (!hitDice || typeof roll !== 'number' || typeof effects?.healing !== 'number') return null;
  return `d${hitDice.die} zarı: ${roll} · ${effects.healing} can yenilendi · ${hitDice.remaining} / ${hitDice.total} zar kaldı`;
}
