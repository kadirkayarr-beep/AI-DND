import type { Dispatch, SetStateAction } from 'react';
import { presentedClassName, ALIGNMENT_LABELS, languageLabel, formatModifier, ABILITY_KEYS, ABILITY_NAMES_TR, namedCatalogLabel, type DeathMode, type AbilityKey } from '@/components/character-creation-shared';
import { StartingHitPoints, StartingArmorClass, StartingDerivedValue, ProgressionEffectsNotice } from '@/components/sorcerer-starting-creation';
import { SpellSelectionHeading } from '@/components/creation-steps/spell-selection-heading';
import { asiChoiceLabel, sourceAsiChoice } from '@/lib/asi-choices';
import { BarbarianStartingSummary } from '@/components/barbarian-starting-creation';
import { PreparedCasterStartingSummary } from '@/components/prepared-caster-starting-creation';
import { RogueStartingSummary, FighterStartingSummary, MonkStartingSummary } from '@/components/simple-class-starting-creation';
import { PaladinStartingSummary } from '@/components/paladin-starting-creation';
import { StartingEquipmentNotice } from '@/components/starting-equipment-notice';
import { packageGoods, backgroundGoods } from '@/lib/starting-purse';
import { type StartingDraft, type Metadata } from '@/lib/sorcerer-starting-creation';
import { type CampaignStartLocationOption, type BarbarianStartingCreationOptions, type WizardStartingCreationOptions, type ClericStartingCreationOptions, type RogueStartingCreationOptions, type FighterStartingCreationOptions, type PaladinStartingCreationOptions, type MonkStartingCreationOptions, type CharacterCreationCatalogResponse } from '@workspace/api-client-react';
import { type NormalizedCharacterCreationCatalog, type NormalizedOriginFeatOption, type NormalizedFightingStyleOption } from '@/lib/character-catalog-normalizer';

type ReviewStepProps = {
  deathMode: DeathMode;
  setDeathMode: Dispatch<SetStateAction<DeathMode>>;
  name: string;
  speciesData: any;
  species: string;
  characterClass: string;
  classData: any;
  startingDraft: StartingDraft;
  backgroundData: any;
  background: string;
  alignment: string;
  selectedLanguages: [string, string];
  selectedLocation: CampaignStartLocationOption;
  derivedStats: { hp: number; ac: number; speed: any; initiative: number; proficiencyBonus: number; passivePerception: number; allSkills: string[]; spellSaveDc: number | null; spellAttackBonus: number | null; hasShield: boolean; };
  finalAbilityScores: Record<AbilityKey, number>;
  modifiers: Record<AbilityKey, number>;
  catalog: NormalizedCharacterCreationCatalog;
  selectedSpeciesSkills: string[];
  selectedExpertiseSkills: string[];
  speciesBonusFeat: string;
  selectedSpeciesBonusFeat: NormalizedOriginFeatOption | undefined;
  fightingStyleOptions: NormalizedFightingStyleOption[];
  fightingStyle: string;
  selectedCantrips: string[];
  selectedSpells: string[];
  requiredSpellsCount: any;
  startingMetadata: Metadata | undefined;
  barbarianStartingMetadata: BarbarianStartingCreationOptions | undefined;
  casterStarting: { wizard: WizardStartingCreationOptions | undefined; cleric: ClericStartingCreationOptions | undefined; };
  rogueStartingMetadata: RogueStartingCreationOptions | undefined;
  fighterStartingMetadata: FighterStartingCreationOptions | undefined;
  paladinStartingMetadata: PaladinStartingCreationOptions | undefined;
  monkStartingMetadata: MonkStartingCreationOptions | undefined;
  propCatalog: CharacterCreationCatalogResponse | undefined;
  equipmentPackage: string;
  backgroundEquipmentOption: "" | "A" | "B";
  origin: string;
  appearance: string;
  personality: string;
  backstory: string;
};

export function ReviewStep({ deathMode, setDeathMode, name, speciesData, species, characterClass, classData, startingDraft, backgroundData, background, alignment, selectedLanguages, selectedLocation, derivedStats, finalAbilityScores, modifiers, catalog, selectedSpeciesSkills, selectedExpertiseSkills, speciesBonusFeat, selectedSpeciesBonusFeat, fightingStyleOptions, fightingStyle, selectedCantrips, selectedSpells, requiredSpellsCount, startingMetadata, barbarianStartingMetadata, casterStarting, rogueStartingMetadata, fighterStartingMetadata, paladinStartingMetadata, monkStartingMetadata, propCatalog, equipmentPackage, backgroundEquipmentOption, origin, appearance, personality, backstory }: ReviewStepProps) {
  return (
    <section className="cc-step-panel">
                <div className="cc-step-header">
                  <div className="cc-label">Son Adım</div>
                  <h2 className="cc-step-title-text">Karakter Sayfasını İncele ve Başla</h2>
                  <p className="cc-literary">Seçimlerini ve bu sürümde kullanabileceğin özellikleri gözden geçirip maceraya adım atabilirsin.</p>
                </div>

                <div className="cc-death-mode">
                  <label htmlFor="campaign-death-mode">Ölüm kuralı</label>
                  <select
                    id="campaign-death-mode"
                    value={deathMode}
                    onChange={(event) => setDeathMode(event.target.value as DeathMode)}
                    data-testid="select-death-mode"
                  >
                    <option value="PERMADEATH">Gerçek ölüm — ölüm ölümdür</option>
                    <option value="IRONMAN">Tek yaşam — ölüm kampanyayı bitirir</option>
                  </select>
                  <p>
                    {deathMode === 'PERMADEATH'
                      ? 'Karakter ölürse geri dönüş nadirdir ve garantisi yoktur; kampanya kaydı korunur.'
                      : 'Karakter ölürse geri dönüş olmaz ve kampanya sona erer.'}
                  </p>
                </div>

                <div className="cc-sheet-preview">
                  {/* Top Character Banner */}
                  <div className="cc-sheet-header">
                    <div>
                      <h2 className="cc-sheet-name">{name || 'İsimsiz Kahraman'}</h2>
                      <div className="cc-sheet-subtitle">
                        {speciesData?.name_tr ?? species} · {characterClass ? presentedClassName(characterClass, classData?.name_tr) : ''} · Seviye {startingDraft.startingLevel}
                      </div>
                      <div className="cc-sheet-meta">
                        <span>Geçmiş: <strong>{backgroundData?.name_tr ?? background}</strong></span>
                        <span>Yönelim: <strong>{alignment ? (ALIGNMENT_LABELS[alignment] ?? alignment) : ''}</strong></span>
                        <span>Diller: <strong>{['Common', ...selectedLanguages.filter(Boolean)].map(languageLabel).join(', ')}</strong></span>
                        <span>Konum: <strong>{selectedLocation?.name ?? 'Bilinmeyen'}</strong></span>
                      </div>
                    </div>

                    <div className="cc-sheet-vital-badges">
                      <div className="cc-vital-box">
                        <span className="cc-vital-label">Can Puanı</span>
                        <strong className="cc-vital-val"><StartingHitPoints level={startingDraft.startingLevel} hitPoints={derivedStats.hp} /></strong>
                      </div>
                      <div className="cc-vital-box">
                        <span className="cc-vital-label">Zırh Sınıfı</span>
                        <strong className="cc-vital-val"><StartingArmorClass level={startingDraft.startingLevel} characterClass={characterClass} armorClass={derivedStats.ac} /></strong>
                      </div>
                      <div className="cc-vital-box">
                        <span className="cc-vital-label">İnisiyatif</span>
                        <strong className="cc-vital-val"><StartingDerivedValue level={startingDraft.startingLevel} value={formatModifier(derivedStats.initiative)} /></strong>
                      </div>
                      <div className="cc-vital-box">
                        <span className="cc-vital-label">Hız</span>
                        <strong className="cc-vital-val">{derivedStats.speed}</strong>
                      </div>
                    </div>
                  </div>

                  {/* 6 Ability boxes */}
                  <div className="cc-sheet-abilities">
                    {ABILITY_KEYS.map((key) => {
                      const total = finalAbilityScores[key];
                      const mod = modifiers[key];
                      return (
                        <div key={key} className="cc-sheet-ability-box">
                          <span className="cc-sheet-ability-title">{ABILITY_NAMES_TR[key].short}</span>
                          <span className="cc-sheet-ability-mod"><StartingDerivedValue level={startingDraft.startingLevel} value={formatModifier(mod)} fromLevel={(startingDraft.level4Asi ? Object.hasOwn(startingDraft.level4Asi.increase, key) : key === 'constitution') ? 4 : Infinity} /></span>
                          <small className="cc-sheet-ability-score"><StartingDerivedValue level={startingDraft.startingLevel} value={total} fromLevel={(startingDraft.level4Asi ? Object.hasOwn(startingDraft.level4Asi.increase, key) : key === 'constitution') ? 4 : Infinity} /></small>
                        </div>
                      );
                    })}
                  </div>

                  {/* Details row: Proficiencies, Spells, Equipment */}
                  <div className="cc-sheet-grid">
                    <div className="cc-sheet-column">
                      <div className="cc-sheet-sec-title">Usta Olunan Beceriler</div>
                      <div className="cc-sheet-pills">
                        {derivedStats.allSkills.map((sk) => (
                          <span key={sk} className="cc-pill">{namedCatalogLabel(catalog?.skills, sk)}</span>
                        ))}
                      </div>
                      {selectedSpeciesSkills.length > 0 && (
                        <>
                          <div className="cc-sheet-sec-title mt-4">Tür Becerileri</div>
                          <div className="cc-sheet-pills" data-testid="review-species-bonus-skills">
                            {selectedSpeciesSkills.map((skill) => (
                              <span key={skill} className="cc-pill">{namedCatalogLabel(catalog?.skills, skill)}</span>
                            ))}
                          </div>
                        </>
                      )}
                      {selectedExpertiseSkills.length > 0 && (
                        <>
                          <div className="cc-sheet-sec-title mt-4">Uzmanlık</div>
                          <div className="cc-sheet-pills" data-testid="review-expertise-skills">
                            {selectedExpertiseSkills.map((skill) => (
                              <span key={skill} className="cc-pill cc-pill-gold">{namedCatalogLabel(catalog?.skills, skill)}</span>
                            ))}
                          </div>
                        </>
                      )}

                      <div className="cc-sheet-sec-title mt-4">Hünerler & Sınıf Özellikleri</div>
                      <div className="cc-sheet-pills">
                        <span className="cc-pill cc-pill-gold" data-testid="review-background-origin-feat">
                          Geçmiş Hüneri: {backgroundData?.origin_feat ? namedCatalogLabel(catalog?.origin_feats, backgroundData.origin_feat) : 'Seçilmedi'}
                        </span>
                        {speciesBonusFeat && (
                          <span className="cc-pill cc-pill-gold" data-testid="review-species-bonus-feat">
                            Tür Hüneri: {selectedSpeciesBonusFeat?.label ?? speciesBonusFeat}
                          </span>
                        )}
                        {characterClass === 'Fighter' && (
                          <span className="cc-pill cc-pill-gold">Dövüş Tarzı: {fightingStyleOptions.find((style) => style.id === fightingStyle)?.label ?? fightingStyle}</span>
                        )}
                        {classData?.features?.map((f: string) => (
                          <span key={f} className="cc-pill">{f}</span>
                        ))}
                      </div>
                    </div>

                    <div className="cc-sheet-column">
                      {classData?.is_spellcaster && (
                        <>
                          <div className="cc-sheet-sec-title">Büyü Defteri</div>
                          <div className="cc-spell-stats">
                            <span>Büyü Kurtulma DC: <strong><StartingDerivedValue level={startingDraft.startingLevel} value={derivedStats.spellSaveDc} /></strong></span>
                            <span>Büyü Saldırı Bonusu: <strong><StartingDerivedValue level={startingDraft.startingLevel} value={formatModifier(derivedStats.spellAttackBonus ?? 0)} /></strong></span>
                          </div>
                          {selectedCantrips.length > 0 && (
                            <div className="cc-sheet-pills mt-2">
                              {selectedCantrips.map((c) => <span key={c} className="cc-pill cc-pill-blue">{c}</span>)}
                            </div>
                          )}
                          {selectedSpells.length > 0 && (characterClass === 'Wizard' || characterClass === 'Cleric' || characterClass === 'Druid') && (
                            <SpellSelectionHeading characterClass={characterClass} selectedCount={selectedSpells.length} requiredCount={requiredSpellsCount} />
                          )}
                          {selectedSpells.length > 0 && (
                            <div className="cc-sheet-pills mt-2">
                              {selectedSpells.map((s) => <span key={s} className="cc-pill cc-pill-purple">{s}</span>)}
                            </div>
                          )}
                        </>
                      )}

                      {characterClass === 'Sorcerer' && startingDraft.startingLevel > 1 && <div className="cc-sub-section">
                        <h3>Kaydedilecek seviye seçimleri</h3>
                        <p>2. seviye ek büyüler: {startingDraft.level2Prepared.join(', ')}</p>
                        <p>Metamagic seçimleri: {startingDraft.metamagic.join(', ')}</p>
                        {startingDraft.startingLevel >= 3 && <>
                          <p>3. seviye ek büyüler: {startingDraft.level3Prepared.join(', ')}</p>
                          <p>Alt sınıf seçimi: {startingMetadata?.level_3.subclass_options.find(option => option.id === startingDraft.subclassId)?.name ?? startingDraft.subclassId}</p>
                        </>}
                        {startingDraft.startingLevel >= 4 && <>
                          <p>4. seviye ek büyü: {startingDraft.level4Prepared?.join(', ')}</p>
                          <p>4. seviye ek cantrip: {startingDraft.level4Cantrips?.join(', ')}</p>
                          <p>Ability Score Improvement: {asiChoiceLabel(sourceAsiChoice(startingMetadata?.level_4?.supported_asi_choices, startingDraft.level4Asi, startingDraft.level4ConConfirmed))} (sunucu uygular)</p>
                          <p>Ek başlangıç serveti veya büyülü eşya seçimi uygulanmaz.</p>
                        </>}
                        {startingDraft.startingLevel === 5 && <p>5. seviye ek büyüler: {startingDraft.level5Prepared?.join(', ')}</p>}
                        <ProgressionEffectsNotice effects={startingMetadata?.effects_pending_by_level[String(startingDraft.startingLevel) as '1' | '2' | '3' | '4' | '5']} />
                      </div>}
                      {characterClass === 'Barbarian' && startingDraft.startingLevel > 1 && <BarbarianStartingSummary draft={startingDraft} metadata={barbarianStartingMetadata} />}
                      <PreparedCasterStartingSummary characterClass={characterClass} sources={casterStarting} draft={startingDraft} />
                      {characterClass === 'Rogue' && startingDraft.startingLevel > 1 && <RogueStartingSummary draft={startingDraft} metadata={rogueStartingMetadata} />}
                      {characterClass === 'Fighter' && startingDraft.startingLevel > 1 && <FighterStartingSummary draft={startingDraft} metadata={fighterStartingMetadata} />}
                      {characterClass === 'Paladin' && startingDraft.startingLevel > 1 && <PaladinStartingSummary draft={startingDraft} metadata={paladinStartingMetadata} />}
                      {characterClass === 'Monk' && startingDraft.startingLevel > 1 && <MonkStartingSummary draft={startingDraft} metadata={monkStartingMetadata} />}
                      <StartingEquipmentNotice characterClass={characterClass} catalog={propCatalog} equipmentPackage={equipmentPackage} background={background} backgroundOption={backgroundEquipmentOption} /><div className="cc-sheet-sec-title mt-4">Kuşanılan Ekipman</div>
                      <ul className="cc-sheet-items">
                        {(() => {
                          const selected = classData?.equipment_packages?.find((p: any) => p.id === equipmentPackage);
                          return <>
                            {selected?.items ? packageGoods(selected).map((it: string) => <li key={it}>{it}</li>) : <li>Standart Başlangıç Teçhizatı</li>}
                            {backgroundGoods(propCatalog, background, backgroundEquipmentOption).map((it: string) => <li key={`background-${it}`}>{it}</li>)}
                          </>;
                        })()}
                      </ul>
                    </div>
                  </div>

                  {/* Roleplay Identity Box */}
                  <div className="cc-sheet-identity-box mt-4">
                    <div className="cc-sheet-sec-title">Karakter Kimliği ve Rol Yapma Notları</div>
                    <div className="cc-sheet-identity-grid">
                      <div className="cc-sheet-identity-item">
                        <span className="cc-vital-label">Köken:</span>
                        <p>{origin.trim() || 'Kayıtta yok'}</p>
                      </div>
                      <div className="cc-sheet-identity-item">
                        <span className="cc-vital-label">Görünüş:</span>
                        <p>{appearance.trim() || 'Kayıtta yok'}</p>
                      </div>
                      <div className="cc-sheet-identity-item">
                        <span className="cc-vital-label">Kişilik:</span>
                        <p>{personality.trim() || 'Kayıtta yok'}</p>
                      </div>
                      <div className="cc-sheet-identity-item">
                        <span className="cc-vital-label">Hikaye:</span>
                        <p>{backstory.trim() || 'Kayıtta yok'}</p>
                      </div>
                    </div>
                  </div>
                </div>
              </section>
  );
}
