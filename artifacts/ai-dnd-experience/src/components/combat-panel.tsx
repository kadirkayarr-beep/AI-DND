import { TR_TERMS, term, termTitle, type TermKey } from '@/lib/tr-terms';
import type { CombatTurnResult, GameState } from '@workspace/api-client-react';
import { SpeciesTraitControls, speciesEffectText } from './species-trait-controls';
import { DeathRecoveryControls } from './death-recovery-controls';
import { spellLabel } from '@/lib/spell-names';
import './combat-panel.css';

export interface CombatLogEntry {
  id: string;
  turnIndex: number;
  result: CombatTurnResult;
  /** D-140: the server's read-time undo mark (receipt-backed), shown like an undone story turn. */
  undone?: boolean;
}

type AttackResult = CombatTurnResult;

function hasValue(value: unknown): value is string | number | boolean {
  return value !== undefined && value !== null;
}

function percentage(current: number, maximum: number): number {
  if (maximum <= 0) return 0;
  return Math.max(0, Math.min(100, (current / maximum) * 100));
}

export function combatStatusLabel(value: string | null | undefined): string | undefined {
  if (value === 'active') return 'Ayakta';
  if (value === 'unconscious') return 'Bilinçsiz';
  if (value === 'dead') return 'Ölü';
  if (value === 'defeated') return 'Etkisiz';
  if (value === 'surrendered') return 'Teslim oldu';
  return value ?? undefined;
}

function outcomeLabel(value: string | undefined): string | undefined {
  if (!value) return undefined;
  const labels: Record<string, string> = {
    critical_hit: 'Kritik isabet',
    hit: 'İsabet',
    miss: 'Iskaladı',
    invalid_target: 'Hedef seçilemedi',
    no_target: 'Hedef bulunamadı',
    target_mismatch: 'Seçilen hedef uyuşmuyor',
    no_weapon: 'Kullanılabilir silah yok',
    ambiguous_target: 'Bir hedef seç',
    player_unconscious: 'Karakter bilincini kaybetti',
    enemy_turn_resolved: 'Rakip hamlesini yaptı',
    out_of_turn: 'Sıra sende değil',
    success: 'Başarılı',
    failure: 'Başarısız',
    natural_1: 'Doğal 1',
    stable: 'Sabit',
    revived: 'Canlandı',
    dead: 'Öldü',
    rolled_back: 'Çatışma öncesine dönüldü',
    saved: 'Kurtuldu',
    failed_save: 'Kurtulamadı',
    automatic_hit: 'Otomatik isabet',
    healed: 'İyileşti',
    no_slot: 'Yuva yok',
    not_known: 'Büyü bilinmiyor',
    invalid_class: 'Sınıf kullanamaz',
    invalid_level: 'Seviye yetmiyor',
    unsupported: 'Büyü kullanılamıyor',
    unknown_spell: 'Büyü anlaşılmadı',
  };
  return labels[value] ?? value;
}

function actionLabel(value: string | undefined): string | undefined {
  if (value === 'monster_dodge') return 'Savunmaya geçti';
  if (value === 'monster_flee_declared') return 'Geri çekildi';
  if (value === 'monster_dash') return 'Hızla ilerledi';
  if (value === 'monster_disengage') return 'Yakın dövüşten ayrıldı';
  if (value === 'monster_parley_proposed') return 'Konuşmayı önerdi';
  if (value === 'monster_surrender_proposed') return 'Teslim olmayı önerdi';
  if (value === 'attack') return 'Saldırı';
  if (value === 'cast') return 'Büyü';
  if (value === 'enemy_attack') return 'Karşı saldırı';
  if (value === 'death_save') return 'Otomatik ölüm kurtarma zarı';
  return value;
}

/**
 * Why a fight ended, for the engine's reasons (combat_lifecycle.py, monster_combat.py, game_parts). A reason without a
 * line here says nothing, so no raw id reaches the player: "Çatışma sona erdi" already stands beside it.
 */
function endReasonLabel(value: string | null | undefined): string | undefined {
  if (value === 'target_defeated') return 'Rakip etkisiz hale getirildi';
  if (value === 'player_defeated') return 'Karakter bilinç kaybetti';
  if (value === 'player_dead') return 'Karakter öldü';
  if (value === 'player_stable') return 'Karakter sabit ve bilinçsiz';
  if (value === 'combat_ended') return 'Çatışma sonlandırıldı';
  if (value === 'player_fled') return 'Karakter çatışmadan kaçtı';
  if (value === 'stood_down') return 'Karakter kavgayı yatıştırdı';
  if (value === 'location_changed') return 'Karakter çatışma yerinden ayrıldı';
  if (value === 'parley_accepted') return 'Taraflar anlaştı';
  if (value === 'opponents_relocated') return 'Rakipler çatışma yerinde değil';
  if (value === 'participants_left') return 'Rakipler çatışmadan ayrıldı';
  return undefined;
}

/** The roll a spell made; a kind without a line here is left out. */
function spellRollLabel(value: string | null | undefined): string | undefined {
  if (value === 'attack') return 'büyü saldırısı';
  if (value === 'save') return 'kurtarma zarı';
  return undefined;
}

function deathModeLabel(mode: GameState['death_state']['mode']): string {
  if (mode === 'PERMADEATH') return 'Gerçek ölüm';
  if (mode === 'IRONMAN') return 'Ironman';
  return 'Normal';
}

function deathStatusLabel(status: GameState['death_state']['status']): string {
  if (status === 'unconscious') return 'Bilinçsiz';
  if (status === 'stable') return 'Sabit, bilinçsiz';
  if (status === 'dead') return 'Ölü';
  return 'Ayakta';
}

function outcomeMarkers(result: AttackResult): string[] {
  const markers: string[] = [];
  if (result.critical === true || result.outcome === 'critical_hit') markers.push('CRITICAL');
  if (
    result.outcome !== 'healed'
    && (result.success === true || result.outcome === 'hit' || result.outcome === 'critical_hit')
  ) markers.push('HIT');
  if (result.outcome === 'miss') markers.push('MISS');

  return [...new Set(markers)];
}

const OUTCOME_LABELS: Record<string, string> = {
  CRITICAL: 'Kritik',
  HIT: 'İsabet',
  MISS: 'Iska',
};

function participantName(participant: string, state: GameState): string {
  if (participant === 'player' || participant === 'character' || participant === state.character.name) {
    return state.character.name;
  }

  // The combat record first: the dead leave state.npcs, but keep their place in the order.
  return state.combat.participant_records?.find((record) => record.id === participant)?.name
    ?? state.npcs.find((npc) => npc.id === participant)?.name ?? participant;
}

function HealthMetric({
  current,
  maximum,
  testId,
  label = 'Can',
}: {
  current: number | null | undefined;
  maximum: number | null | undefined;
  testId: string;
  label?: string;
}) {
  if (!hasValue(current) || !hasValue(maximum) || typeof current !== 'number' || typeof maximum !== 'number') return null;

  return (
    <div className="combat-health" data-testid={testId}>
      <div className="combat-metric-label">
        <span>{label}</span>
        <strong>{current} / {maximum}</strong>
      </div>
      <div className="combat-health-track" aria-hidden="true">
        <span className="combat-health-fill" style={{ width: `${percentage(current, maximum)}%` }} />
      </div>
    </div>
  );
}

function StatusLine({ value, testId }: { value: string | null | undefined; testId: string }) {
  if (!value) return null;

  return (
    <div className="combat-status-line" data-testid={testId}>
      <span>Durum</span>
      <strong>{combatStatusLabel(value)}</strong>
    </div>
  );
}

function CombatantCard({
  participantId,
  kind,
  name,
  currentHp,
  maxHp,
  armorClass,
  status,
  isCurrentActor,
}: {
  participantId: string;
  kind: 'player' | 'opponent';
  name: string;
  currentHp: number | null | undefined;
  maxHp: number | null | undefined;
  armorClass: number | null | undefined;
  status?: string | null;
  isCurrentActor: boolean;
}) {
  const isPlayer = kind === 'player';
  const testPrefix = isPlayer ? 'combat-player' : `combat-opponent-${participantId}`;

  return (
    <article className={`combat-combatant combat-combatant-${kind} ${isCurrentActor ? 'combat-combatant-current' : ''}`} data-testid={testPrefix}>
      <div className="combat-combatant-heading">
        <span className="combat-overline">{isPlayer ? 'Yolcu' : isCurrentActor ? 'Sıradaki rakip' : 'Rakip'}</span>
        <span className="combat-combatant-mark" aria-hidden="true">{isPlayer ? 'P' : 'T'}</span>
      </div>
      <h3 data-testid={`${testPrefix}-name`}>{name}</h3>
      {isCurrentActor && <span className="combat-current-actor" data-testid={`combat-current-actor-${participantId}`}>Sıra onda</span>}
      <HealthMetric current={currentHp} maximum={maxHp} testId={`${testPrefix}-hp`} />
      <div className="combat-combatant-metrics">
        {hasValue(armorClass) && (
          <div className="combat-small-metric" data-testid={`${testPrefix}-ac`}>
            <span>Zırh</span>
            <strong>{armorClass}</strong>
          </div>
        )}
        <StatusLine value={status} testId={`${testPrefix}-status`} />
      </div>
    </article>
  );
}

function RollMetric({
  label,
  value,
  testId,
}: {
  label: string;
  value: number | undefined;
  testId: string;
}) {
  if (!hasValue(value)) return null;

  return (
    <div className="combat-roll-metric" data-testid={testId}>
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}

const CONCENTRATION_END_REASONS: Record<string, string> = {
  incapacitated: 'bilincini yitirdin',
  duration_ended: 'süresi doldu',
  combat_ended: 'çatışma bitti',
};

// D-065 (D-052): the player's Concentration after this hit, as the engine's own save returned it; nothing is inferred.
function concentrationText(check: NonNullable<AttackResult['concentration_check']>): string {
  const spell = spellLabel(check.spell_id);
  if (check.reason) return `Konsantrasyon bitti · ${spell} · ${CONCENTRATION_END_REASONS[check.reason] ?? 'sona erdi'}`;
  const save = hasValue(check.total) && hasValue(check.dc) ? ` · Kurtarma ${check.total} / DC ${check.dc}` : '';
  const bless = hasValue(check.bless_roll) ? ` · Kutsama zarı +${check.bless_roll}` : '';
  return `Konsantrasyon ${check.kept ? 'korundu' : 'bozuldu'} · ${spell}${save}${bless}`;
}

const ROLL_MODE_LABELS: Record<string, string> = { advantage: 'Avantaj', disadvantage: 'Dezavantaj' };
// The reasons the engine records for damage that is not the plain sum of its dice; a reason not listed here is never guessed.
const DAMAGE_ADJUSTMENT_LABELS: Record<string, string> = {
  flat_reduction: 'hasar azaltma', immunity: 'bağışıklık', resistance: 'direnç', vulnerability: 'zayıflık',
};

function signed(value: number): string {
  return value < 0 ? `−${Math.abs(value)}` : `+${value}`;
}

// A plain number with the same typographic minus as signed(), so a negative total reads like its modifier.
function minusSign(value: number): string {
  return value < 0 ? `−${Math.abs(value)}` : String(value);
}

/** The d20s the engine rolled (two with Avantaj / Dezavantaj, the kept one marked), its damage dice and its save. */
function DiceNotes({ result, prefix }: { result: AttackResult; prefix: string }) {
  const mode = result.attack_roll_mode === 'advantage' || result.attack_roll_mode === 'disadvantage' ? result.attack_roll_mode : undefined;
  const rolls = (result.attack_rolls ?? []).filter((roll) => typeof roll === 'number');
  const keptAt = rolls.indexOf(result.attack_roll as number);
  const dice = (result.damage_rolls ?? []).filter((roll) => typeof roll === 'number');
  const modifier = typeof result.damage_modifier === 'number' ? result.damage_modifier : undefined;
  const sum = dice.reduce((total, roll) => total + roll, 0) + (modifier ?? 0);
  const reasons = (result.damage_adjustments ?? []).map((reason) => DAMAGE_ADJUSTMENT_LABELS[reason]);
  const reasonsKnown = reasons.length > 0 && reasons.every((label) => label !== undefined);
  const damageEnd = typeof result.damage !== 'number' ? ''
    : sum === result.damage ? ` = ${result.damage}`
    : reasonsKnown ? ` = ${sum}, ${reasons.join(' + ')}: ${result.damage}` : undefined;
  const saved = typeof result.save_roll === 'number';
  const saveParts = saved ? [
    `d20 ${result.save_roll}`,
    ...(typeof result.save_total === 'number' ? [`toplam ${result.save_total}`] : []),
    ...(typeof result.save_dc === 'number' ? [`zorluk ${result.save_dc}`] : []),
  ] : [];

  return (
    <>
      {mode && rolls.length === 2 && (
        <div className="combat-dice-note" data-testid={`${prefix}-d20s`}>
          {ROLL_MODE_LABELS[mode]}:{' '}
          {rolls.map((roll, index) => (
            <span key={index}>
              {index > 0 && ' · '}
              {index === keptAt ? <strong className="combat-d20-kept" data-kept="true">d20 {roll}<span className="sr-only"> (tutulan)</span></strong> : <span>d20 {roll}</span>}
            </span>
          ))}
        </div>
      )}
      {dice.length > 0 && damageEnd !== undefined && (
        <div className="combat-dice-note" data-testid={`${prefix}-damage-dice`}>
          {dice.join(' + ')}{modifier ? `, ${signed(modifier)}` : ''}{damageEnd}
          {result.critical === true ? ' · Kritik: zarlar iki katına çıktı' : ''}
        </div>
      )}
      {saved && <div className="combat-dice-note" data-testid={`${prefix}-save`}>Kurtarma: {saveParts.join(', ')}</div>}
    </>
  );
}

function AttackReadout({
  result,
  entryId,
  heading,
  enemy = false,
}: {
  result: AttackResult;
  entryId: string;
  heading: string;
  enemy?: boolean;
}) {
  if (result.action?.startsWith('monster_')) {
    return <div className="combat-roll-block" data-testid={`combat-monster-action-${entryId}`}>
      <div className="combat-result-title">{result.actor_name ?? heading}</div>
      <div className="combat-outcome">{actionLabel(result.action)}
        {result.target_name ? ` · ${result.target_name}` : ''}
        {result.action.includes('proposed') ? ' · Yanıtını bekliyor' : ''}
      </div>
    </div>;
  }
  const markers = outcomeMarkers(result);
  const prefix = `combat-entry-${entryId}${enemy ? '-enemy' : ''}`;
  const hasRollData = [result.attack_roll, result.attack_bonus, result.attack_total, result.target_ac].some(hasValue);
  const hasHpWindow = hasValue(result.target_hp_before) || hasValue(result.target_hp_after);
  const naturalRoll = result.attack_roll === 20 ? 'Doğal 20' : result.attack_roll === 1 ? 'Doğal 1' : undefined;
  const deathResolution = result.death_resolution ?? result.death_save?.death_resolution;
  const spell = 'spell' in result && typeof result.spell === 'string' ? result.spell : undefined;
  const spellRoll = spellRollLabel(result.attack_or_save);

  return (
    <article className={`combat-result-card ${enemy ? 'combat-result-enemy' : ''} ${naturalRoll === 'Doğal 20' ? 'combat-result-critical' : ''} ${naturalRoll === 'Doğal 1' ? 'combat-result-fumble' : ''}`} data-testid={prefix}>
      <div className="combat-result-heading">
        <div>
          <span className="combat-overline">{enemy ? 'Rakibin karşılığı' : 'Hamle sonucu'}</span>
          <h4>{heading}</h4>
        </div>
        <div className="combat-result-side">
          {result.weapon && <span className="combat-weapon">{result.weapon}</span>}
          <span className="combat-result-die" aria-hidden="true">d20</span>
        </div>
      </div>

      {(markers.length > 0 || naturalRoll || result.outcome) && (
        <div className="combat-outcome" data-testid={`${prefix}-outcome`} aria-label="Sonuç">
          {markers.map((marker) => <span className={`combat-outcome-marker combat-outcome-${marker.toLowerCase()}`} key={marker}>{OUTCOME_LABELS[marker]}</span>)}
          {naturalRoll && <span className={`combat-outcome-natural ${naturalRoll === 'Doğal 20' ? 'combat-outcome-natural-critical' : 'combat-outcome-natural-fumble'}`}>{naturalRoll}</span>}
          {result.outcome && <span className="combat-outcome-raw">{outcomeLabel(result.outcome)}</span>}
        </div>
      )}

      {result.action && <div className="combat-action" data-testid={`${prefix}-action`}>{actionLabel(result.action)}</div>}

      {hasRollData && (
        <div className="combat-roll-grid" aria-label="Saldırı değerleri">
          <RollMetric label={naturalRoll ?? 'D20'} value={result.attack_roll ?? undefined} testId={`${prefix}-roll`} />
          <RollMetric label="Bonus" value={result.attack_bonus ?? undefined} testId={`${prefix}-bonus`} />
          <RollMetric label="Toplam" value={result.attack_total ?? undefined} testId={`${prefix}-total`} />
          <RollMetric label="Hedef zırhı" value={result.target_ac ?? undefined} testId={`${prefix}-target-ac`} />
        </div>
      )}

      {spell && (
        <div className="combat-action" data-testid={`${prefix}-spell`}>
          {spellLabel(spell)}
          {spellRoll ? ` · ${spellRoll}` : ''}
          {result.slot_spent === true ? ' · yuva harcandı' : result.slot_spent === false ? ' · yuva harcanmadı' : ''}
        </div>
      )}

      <DiceNotes result={result} prefix={prefix} />

      {hasValue(result.damage) && !(result.outcome === 'healed' && result.damage === 0) && (
        <div className="combat-damage" data-testid={`${prefix}-damage`}>
          <span>Hasar</span>
          <strong>{result.damage}</strong>
        </div>
      )}
      {result.species_effects?.length ? (
        <ul className="combat-species-effects" data-testid={`${prefix}-species-effects`}>
          {result.species_effects.map((effect, index) => (
            <li key={`${prefix}-species-effect-${index}`}>
              {speciesEffectText(effect)}
            </li>
          ))}
        </ul>
      ) : null}

      {hasValue(result.healing) && (
        <div className="combat-damage" data-testid={`${prefix}-healing`}>
          <span>İyileşme</span>
          <strong>{result.healing}</strong>
        </div>
      )}

      {hasHpWindow && (
        <div className="combat-hp-window" data-testid={`${prefix}-hp-window`}>
          {hasValue(result.target_hp_before) && <span>Önce <strong>{result.target_hp_before}</strong></span>}
          {hasValue(result.target_hp_after) && <span>Sonra <strong>{result.target_hp_after}</strong></span>}
        </div>
      )}

      {result.concentration_check && (
        <div className="combat-target-status" data-testid={`${prefix}-concentration`}>{concentrationText(result.concentration_check)}</div>
      )}
      {result.target_status && <div className="combat-target-status" data-testid={`${prefix}-target-status`}>{combatStatusLabel(result.target_status)}</div>}
      {result.death_save && (
        <div className="combat-death-save" data-testid={`${prefix}-death-save`}>
          <strong>Ölüm kurtarma zarı · d20: {result.death_save.roll}</strong>
          <span>{outcomeLabel(result.death_save.outcome)}</span>
          {typeof result.death_save.modifier === 'number' && result.death_save.modifier !== 0 && typeof result.death_save.total === 'number' && (
            <small data-testid={`${prefix}-death-save-total`}>d20 {result.death_save.roll}, Tükenmişlik {signed(result.death_save.modifier)} · toplam {minusSign(result.death_save.total)}</small>
          )}
          <small>
            Başarı {result.death_save.successes}/3 · Başarısızlık {result.death_save.failures}/3
          </small>
        </div>
      )}
      {deathResolution && (
        <div className="combat-death-resolution" data-testid={`${prefix}-death-resolution`}>
          {deathResolution.rolled_back
            ? 'Normal mod: çatışma öncesi durum geri yüklendi.'
            : deathResolution.terminal
              ? 'Ironman: karakter öldü ve kampanya sona erdi.'
              : 'Karakter öldü.'}
        </div>
      )}
    </article>
  );
}

function InitiativeStrip({ state }: { state: GameState }) {
  const order = state.combat.initiative_order;
  if (!order?.length) return null;
  const records = state.combat.participant_records ?? [];

  return (
    <section className="combat-initiative" aria-labelledby="combat-initiative-heading">
      <div className="combat-section-heading">
        <span className="combat-overline" id="combat-initiative-heading">Hamle sırası</span>
        <span className="combat-section-note">Önce davranan en üstte</span>
      </div>
      <ol className="combat-initiative-list" data-testid="combat-initiative">
        {order.map((participant, index) => {
          const counted = records.find((record) => record.id === participant)?.initiative;
          return (
          <li className={`combat-initiative-item ${state.combat.current_actor_id === participant ? 'combat-initiative-current' : ''}`} key={`${participant}-${index}`} data-testid={`combat-initiative-${index}`} aria-current={state.combat.current_actor_id === participant ? 'step' : undefined}>
            <span className="combat-initiative-index">{String(index + 1).padStart(2, '0')}</span>
            <span>{participantName(participant, state)}</span>
            {typeof counted === 'number' && (
              <span className="combat-initiative-total" data-testid={`combat-initiative-total-${index}`}>{counted}</span>
            )}
          </li>
          );
        })}
      </ol>
    </section>
  );
}

function isTermKey(value: string): value is TermKey {
  return Object.prototype.hasOwnProperty.call(TR_TERMS, value);
}

// A step that is not an attack never reads as one (D-147): a spell names itself.
function otherStepText(kind: string, step: Record<string, unknown>): string {
  const result = step.result !== null && typeof step.result === 'object' ? step.result as Record<string, unknown> : {};
  if (kind === 'magic') {
    const spell = typeof result.spell_id === 'string' ? ` · ${spellLabel(result.spell_id)}` : '';
    const healing = typeof result.healing === 'number' && result.healing > 0 ? ` · +${result.healing} can` : '';
    return `Büyü${spell}${healing}`;
  }
  if (kind === 'end_concentration') return 'Konsantrasyon bırakıldı';
  if (isTermKey(kind)) return `${term(kind)} çözüldü`;
  return 'Hamle çözüldü';
}

function undoneMark(entry: CombatLogEntry) {
  return entry.undone ? <span className="transcript-undone-label" data-testid={`combat-log-entry-${entry.id}-undone`}>Geri alındı</span> : null;
}

function EntryCard({ entry }: { entry: CombatLogEntry }) {
  const result = entry.result;
  const entryClass = entry.undone ? 'combat-entry transcript-undone' : 'combat-entry';
  if (result.action === 'action_economy') {
    return <div className={entryClass} data-testid={`combat-log-entry-${entry.id}`}>
      <div className="combat-entry-index">{String(entry.turnIndex).padStart(2, '0')}</div>
      <div className="combat-entry-body">
        {undoneMark(entry)}
        {(result.economy_steps ?? []).map((step, index, steps) => {
          const kind = typeof step.kind === 'string' ? step.kind : 'hamle';
          const monkStrike = step.result !== null && typeof step.result === 'object' && 'attack' in step.result ? step.result.attack : null;
          const rawAttack = kind === 'attack' ? step.result : kind === 'react' ? step.response : monkStrike;
          const attack = rawAttack !== null && typeof rawAttack === 'object' && 'action' in rawAttack && rawAttack.action === 'attack'
            ? rawAttack as AttackResult : null;
          const cleaveRaw = attack !== null ? (attack as { cleave_attack?: unknown }).cleave_attack : null;
          const cleave = cleaveRaw !== null && typeof cleaveRaw === 'object' ? cleaveRaw as AttackResult : null;
          const npcAttacks = Array.isArray(step.enemy_actions) ? step.enemy_actions : [];
          return <div key={index}>
            <div className="combat-event" title={kind === 'move' ? termTitle('feet') : kind === 'dash' ? [termTitle('dash'), termTitle(step.resource === 'bonus' ? 'bonus_action' : 'action'), termTitle('feet')].join(' / ') : kind === 'ready' ? termTitle('ready') + ' / ' + termTitle('action') : kind === 'react' ? termTitle('ready') + ' / ' + termTitle('reaction') : kind === 'decline_reaction' ? termTitle('reaction') : kind === 'end_turn' || kind === 'species' ? undefined : kind === 'attack' || kind === 'continue_attack' ? termTitle('attack') + ' / ' + termTitle('action') : isTermKey(kind) ? termTitle(kind) : undefined}>{kind === 'move' ? `Hareket · ${String(step.distance_ft)} fit · maliyet ${String(step.movement_cost_ft)} fit`
              : kind === 'dash' ? `${term('dash')} · ${step.resource === 'bonus' ? term('bonus_action') : term('action')} · +${String(step.movement_added_ft)} fit`
              : kind === 'ready' ? (term('ready') + " " + term('action') + " hazırlandı")
              : kind === 'end_turn' ? 'Tur tamamlandı'
              : kind === 'decline_reaction' ? (term('reaction') + " fırsatı atlandı")
              : kind === 'species' ? 'Tür yeteneği çözüldü'
              : kind === 'react' ? (term('ready') + " " + term('reaction') + " çözüldü")
              : kind === 'attack' || kind === 'continue_attack' ? (term('attack') + " " + term('action') + " çözüldü")
              : otherStepText(kind, step)}</div>
            {kind === 'magic' && steps.findIndex((other) => other.kind === 'magic') === index && (
              <DiceNotes result={result} prefix={`combat-entry-${entry.id}-${index}`} />
            )}
            {attack !== null && <AttackReadout result={attack} entryId={`${entry.id}-${index}`} heading="Saldırının sonucu" />}
            {cleave !== null && <AttackReadout result={cleave} entryId={`${entry.id}-${index}-cleave`} heading="Biçme saldırısı" />}
            {npcAttacks.map((npcAttack, npcIndex) => <AttackReadout key={npcIndex}
              result={npcAttack as AttackResult} entryId={`${entry.id}-${index}-${npcIndex}`} heading="Rakibin saldırısı" enemy />)}
          </div>;
        })}
      </div>
    </div>;
  }
  const enemyActions = result.enemy_actions?.length
    ? result.enemy_actions
    : result.enemy_action
      ? [result.enemy_action]
      : [];
  const target = result.target_name ? ` · ${result.target_name}` : '';
  const heading = result.action ? `${actionLabel(result.action)}${target}` : result.target_name ?? 'Yapılan hamle';
  const endReason = endReasonLabel(result.end_reason);

  return (
    <div className={entryClass} data-testid={`combat-log-entry-${entry.id}`}>
      <div className="combat-entry-index" aria-hidden="true">{String(entry.turnIndex).padStart(2, '0')}</div>
      <div className="combat-entry-body">
        {undoneMark(entry)}
        {result.combat_started && <div className="combat-event combat-event-started" data-testid={`combat-log-entry-${entry.id}-started`}>Çatışma başladı</div>}
        <AttackReadout result={result} entryId={entry.id} heading={heading} />
        {enemyActions.map((enemyAction, index) => (
          <AttackReadout
            key={`${entry.id}-enemy-${index}`}
            result={enemyAction}
            entryId={`${entry.id}-enemy-${index}`}
            heading={`${enemyAction.actor_name ?? 'Rakip'} · ${enemyAction.target_name ?? 'oyuncu'}`}
            enemy
          />
        ))}
        {result.combat_ended && (
          <div className="combat-event combat-event-ended" data-testid={`combat-log-entry-${entry.id}-ended`}>
            <span>Çatışma sona erdi</span>
            {endReason && <strong>{endReason}</strong>}
          </div>
        )}
      </div>
    </div>
  );
}

export function CombatPanel({
  state,
  entries,
  sessionId,
  campaignId,
  onDeathMove,
  sending,
}: {
  state: GameState;
  entries: CombatLogEntry[];
  sessionId: string;
  campaignId?: string;
  onDeathMove?: (message: string) => void;
  sending?: boolean;
}) {
  const active = Boolean(state.combat.active);
  const latest = entries[entries.length - 1]?.result;
  // An action-economy receipt carries no closure fields; the fight it belongs to is read from canonical state (D-147).
  const ended = !active && (latest?.combat_ended === true || (
    latest?.action === 'action_economy' && Boolean(latest.combat_id)
    && latest.combat_id === state.combat.combat_id && Boolean(state.combat.end_reason)
  ));
  const endReason = endReasonLabel(latest?.end_reason ?? (ended ? state.combat.end_reason : null));
  const combatants = state.combat.participant_records ?? [];
  const currentActorName = combatants.find(
    (participant) => participant.id === state.combat.current_actor_id,
  )?.name;
  const death = state.death_state;

  return (
    <section className={`combat-panel ${active ? 'combat-panel-active' : ''}`} data-testid="panel-combat">
      <SpeciesTraitControls key={campaignId || sessionId} state={state} sessionId={sessionId} campaignId={campaignId} />
      <DeathRecoveryControls state={state} sessionId={sessionId} campaignId={campaignId} onSend={onDeathMove} sending={sending} />
      <header className="combat-panel-header">
        <div>
          <span className="combat-overline">Karşılaşmanın seyri</span>
          <h2>Çatışma</h2>
        </div>
        <div className={`combat-state-seal combat-state-${ended ? 'ended' : active ? 'active' : 'idle'}`} data-testid="combat-status">
          <span className="combat-seal-dot" aria-hidden="true" />
          {ended ? 'Sona erdi' : active ? 'Sürüyor' : 'Pasif'}
        </div>
      </header>

      {(death.status !== 'active' || death.last_death_save) && (
        <aside className="combat-death-state" data-testid="death-state-panel" aria-live="polite">
          <div>
            <span className="combat-overline">{deathModeLabel(death.mode)} · Ölüm kurtarma</span>
            <strong>{deathStatusLabel(death.status)}</strong>
          </div>
          {(death.status === 'unconscious' || death.status === 'stable') && (
            <span>Başarı {death.successes}/3 · Başarısızlık {death.failures}/3</span>
          )}
          {death.terminal && <span>Kampanya sona erdi.</span>}
        </aside>
      )}

      {ended ? (
        <div className="combat-ended-state" data-testid="combat-ended-state">
          <span className="combat-overline">Son an</span>
          <strong>Çatışma sona erdi.</strong>
            {endReason && <span data-testid="combat-end-reason">{endReason}</span>}
        </div>
      ) : active ? (
        <>
          <div className="combat-round-line">
            <span>Kılıçlar çekildi</span>
            {typeof state.combat.round === 'number' && <strong data-testid="combat-round">Tur {state.combat.round}</strong>}
            {currentActorName && <strong data-testid="combat-turn-owner">Sıra: {currentActorName}</strong>}
          </div>
          <div className="combat-combatants">
            {combatants.map((participant) => (
              <CombatantCard
                key={participant.id}
                participantId={participant.id}
                kind={participant.kind === 'player' ? 'player' : 'opponent'}
                name={participant.name}
                currentHp={participant.current_hp}
                maxHp={participant.max_hp}
                armorClass={participant.armor_class}
                status={participant.status}
                isCurrentActor={participant.is_current_actor}
              />
            ))}
          </div>
          <InitiativeStrip state={state} />
        </>
      ) : (
        <div className="combat-idle-state" data-testid="combat-idle-state">
          <span className="combat-die" aria-hidden="true"><i /><i /><i /></span>
          <div>
            <strong>Çatışma yok</strong>
            <span>Yeni bir karşılaşmada zarların ve hamlelerin izi burada belirecek.</span>
          </div>
        </div>
      )}

      {entries.length > 0 && (
        <section className="combat-log" aria-labelledby="combat-log-heading" aria-live="polite">
          <div className="combat-section-heading">
            <span className="combat-overline" id="combat-log-heading">Çatışmanın izleri</span>
            <span className="combat-section-note">Atılan zarlar, isabetler ve karşı hamleler</span>
          </div>
          <div className="combat-log-list">
            {entries.map((entry) => <EntryCard entry={entry} key={entry.id} />)}
          </div>
        </section>
      )}
    </section>
  );
}
