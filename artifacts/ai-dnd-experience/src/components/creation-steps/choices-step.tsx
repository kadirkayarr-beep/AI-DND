import type { Dispatch, SetStateAction } from 'react';
import { updateLimitedSelection, getSpellOptionId, type NormalizedCharacterCreationCatalog, type NormalizedFightingStyleOption } from '@/lib/character-catalog-normalizer';
import { namedCatalogLabel } from '@/components/character-creation-shared';
import { SpellSelectionHeading } from '@/components/creation-steps/spell-selection-heading';
import { StaleInitialSpellChoices, StartingLevelChoices } from '@/components/sorcerer-starting-creation';
import { pruneStartingDraft, type StartingDraft, type Metadata } from '@/lib/sorcerer-starting-creation';
import { PreparedCasterStartingChoices } from '@/components/prepared-caster-starting-creation';
import { PaladinStartingChoices } from '@/components/paladin-starting-creation';
import { RogueStartingChoices, FighterStartingChoices, MonkStartingChoices } from '@/components/simple-class-starting-creation';
import { BarbarianStartingChoices } from '@/components/barbarian-starting-creation';
import { type WizardStartingCreationOptions, type ClericStartingCreationOptions, type PaladinStartingCreationOptions, type RogueStartingCreationOptions, type FighterStartingCreationOptions, type MonkStartingCreationOptions, type BarbarianStartingCreationOptions } from '@workspace/api-client-react';

type ChoicesStepProps = {
  selectedClassSkills: string[];
  requiredClassSkillCount: number;
  classSkillOptions: string[];
  backgroundData: any;
  selectedSpeciesSkills: string[];
  setSelectedClassSkills: Dispatch<SetStateAction<string[]>>;
  catalog: NormalizedCharacterCreationCatalog;
  speciesBonusSkillCount: number;
  species: string;
  speciesBonusSkillOptions: string[];
  setSelectedSpeciesSkills: Dispatch<SetStateAction<string[]>>;
  onRetryOptions: () => void;
  requiredExpertiseCount: number;
  selectedExpertiseSkills: string[];
  derivedStats: { hp: number; ac: number; speed: any; initiative: number; proficiencyBonus: number; passivePerception: number; allSkills: string[]; spellSaveDc: number | null; spellAttackBonus: number | null; hasShield: boolean; };
  setSelectedExpertiseSkills: Dispatch<SetStateAction<string[]>>;
  characterClass: string;
  fightingStyleOptions: NormalizedFightingStyleOption[];
  fightingStyle: string;
  setFightingStyle: Dispatch<SetStateAction<string>>;
  classData: any;
  requiredCantripsCount: any;
  selectedCantrips: string[];
  availableSpellsForClass: any;
  setSelectedCantrips: Dispatch<SetStateAction<string[]>>;
  requiredSpellsCount: any;
  selectedSpells: string[];
  startingDraft: StartingDraft;
  startingMetadata: Metadata | undefined;
  creating: boolean;
  setSelectedSpells: Dispatch<SetStateAction<string[]>>;
  setStartingDraft: Dispatch<SetStateAction<StartingDraft>>;
  casterStarting: { wizard: WizardStartingCreationOptions | undefined; cleric: ClericStartingCreationOptions | undefined; };
  paladinStartingMetadata: PaladinStartingCreationOptions | undefined;
  rogueStartingMetadata: RogueStartingCreationOptions | undefined;
  fighterStartingMetadata: FighterStartingCreationOptions | undefined;
  monkStartingMetadata: MonkStartingCreationOptions | undefined;
  barbarianStartingMetadata: BarbarianStartingCreationOptions | undefined;
};

export function ChoicesStep({ selectedClassSkills, requiredClassSkillCount, classSkillOptions, backgroundData, selectedSpeciesSkills, setSelectedClassSkills, catalog, speciesBonusSkillCount, species, speciesBonusSkillOptions, setSelectedSpeciesSkills, onRetryOptions, requiredExpertiseCount, selectedExpertiseSkills, derivedStats, setSelectedExpertiseSkills, characterClass, fightingStyleOptions, fightingStyle, setFightingStyle, classData, requiredCantripsCount, selectedCantrips, availableSpellsForClass, setSelectedCantrips, requiredSpellsCount, selectedSpells, startingDraft, startingMetadata, creating, setSelectedSpells, setStartingDraft, casterStarting, paladinStartingMetadata, rogueStartingMetadata, fighterStartingMetadata, monkStartingMetadata, barbarianStartingMetadata }: ChoicesStepProps) {
  return (
    <section className="cc-step-panel">
                <div className="cc-step-header">
                  <div className="cc-label">Adım 5</div>
                  <h2 className="cc-step-title-text">Beceriler, Büyüler ve Sınıf Seçimleri</h2>
                  <p className="cc-literary">Sınıfına tanınan beceri uzmanlıklarını ve varsa büyülerini seç.</p>
                </div>

                {/* Class Skills */}
                <div className="cc-sub-section">
                  <div className="cc-sub-header">
                    <span className="cc-label">
                      Sınıf Becerileri ({selectedClassSkills.length} / {requiredClassSkillCount} Seçildi)
                    </span>
                    <small>Geçmiş becerileri zaten eklenmiştir. Tür bonus becerileri ayrı bölümden seçilir.</small>
                  </div>

                  <div className="cc-checkbox-grid">
                    {classSkillOptions.map((skillName) => {
                      const bgSkills = (backgroundData?.skills ?? []) as string[];
                      const isFromBg = bgSkills.includes(skillName);
                      const isSelected = selectedClassSkills.includes(skillName);
                      const isSpeciesSelected = selectedSpeciesSkills.includes(skillName);

                      return (
                        <label
                          key={skillName}
                          className={`cc-checkbox-card ${isSelected || isFromBg || isSpeciesSelected ? 'checked' : ''} ${isFromBg || isSpeciesSelected ? 'disabled' : ''}`}
                        >
                          <input
                            type="checkbox"
                            data-testid={`checkbox-class-skill-${skillName}`}
                            disabled={isFromBg || isSpeciesSelected}
                            checked={isSelected || isFromBg || isSpeciesSelected}
                            onChange={(e) => {
                              if (isFromBg || isSpeciesSelected) return;
                              setSelectedClassSkills((selected) =>
                                updateLimitedSelection(
                                  selected,
                                  skillName,
                                  e.target.checked,
                                  requiredClassSkillCount,
                                ),
                              );
                            }}
                          />
                          <span>{namedCatalogLabel(catalog?.skills, skillName)}</span>
                          {isFromBg && <small className="cc-tag-sub">Geçmişten</small>}
                          {isSpeciesSelected && <small className="cc-tag-sub">Türden</small>}
                        </label>
                      );
                    })}
                  </div>
                </div>

                {speciesBonusSkillCount > 0 && (
                  <div className="cc-sub-section" data-testid="section-species-bonus-skills">
                    <div className="cc-sub-header">
                      <span className="cc-label">
                        Tür Becerileri ({selectedSpeciesSkills.length} / {speciesBonusSkillCount} Seçildi)
                      </span>
                      <small>
                        {species === 'Human'
                          ? 'İnsan için beceri kataloğundan 1 ek beceri seç.'
                          : 'Yarı-Elf için beceri kataloğundan 2 ek beceri seç.'}
                      </small>
                    </div>
                    {speciesBonusSkillOptions.length > 0 ? (
                      <div className="cc-checkbox-grid">
                        {speciesBonusSkillOptions.map((skillName) => {
                          const isFromBg = ((backgroundData?.skills ?? []) as string[]).includes(skillName);
                          const isFromClass = selectedClassSkills.includes(skillName);
                          const isSelected = selectedSpeciesSkills.includes(skillName);
                          const isUnavailable = isFromBg || isFromClass;

                          return (
                            <label
                              key={skillName}
                              className={`cc-checkbox-card ${isSelected ? 'checked' : ''} ${isUnavailable ? 'disabled' : ''}`}
                            >
                              <input
                                type="checkbox"
                                data-testid={`checkbox-species-skill-${skillName}`}
                                disabled={isUnavailable}
                                checked={isSelected}
                                onChange={(event) => {
                                  if (isUnavailable) return;
                                  setSelectedSpeciesSkills((selected) =>
                                    updateLimitedSelection(
                                      selected,
                                      skillName,
                                      event.target.checked,
                                      speciesBonusSkillCount,
                                    ),
                                  );
                                }}
                              />
                              <span>{namedCatalogLabel(catalog?.skills, skillName)}</span>
                              {isFromBg && <small className="cc-tag-sub">Geçmişten</small>}
                              {isFromClass && <small className="cc-tag-sub">Sınıftan</small>}
                            </label>
                          );
                        })}
                      </div>
                    ) : (
                      <div className="cc-inline-notice" data-testid="status-skills-unavailable">
                        Beceri kataloğu yüklenemedi.
                        <button
                          type="button"
                          className="text-button"
                          data-testid="button-retry-skills"
                          onClick={onRetryOptions}
                        >
                          Yeniden dene
                        </button>
                      </div>
                    )}
                  </div>
                )}

                {requiredExpertiseCount > 0 && (
                  <div className="cc-sub-section" data-testid="section-expertise-skills">
                    <div className="cc-sub-header">
                      <span className="cc-label">
                        Uzmanlık ({selectedExpertiseSkills.length} / {requiredExpertiseCount} Seçildi)
                      </span>
                      <small>
                        Yalnızca usta olduğun becerilerden seç. Bu becerilerde ustalık bonusun iki katına çıkar.
                      </small>
                    </div>
                    <div className="cc-checkbox-grid">
                      {derivedStats.allSkills.map((skillName) => {
                        const isSelected = selectedExpertiseSkills.includes(skillName);
                        const isLimitReached =
                          selectedExpertiseSkills.length >= requiredExpertiseCount;
                        return (
                          <label
                            key={skillName}
                            className={`cc-checkbox-card ${isSelected ? 'checked' : ''} ${!isSelected && isLimitReached ? 'disabled' : ''}`}
                          >
                            <input
                              type="checkbox"
                              data-testid={`checkbox-expertise-skill-${skillName}`}
                              checked={isSelected}
                              disabled={!isSelected && isLimitReached}
                              onChange={(event) => {
                                setSelectedExpertiseSkills((selected) =>
                                  updateLimitedSelection(
                                    selected,
                                    skillName,
                                    event.target.checked,
                                    requiredExpertiseCount,
                                  ),
                                );
                              }}
                            />
                            <span>{namedCatalogLabel(catalog?.skills, skillName)}</span>
                          </label>
                        );
                      })}
                    </div>
                  </div>
                )}

                {/* Fighting Style for Fighter */}
                {characterClass === 'Fighter' && (
                  <div className="cc-sub-section">
                    <div className="cc-sub-header">
                      <span className="cc-label">Dövüş Tarzı</span>
                      <small>Savaşçının uzmanlaştığı taktik duruşu seç.</small>
                    </div>
                    {fightingStyleOptions.length > 0 ? (
                      <div className="cc-cards-grid-sm">
                        {fightingStyleOptions.map((style) => (
                          <div
                            key={style.id}
                            data-testid={`fighting-style-${style.id}`}
                            className={`cc-choice-card-sm ${fightingStyle === style.id ? 'selected' : ''}`}
                            onClick={() => setFightingStyle(style.id)}
                          >
                            <strong>{style.label}</strong>
                            {style.description && <p>{style.description}</p>}
                          </div>
                        ))}
                      </div>
                    ) : (
                      <div className="cc-inline-notice" data-testid="status-fighting-styles-unavailable">
                        Dövüş tarzları kataloğu yüklenemedi.
                        <button
                          type="button"
                          className="text-button"
                          data-testid="button-retry-fighting-styles"
                          onClick={onRetryOptions}
                        >
                          Yeniden dene
                        </button>
                      </div>
                    )}
                  </div>
                )}

                {/* Cantrips & Spells for spellcasters */}
                {classData?.is_spellcaster && (
                  <>
                    {requiredCantripsCount > 0 && (
                      <div className="cc-sub-section">
                        <div className="cc-sub-header">
                          <span className="cc-label">Büyü Sözleri / Cantripler ({selectedCantrips.length} / {requiredCantripsCount} Seçildi)</span>
                          <small>Sınırsızca kullanılabilen temel büyüler.</small>
                        </div>
                        <div className="cc-checkbox-grid">
                          {((availableSpellsForClass.cantrips ?? []) as any[]).map((sp) => {
                            const spellId = getSpellOptionId(sp);
                            if (!spellId) return null;
                            const isSelected = selectedCantrips.includes(spellId);
                            return (
                              <label key={spellId} className={`cc-checkbox-card ${isSelected ? 'checked' : ''}`}>
                                <input
                                  type="checkbox"
                                  checked={isSelected}
                                  onChange={(e) => setSelectedCantrips((selected) =>
                                    updateLimitedSelection(
                                      selected,
                                      spellId,
                                      e.target.checked,
                                      requiredCantripsCount,
                                    ),
                                  )}
                                />
                                <div>
                                  <strong>{sp.name_tr ?? sp.name ?? spellId}</strong>
                                  <small className="cc-card-desc-sm">{sp.desc}</small>
                                </div>
                              </label>
                            );
                          })}
                        </div>
                      </div>
                    )}

                    {requiredSpellsCount > 0 && (
                      <div className="cc-sub-section">
                        <SpellSelectionHeading characterClass={characterClass} selectedCount={selectedSpells.length} requiredCount={requiredSpellsCount} />
                        {characterClass === 'Sorcerer' && startingDraft.startingLevel > 1 && (
                          <StaleInitialSpellChoices selectedSpells={selectedSpells} metadata={startingMetadata} disabled={creating}
                            onRemove={id => setSelectedSpells(selected => selected.filter(value => value !== id))} />
                        )}
                        <div className="cc-checkbox-grid">
                          {((availableSpellsForClass.level_1 ?? []) as any[]).map((sp) => {
                            const spellId = getSpellOptionId(sp);
                            if (!spellId) return null;
                            const isSelected = selectedSpells.includes(spellId);
                            return (
                              <label key={spellId} className={`cc-checkbox-card ${isSelected ? 'checked' : ''}`}>
                                <input
                                  type="checkbox"
                                  checked={isSelected}
                                  onChange={(e) => setSelectedSpells((selected) =>
                                    updateLimitedSelection(
                                      selected,
                                      spellId,
                                      e.target.checked,
                                      requiredSpellsCount,
                                    ),
                                  )}
                                />
                                <div>
                                  <strong>{sp.name_tr ?? sp.name ?? spellId}</strong>
                                  <small className="cc-card-desc-sm">{sp.desc}</small>
                                </div>
                              </label>
                            );
                          })}
                        </div>
                      </div>
                    )}
                  </>
                )}
                {characterClass === 'Sorcerer' && <StartingLevelChoices draft={startingDraft} metadata={startingMetadata}
                  initialSpells={selectedSpells} initialCantrips={selectedCantrips} disabled={creating}
                  spellLabels={Object.fromEntries(availableSpellsForClass.level_1.map((spell: { id: string; name_tr?: string; name?: string }) => [spell.id, spell.name_tr ?? spell.name ?? spell.id]))}
                  onChange={draft => setStartingDraft(pruneStartingDraft(draft, selectedSpells, startingMetadata, selectedCantrips))} />}
                <PreparedCasterStartingChoices characterClass={characterClass} sources={casterStarting} draft={startingDraft} initialSpells={selectedSpells} initialCantrips={selectedCantrips} disabled={creating} onChange={setStartingDraft} />
                {characterClass === 'Paladin' && startingDraft.startingLevel >= 2 && <PaladinStartingChoices draft={startingDraft}
                  metadata={paladinStartingMetadata} disabled={creating} onChange={setStartingDraft} />}
                {characterClass === 'Rogue' && startingDraft.startingLevel >= 3 && <RogueStartingChoices draft={startingDraft}
                  metadata={rogueStartingMetadata} disabled={creating} onChange={setStartingDraft} />}
                {characterClass === 'Fighter' && startingDraft.startingLevel >= 3 && <FighterStartingChoices draft={startingDraft}
                  metadata={fighterStartingMetadata} disabled={creating} onChange={setStartingDraft} />}
                {characterClass === 'Monk' && startingDraft.startingLevel >= 3 && <MonkStartingChoices draft={startingDraft}
                  metadata={monkStartingMetadata} disabled={creating} onChange={setStartingDraft} />}
                {characterClass === 'Barbarian' && startingDraft.startingLevel >= 3 && <BarbarianStartingChoices draft={startingDraft}
                  metadata={barbarianStartingMetadata} ownedSkills={derivedStats.allSkills} disabled={creating}
                  onChange={setStartingDraft} />}
              </section>
  );
}
