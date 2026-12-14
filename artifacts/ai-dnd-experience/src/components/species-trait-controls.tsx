import { speciesLabel } from '@/lib/campaign-presentation';
import { term, termTitle } from '@/lib/tr-terms';
import { breathAttackLeft, breathTargets, hitDiceReceiptText } from '@/lib/species-trait-state';
import { useSpeciesAction } from '@/lib/use-species-action';
import { SpeciesActionStatus } from '@/components/species-action-status';
import { useState } from 'react';
import { readFighterProjection } from '@/components/fighter-controls';
import { readPaladinProjection } from '@/components/paladin-controls';
import { playerAbilityMessage } from '@/lib/campaign-presentation';
import type {
  GameState,
  SpeciesTraitActionInput,
} from '@workspace/api-client-react';

const ANCESTRIES = [
  { id: 'cloud', label: 'Bulut Devi' },
  { id: 'fire', label: 'Ateş Devi' },
  { id: 'frost', label: 'Ayaz Devi' },
  { id: 'hill', label: 'Tepe Devi' },
  { id: 'stone', label: 'Taş Devi' },
  { id: 'storm', label: 'Fırtına Devi' },
] as const;

// D-233: PHB 2024 Draconic Ancestors; the server owns the damage type, the save and the uses.
const DRAGONS = [
  { id: 'black', label: 'Kara Ejderha · asit' },
  { id: 'blue', label: 'Mavi Ejderha · yıldırım' },
  { id: 'brass', label: 'Pirinç Ejderha · ateş' },
  { id: 'bronze', label: 'Bronz Ejderha · yıldırım' },
  { id: 'copper', label: 'Bakır Ejderha · asit' },
  { id: 'gold', label: 'Altın Ejderha · ateş' },
  { id: 'green', label: 'Yeşil Ejderha · zehir' },
  { id: 'red', label: 'Kızıl Ejderha · ateş' },
  { id: 'silver', label: 'Gümüş Ejderha · soğuk' },
  { id: 'white', label: 'Beyaz Ejderha · soğuk' },
] as const;

const BREATH_SHAPES = [
  { id: 'cone', label: '15 fit koni' },
  { id: 'line', label: '30 fit hat' },
] as const;

const REVELATION_FORMS = [
  { id: 'heavenly_wings', label: 'Göksel Kanatlar' },
  { id: 'inner_radiance', label: 'İçsel Işıltı' },
  { id: 'necrotic_shroud', label: 'Nekrotik Örtü' },
] as const;

const TRAIT_LABELS: Record<string, string> = {
  healing_hands: 'Şifa Veren Eller',
  celestial_revelation: 'Göksel Tecelli',
  large_form: 'Büyük Biçim',
  adrenaline_rush: 'Adrenalin Patlaması',
  cloud_jaunt: 'Bulut Devi Işınlanması',
  fire_giant_ancestry: 'Ateş Devi kökeni',
  frost_giant_ancestry: 'Ayaz Devi kökeni',
  hill_giant_ancestry: 'Tepe Devi kökeni',
  stone_giant_ancestry: 'Taş Devi kökeni',
  storm_giant_ancestry: 'Fırtına Devi kökeni',
  relentless_endurance: 'Amansız Dayanıklılık',
  celestial_resistance: 'Göksel Direnç',
  inner_radiance: 'İçsel Işıltı',
};

const DAMAGE_LABELS: Record<string, string> = {
  cold: 'soğuk',
  fire: 'ateş',
  necrotic: 'nekrotik',
  radiant: 'ışık',
  thunder: 'gök gürültüsü',
};

export function speciesEffectText(effect: Record<string, unknown>): string {
  const trait = typeof effect.trait === 'string'
    ? TRAIT_LABELS[effect.trait] ?? effect.trait
    : 'Tür etkisi';
  const details: string[] = [];
  if (typeof effect.damage === 'number') {
    const damageType = typeof effect.damage_type === 'string'
      ? DAMAGE_LABELS[effect.damage_type] ?? effect.damage_type
      : '';
    details.push(`${effect.damage} ${damageType} hasarı`);
  }
  if (typeof effect.damage_reduced === 'number') {
    details.push(`${effect.damage_reduced} hasar azaltıldı`);
  }
  if (typeof effect.healing === 'number') {
    details.push(`${effect.healing} can yenilendi`);
  }
  if (typeof effect.push_ft === 'number') {
    details.push(`${effect.push_ft} fit itme`);
  }
  if (effect.knocked_prone === true) details.push('hedef yere düştü');
  if (effect.frightened === true) details.push('hedef korktu');
  if (effect.expired === true) details.push('etkisi sona erdi');
  if (effect.current_hp === 1) details.push('1 can puanında ayakta kaldı');
  return details.length ? `${trait}: ${details.join(' · ')}` : trait;
}

export function SpeciesTraitControls({
  state,
  sessionId,
  campaignId,
}: {
  state: GameState;
  sessionId: string;
  campaignId?: string;
}) {
  const [selectedForm, setSelectedForm] =
    useState<SpeciesTraitActionInput['form']>('heavenly_wings');
  const [selectedAncestry, setSelectedAncestry] =
    useState<SpeciesTraitActionInput['ancestry']>('cloud');
  const [selectedDragon, setSelectedDragon] =
    useState<SpeciesTraitActionInput['draconic_ancestry']>('red');
  const [selectedShape, setSelectedShape] =
    useState<SpeciesTraitActionInput['shape']>('cone');
  const [selectedBreathTarget, setSelectedBreathTarget] = useState<string>('');
  const action = useSpeciesAction(sessionId, campaignId);
  const { sending, retryInput, feedback, send } = action;

  const character = state.character;
  const traits = character.species_trait_state;
  const species = character.species ?? character.race;
  const inCombat = state.combat.active;
  const fighter = readFighterProjection(character.fighter);
  const paladin = readPaladinProjection(character.paladin);
  const layAmount = Math.min(paladin?.lay_on_hands.pool_remaining ?? 0, character.max_hp - character.current_hp);
  const isPlayerTurn = !inCombat || (
    state.combat.current_actor_id === 'player'
    && state.combat.participant_records.find((item) => item.id === 'player')
      ?.primary_action_available === true
  );
  const notBusy = !sending && !retryInput;
  const ancestryLabel = ANCESTRIES.find(
    (ancestry) => ancestry.id === character.giant_ancestry,
  )?.label;
  const currentAncestryHasAttackEffect = [
    'fire',
    'frost',
    'hill',
    'stone',
    'storm',
  ].includes(character.giant_ancestry ?? '');

  return (
    <section className="species-traits" aria-labelledby="species-traits-heading" data-testid="panel-species-traits">
      <div className="species-traits-heading">
        <div>
          <span className="combat-overline">Karakterinin kökeni</span>
          <h3 id="species-traits-heading">Tür yetenekleri</h3>
        </div>
        <span className="species-traits-species">{speciesLabel(species)}</span>
      </div>
      <p className="species-trait-feedback" data-testid="species-undo-note">Bu eylemler geri alınamaz; yaptığında önceki turun Geri Al hakkı da kapanır.</p>

      {species === 'Aasimar' && (
        <div className="species-trait-group">
          <div className="species-trait-resource">
            Şifa Veren Eller · {traits?.healing_hands_uses_remaining ?? 0} kullanım
          </div>
          <button
            type="button"
            className="species-trait-button"
            data-testid="species-action-healing-hands"
            disabled={!notBusy || !isPlayerTurn || (traits?.healing_hands_uses_remaining ?? 0) <= 0 || character.current_hp >= character.max_hp}
            onClick={() => send({ action: 'healing_hands' })}
          >
            Şifa Veren Eller kullan
          </button>
          <div className="species-trait-control-row">
            <label className="species-trait-select-label">
              <span>Göksel Tecelli biçimi</span>
              <select
                aria-label="Göksel Tecelli biçimi"
                value={selectedForm ?? 'heavenly_wings'}
                onChange={(event) => setSelectedForm(event.target.value as SpeciesTraitActionInput['form'])}
              >
                {REVELATION_FORMS.map((form) => (
                  <option value={form.id} key={form.id}>{form.label}</option>
                ))}
              </select>
            </label>
            <button
              type="button"
              className="species-trait-button"
              data-testid="species-action-celestial-revelation"
              disabled={!notBusy || !isPlayerTurn || character.level < 3 || (traits?.celestial_revelation_uses_remaining ?? 0) <= 0 || Boolean(traits?.active_celestial_form)}
              onClick={() => send({ action: 'celestial_revelation', form: selectedForm ?? 'heavenly_wings' })}
            >
              Tecelliyi etkinleştir
            </button>
          </div>
          <div className="species-trait-resource">
            Göksel Tecelli · {traits?.celestial_revelation_uses_remaining ?? 0} kullanım
            {traits?.active_celestial_form && ` · ${traits.celestial_revelation_turns_remaining} tur etkin`}
          </div>
        </div>
      )}

      {species === 'Goliath' && (
        <div className="species-trait-group">
          {character.giant_ancestry ? (
            <>
              <div className="species-trait-resource">
                Dev Atası: {ancestryLabel ?? character.giant_ancestry} · {traits?.giant_ancestry_uses_remaining ?? 0} kullanım
              </div>
              {character.giant_ancestry === 'cloud' ? (
                <button
                  type="button"
                  className="species-trait-button"
                  data-testid="species-action-cloud-jaunt"
                  disabled={!notBusy || !isPlayerTurn || (traits?.giant_ancestry_uses_remaining ?? 0) <= 0}
                  onClick={() => send({ action: 'cloud_jaunt' })}
                >
                  Bulut Devi Işınlanması · 30 fit
                </button>
              ) : currentAncestryHasAttackEffect && (
                <button
                  type="button"
                  className="species-trait-button"
                  data-testid="species-action-arm-giant-ancestry"
                  disabled={!notBusy || (traits?.giant_ancestry_uses_remaining ?? 0) <= 0}
                  onClick={() => send({
                    action: 'arm_giant_ancestry',
                    armed: !traits?.giant_ancestry_armed,
                  })}
                >
                  {traits?.giant_ancestry_armed ? 'Dev Atası etkisini hazır beklemeden çıkar' : 'Dev Atası etkisini hazırla'}
                </button>
              )}
            </>
          ) : (
            <div className="species-trait-control-row">
              <label className="species-trait-select-label">
                <span>Dev Atası seç</span>
                <select
                  aria-label="Dev Atası seç"
                  value={selectedAncestry ?? 'cloud'}
                  onChange={(event) => setSelectedAncestry(event.target.value as SpeciesTraitActionInput['ancestry'])}
                >
                  {ANCESTRIES.map((ancestry) => (
                    <option value={ancestry.id} key={ancestry.id}>{ancestry.label}</option>
                  ))}
                </select>
              </label>
              <button
                type="button"
                className="species-trait-button"
                data-testid="species-action-choose-giant-ancestry"
                disabled={!notBusy || inCombat}
                onClick={() => send({ action: 'choose_giant_ancestry', ancestry: selectedAncestry ?? 'cloud' })}
              >
                Seçimi kaydet
              </button>
            </div>
          )}
          <div className="species-trait-control-row">
            <button
              type="button"
              className="species-trait-button"
              data-testid="species-action-large-form"
              disabled={!notBusy || !isPlayerTurn || character.level < 5 || (traits?.large_form_uses_remaining ?? 0) <= 0}
              onClick={() => send({ action: 'large_form' })}
            >
              Büyük Biçim · {traits?.large_form_uses_remaining ?? 0} kullanım
            </button>
            {traits?.large_form_turns_remaining ? (
              <span className="species-trait-resource">{traits.large_form_turns_remaining} tur etkin</span>
            ) : null}
          </div>
        </div>
      )}

      {species === 'Dragonborn' && (
        <div className="species-trait-group">
          {character.draconic_ancestry ? (
            <>
              <div className="species-trait-resource">
                Ejderha Soyu: {DRAGONS.find((dragon) => dragon.id === character.draconic_ancestry)?.label ?? character.draconic_ancestry} · Nefes Silahı · {character.breath_weapon_uses_remaining ?? 0} kullanım
              </div>
              {inCombat && (
                <div className="species-trait-control-row">
                  <label className="species-trait-select-label">
                    <span>Nefesin biçimi</span>
                    <select
                      aria-label="Nefesin biçimi"
                      value={selectedShape ?? 'cone'}
                      onChange={(event) => setSelectedShape(event.target.value as SpeciesTraitActionInput['shape'])}
                    >
                      {BREATH_SHAPES.map((shape) => (
                        <option value={shape.id} key={shape.id}>{shape.label}</option>
                      ))}
                    </select>
                  </label>
                  <label className="species-trait-select-label">
                    <span>Nefesin hedefi</span>
                    <select
                      aria-label="Nefesin hedefi"
                      value={breathTargets(state).some((target) => target.id === selectedBreathTarget) ? selectedBreathTarget : (breathTargets(state)[0]?.id ?? '')}
                      onChange={(event) => setSelectedBreathTarget(event.target.value)}
                    >
                      {breathTargets(state).map((target) => (
                        <option value={target.id} key={target.id}>{target.name}</option>
                      ))}
                    </select>
                  </label>
                  <button
                    type="button"
                    className="species-trait-button"
                    data-testid="species-action-breath-weapon"
                    disabled={!notBusy || state.combat.current_actor_id !== 'player' || !breathAttackLeft(state) || (character.breath_weapon_uses_remaining ?? 0) <= 0 || breathTargets(state).length === 0}
                    onClick={() => send({
                      action: 'breath_weapon',
                      shape: selectedShape ?? 'cone',
                      target_id: breathTargets(state).some((target) => target.id === selectedBreathTarget) ? selectedBreathTarget : breathTargets(state)[0]?.id,
                    })}
                  >
                    Nefes Silahı kullan
                  </button>
                </div>
              )}
            </>
          ) : (
            <div className="species-trait-control-row">
              <label className="species-trait-select-label">
                <span>Ejderha Soyu seç</span>
                <select
                  aria-label="Ejderha Soyu seç"
                  value={selectedDragon ?? 'red'}
                  onChange={(event) => setSelectedDragon(event.target.value as SpeciesTraitActionInput['draconic_ancestry'])}
                >
                  {DRAGONS.map((dragon) => (
                    <option value={dragon.id} key={dragon.id}>{dragon.label}</option>
                  ))}
                </select>
              </label>
              <button
                type="button"
                className="species-trait-button"
                data-testid="species-action-choose-draconic-ancestry"
                disabled={!notBusy || inCombat}
                onClick={() => send({ action: 'choose_draconic_ancestry', draconic_ancestry: selectedDragon ?? 'red' })}
              >
                Seçimi kaydet
              </button>
            </div>
          )}
        </div>
      )}

      {species === 'Orc' && (
        <div className="species-trait-group">
          <div className="species-trait-resource">
            Adrenalin Patlaması · {traits?.adrenaline_rush_uses_remaining ?? 0} kullanım
            {traits?.temporary_hit_points ? ` · ${traits.temporary_hit_points} geçici can` : ''}
          </div>
          <button
            type="button"
            className="species-trait-button"
            data-testid="species-action-adrenaline-rush"
            disabled={!notBusy || !isPlayerTurn || (traits?.adrenaline_rush_uses_remaining ?? 0) <= 0}
            onClick={() => send({ action: 'adrenaline_rush' })}
          >
            Adrenalin Patlaması kullan
          </button>
        </div>
      )}

      {(species === 'Orc' || species === 'Half-Orc') && (
        <div className="species-trait-resource">
          Amansız Dayanıklılık · {traits?.relentless_endurance_available ? 'hazır' : 'uzun dinlenmeye kadar kullanıldı'}
        </div>
      )}

      {!inCombat && (fighter?.second_wind.uses_remaining ?? 0) > 0 && (
        <button
          type="button"
          className="species-trait-button"
          data-testid="species-action-second-wind"
          disabled={!notBusy || character.current_hp >= character.max_hp}
          onClick={() => send({ action: 'second_wind' })}
        >
          <span title={termTitle('second_wind')}>{term('second_wind')}</span> · {fighter?.second_wind.uses_remaining} kullanım
        </button>
      )}

      {!inCombat && paladin && (
        <button
          type="button"
          className="species-trait-button"
          data-testid="species-action-lay-on-hands"
          disabled={!notBusy || layAmount < 1}
          onClick={() => send({ action: 'lay_on_hands', healing_amount: layAmount })}
        >
          <span title={termTitle('lay_on_hands')}>{term('lay_on_hands')}</span> · {layAmount} can ({paladin.lay_on_hands.pool_remaining} havuz)
        </button>
      )}

      {!inCombat && paladin?.divine_sense && (
        <button
          type="button"
          className="species-trait-button"
          data-testid="species-action-divine-sense"
          disabled={!notBusy || !paladin.divine_sense.activate.available}
          onClick={() => send({ action: 'divine_sense' })}
        >
          Divine Sense · {paladin.channel_divinity?.uses_remaining} kullanım
        </button>
      )}

      <SpeciesActionStatus action={action} sendingText="Yeteneğinin etkisi belirleniyor…" />
      {feedback && (
        <div className="species-trait-feedback" data-testid="species-action-result" aria-live="polite">
          <strong>{playerAbilityMessage(feedback.result.message)}</strong>
          {hitDiceReceiptText(feedback.result.effects) && <div data-testid="species-action-hit-dice-receipt">{hitDiceReceiptText(feedback.result.effects)}</div>}
          {import.meta.env.DEV && typeof window !== 'undefined' && new URLSearchParams(window.location.search).get('diagnostics') === '1' && Object.keys(feedback.result.effects).filter((key) => key !== 'time_result').length > 0 && (
            <details>
              <summary>Geliştirici tanılaması</summary>
              <pre>{JSON.stringify(Object.fromEntries(Object.entries(feedback.result.effects).filter(([key]) => key !== 'time_result')), null, 2)}</pre>
            </details>
          )}
        </div>
      )}
    </section>
  );
}