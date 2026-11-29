import type { Dispatch, SetStateAction } from 'react';
import { ABILITY_KEYS, ABILITY_NAMES_TR, POINT_BUY_COSTS, STANDARD_ARRAY, formatModifier, type AbilityKey } from '@/components/character-creation-shared';

type AbilitiesStepProps = {
  abilityMethod: "standard_array" | "point_buy" | null;
  setAbilityMethod: Dispatch<SetStateAction<"standard_array" | "point_buy" | null>>;
  setBaseScores: Dispatch<SetStateAction<Record<AbilityKey, number>>>;
  pointBuyRemaining: number;
  baseScores: Record<AbilityKey, number>;
  calculatedBackgroundBonuses: Record<AbilityKey, number>;
  finalAbilityScores: Record<AbilityKey, number>;
  modifiers: Record<AbilityKey, number>;
  backgroundData: any;
  background: string;
  allowedBonusAttributes: AbilityKey[];
  bonusMode: "+2/+1" | "+1/+1/+1";
  setBonusMode: Dispatch<SetStateAction<"+2/+1" | "+1/+1/+1">>;
  bonusTarget2: "" | AbilityKey;
  setBonusTarget2: Dispatch<SetStateAction<"" | AbilityKey>>;
  bonusTarget1: "" | AbilityKey;
  setBonusTarget1: Dispatch<SetStateAction<"" | AbilityKey>>;
};

export function AbilitiesStep({ abilityMethod, setAbilityMethod, setBaseScores, pointBuyRemaining, baseScores, calculatedBackgroundBonuses, finalAbilityScores, modifiers, backgroundData, background, allowedBonusAttributes, bonusMode, setBonusMode, bonusTarget2, setBonusTarget2, bonusTarget1, setBonusTarget1 }: AbilitiesStepProps) {
  return (
    <section className="cc-step-panel">
                <div className="cc-step-header">
                  <div className="cc-label">Adım 4</div>
                  <h2 className="cc-step-title-text">Yetenek Puanlarını Belirle</h2>
                  <p className="cc-literary">Kuvvet, Çeviklik, Dayanıklılık, Zekâ, Bilgelik ve Karizma puanlarını kurallara uygun olarak ata.</p>
                </div>

                {/* Method selector */}
                <div className="cc-method-selector">
                  <button
                    type="button"
                    className={`cc-method-tab ${abilityMethod === 'standard_array' ? 'active' : ''}`}
                    onClick={() => {
                      setAbilityMethod('standard_array');
                      setBaseScores({ strength: 15, dexterity: 14, constitution: 13, intelligence: 10, wisdom: 12, charisma: 8 });
                    }}
                  >
                    Standart Dizi (15, 14, 13, 12, 10, 8)
                  </button>
                  <button
                    type="button"
                    className={`cc-method-tab ${abilityMethod === 'point_buy' ? 'active' : ''}`}
                    onClick={() => {
                      setAbilityMethod('point_buy');
                      setBaseScores({ strength: 8, dexterity: 8, constitution: 8, intelligence: 8, wisdom: 8, charisma: 8 });
                    }}
                  >
                    Puan Satın Alma (27 Puan Bütçe)
                  </button>
                </div>

                {!abilityMethod && (
                  <div className="cc-point-buy-bar" style={{ justifyContent: 'center' }}>
                    <small className="cc-warning-text">Lütfen nitelik puanlarınızı belirlemek için yukarıdaki yöntemlerden birini seçin.</small>
                  </div>
                )}

                {/* Method details & controls */}
                {abilityMethod === 'point_buy' && (
                  <div className="cc-point-buy-bar">
                    <span>Kalan Puan Bütçesi: <strong>{pointBuyRemaining} / 27</strong></span>
                    {pointBuyRemaining !== 0 && (
                      <small className="cc-warning-text">Geçerli bir karakter için tüm 27 puanı harcamalısın.</small>
                    )}
                  </div>
                )}

                {/* 6 Abilities grid */}
                <div className="cc-abilities-grid">
                  {ABILITY_KEYS.map((key) => {
                    const base = baseScores[key] ?? 10;
                    const bonus = calculatedBackgroundBonuses[key] ?? 0;
                    const total = finalAbilityScores[key];
                    const mod = modifiers[key];

                    return (
                      <div key={key} className="cc-ability-card">
                        <div className="cc-ability-top">
                          <span className="cc-ability-name">{ABILITY_NAMES_TR[key].short}</span>
                          <span className="cc-ability-full">{ABILITY_NAMES_TR[key].full}</span>
                        </div>

                        <div className="cc-ability-values">
                          {/* Point Buy Controls */}
                          {abilityMethod === 'point_buy' ? (
                            <div className="cc-point-controls">
                              <button
                                type="button"
                                className="cc-calc-btn"
                                aria-label={`${ABILITY_NAMES_TR[key].full} puanını azalt`}
                                disabled={base <= 8}
                                onClick={() => setBaseScores((prev) => ({ ...prev, [key]: base - 1 }))}
                              >
                                -
                              </button>
                              <span className="cc-score-number">{base}</span>
                              <button
                                type="button"
                                className="cc-calc-btn"
                                aria-label={`${ABILITY_NAMES_TR[key].full} puanını artır`}
                                disabled={base >= 15 || (POINT_BUY_COSTS[base + 1] - POINT_BUY_COSTS[base] > pointBuyRemaining)}
                                onClick={() => setBaseScores((prev) => ({ ...prev, [key]: base + 1 }))}
                              >
                                +
                              </button>
                            </div>
                          ) : abilityMethod === 'standard_array' ? (
                            <select
                              className="cc-score-select"
                              aria-label={`${ABILITY_NAMES_TR[key].full} puanı`}
                              value={base}
                              onChange={(e) => {
                                const newScore = Number(e.target.value);
                                setBaseScores((prev) => ({ ...prev, [key]: newScore }));
                              }}
                            >
                              {STANDARD_ARRAY.map((v) => (
                                <option key={v} value={v}>{v}</option>
                              ))}
                            </select>
                          ) : (
                            <span className="cc-score-number">{base}</span>
                          )}

                          {bonus > 0 && <span className="cc-bonus-badge">+{bonus} Geçmiş</span>}
                        </div>

                        <div className="cc-ability-summary">
                          <span className="cc-total-score">Toplam: {total}</span>
                          <span className="cc-final-mod">{formatModifier(mod)}</span>
                        </div>
                      </div>
                    );
                  })}
                </div>

                {/* Background Bonus Selection */}
                <div className="cc-bonus-section">
                  <div className="cc-bonus-title">
                    <span className="cc-label">Geçmiş Nitelik Artışı (+2/+1 veya +1/+1/+1)</span>
                    <small>Seçtiğin geçmiş ({backgroundData?.name_tr ?? background}) yalnızca şu alanlara artış verir: {allowedBonusAttributes.map((k) => ABILITY_NAMES_TR[k]?.short).join(', ')}</small>
                  </div>

                  <div className="cc-bonus-modes">
                    <label className="cc-radio-label">
                      <input
                        type="radio"
                        name="bonus_mode"
                        checked={bonusMode === '+2/+1'}
                        onChange={() => setBonusMode('+2/+1')}
                      />
                      <span>+2 ve +1 Dağıtımı</span>
                    </label>
                    <label className="cc-radio-label">
                      <input
                        type="radio"
                        name="bonus_mode"
                        checked={bonusMode === '+1/+1/+1'}
                        onChange={() => setBonusMode('+1/+1/+1')}
                      />
                      <span>+1, +1 ve +1 Dağıtımı</span>
                    </label>
                  </div>

                  {bonusMode === '+2/+1' ? (
                    <div className="cc-bonus-selects">
                      <label className="cc-field-inline">
                        <span>+2 Verilecek Nitelik:</span>
                        <select
                          className="cc-input-sm"
                          value={bonusTarget2}
                          onChange={(e) => {
                            const val = e.target.value as AbilityKey | '';
                            setBonusTarget2(val);
                            if (bonusTarget1 === val && val !== '') {
                              const remaining = allowedBonusAttributes.filter((k) => k !== val);
                              setBonusTarget1(remaining[0] || '');
                            }
                          }}
                        >
                          <option value="">-- Nitelik Seçin --</option>
                          {allowedBonusAttributes.map((k) => (
                            <option key={k} value={k}>{ABILITY_NAMES_TR[k].full}</option>
                          ))}
                        </select>
                      </label>

                      <label className="cc-field-inline">
                        <span>+1 Verilecek Nitelik:</span>
                        <select
                          className="cc-input-sm"
                          value={bonusTarget1}
                          onChange={(e) => setBonusTarget1(e.target.value as AbilityKey | '')}
                        >
                          <option value="">-- Nitelik Seçin --</option>
                          {allowedBonusAttributes.filter((k) => k !== bonusTarget2).map((k) => (
                            <option key={k} value={k}>{ABILITY_NAMES_TR[k].full}</option>
                          ))}
                        </select>
                      </label>
                    </div>
                  ) : (
                    <div className="cc-bonus-info">
                      Üç niteliğe de +1 ekleniyor: <strong>{allowedBonusAttributes.map((k) => ABILITY_NAMES_TR[k]?.short).join(', ')}</strong>
                    </div>
                  )}
                </div>
              </section>
  );
}
