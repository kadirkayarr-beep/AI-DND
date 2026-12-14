import type { SkillCheckResult } from '@workspace/api-client-react';
import { beceriAdi } from '@/lib/kitap-hikaye';
import './skill-check-result.css';

const ABILITY_ABBREVIATIONS: Partial<Record<SkillCheckResult['ability'], string>> = {
  strength: 'KUV',
  dexterity: 'ÇEV',
  constitution: 'DAY',
  intelligence: 'ZEK',
  wisdom: 'BİL',
  charisma: 'KAR',
};

const DIFFICULTY_LABELS: Partial<Record<SkillCheckResult['difficulty'], string>> = {
  easy: 'Kolay',
  medium: 'Orta',
  hard: 'Zor',
  very_hard: 'Çok zor',
  extreme: 'Aşırı zor',
};

function availableNumber(value: unknown): number | undefined {
  return typeof value === 'number' && Number.isFinite(value) ? value : undefined;
}

function signed(value: number) {
  return value > 0 ? `+${value}` : String(value);
}

/**
 * The whole check as the engine recorded it: both dice with the kept one marked, the roll modes, modifiers, total,
 * difficulty and outcome. The margin note (kitap/zar-notu.tsx) opens it; nothing here is computed or guessed.
 */
export function SkillCheckResultCard({ result }: { result: SkillCheckResult }) {
  const skillLabel = beceriAdi(result);
  const outcomeLabel = result.outcome === 'success' ? 'Başarılı' : result.outcome === 'failure' ? 'Başarısız' : null;
  const d20 = availableNumber(result.d20);
  const total = availableNumber(result.total);
  const abilityModifier = availableNumber(result.ability_modifier);
  const proficiencyModifier = availableNumber(result.proficiency_modifier);
  const totalModifier = availableNumber(result.total_modifier);
  const abilityLabel = ABILITY_ABBREVIATIONS[result.ability];
  const primalKnowledge = result.check_feature === 'primal_knowledge' && result.ability === 'strength'
    && result.original_ability && ABILITY_ABBREVIATIONS[result.original_ability];
  const featureAbilityLabel = primalKnowledge ? 'Kuvvet (Primal Knowledge)' : null;
  const tacticalMind = result.check_feature === 'tactical_mind' ? availableNumber(result.tactical_mind_roll) : undefined;
  const difficultyBase = DIFFICULTY_LABELS[result.difficulty];
  const dc = availableNumber(result.dc);
  const difficultyLabel = difficultyBase && dc !== undefined ? `${difficultyBase}, DC ${dc}` : difficultyBase;
  const rolls = Array.isArray(result.d20_rolls)
    ? result.d20_rolls.map(availableNumber).filter((roll): roll is number => roll !== undefined)
    : [];
  // The die the engine kept is d20; with two equal dice one is marked.
  const kept = d20 === undefined ? -1 : rolls.indexOf(d20);
  const rollModes = [
    result.advantage === true ? 'Avantaj' : null,
    result.disadvantage === true ? 'Dezavantaj' : null,
  ].filter((mode): mode is string => mode !== null);

  return (
    <div className="skill-check-result" role="group" aria-label={`${skillLabel} zar kontrolü`} data-testid="skill-check-result">
      {rolls.length > 0 && <div className="skill-check-result__dice-rolls" aria-label={`Atılan zarlar: ${rolls.join(', ')}`}>
        <span className="skill-check-result__detail-label">Atılan zarlar</span>
        <span className="skill-check-result__dice-list">
          {rolls.map((roll, index) => index === kept
            ? <span className="skill-check-result__die skill-check-result__die--kept" key={`${roll}-${index}`}>{roll}<span className="sr-only"> (tutulan)</span></span>
            : <span className="skill-check-result__die" key={`${roll}-${index}`}>{roll}</span>)}
        </span>
      </div>}
      {rollModes.length > 0 && <p className="skill-check-result__roll-context">{rollModes.join(' · ')}</p>}
      {featureAbilityLabel && <p className="skill-check-result__roll-context" data-testid="skill-check-primal-knowledge">{featureAbilityLabel} · Asıl yetenek: {primalKnowledge}</p>}
      {tacticalMind !== undefined && <p className="skill-check-result__roll-context">Tactical Mind +{tacticalMind}</p>}
      {result.expertise === true && <p className="skill-check-result__roll-context">Uzmanlık</p>}
      <dl className="skill-check-result__roll">
        {d20 !== undefined && <div><dt>Kullanılan D20</dt><dd>{d20}</dd></div>}
        {abilityModifier !== undefined && abilityLabel && <div><dt>Yetenek · {featureAbilityLabel ?? abilityLabel}</dt><dd>{signed(abilityModifier)}</dd></div>}
        {proficiencyModifier !== undefined && <div><dt>Yeterlilik bonusu</dt><dd>{signed(proficiencyModifier)}</dd></div>}
        {totalModifier !== undefined && <div><dt>Toplam bonus</dt><dd>{signed(totalModifier)}</dd></div>}
        {total !== undefined && <div className="skill-check-result__total"><dt>Toplam</dt><dd>{total}</dd></div>}
        {difficultyLabel && <div><dt>Zorluk</dt><dd>{difficultyLabel}</dd></div>}
        <div><dt>Sonuç</dt><dd>{outcomeLabel ?? 'Sonuç bilgisi yok'}</dd></div>
      </dl>
    </div>
  );
}
