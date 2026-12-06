import type { Dispatch, SetStateAction, RefObject } from 'react';
import { ALIGNMENT_LABELS, EXTRA_LANGUAGE_IDS, languageLabel } from '@/components/character-creation-shared';
import { ChevronDown } from 'lucide-react';
import { CharacterIdentitySuggestion } from '@/components/character-identity-suggestion';
import { dismissNotice, type IdentityValues, type IdentitySuggestionJob, type IdentityField } from '@/lib/character-identity-suggestion';
import { type CampaignStartRegionOption, type CampaignStartSettingOption, type CampaignStartLocationOption } from '@workspace/api-client-react';

type IdentityStepProps = {
  name: string;
  setName: Dispatch<SetStateAction<string>>;
  alignment: string;
  setAlignment: Dispatch<SetStateAction<string>>;
  selectedLanguages: [string, string];
  setSelectedLanguages: Dispatch<SetStateAction<[string, string]>>;
  identityValues: IdentityValues;
  identityRevision: { origin: number; appearance: number; personality: number; backstory: number; };
  identityLocked: { origin: boolean; appearance: boolean; personality: boolean; backstory: boolean; };
  allowLockedContext: boolean;
  activeIdentityField: "origin" | "appearance" | "personality" | "backstory";
  identitySuggestion: IdentitySuggestionJob | null;
  identitySuggestionOpen: boolean;
  identitySuggestionNotice: string;
  identitySuggestionBusy: boolean;
  setActiveIdentityField: Dispatch<SetStateAction<"origin" | "appearance" | "personality" | "backstory">>;
  identityEpoch: RefObject<number>;
  setIdentityLocked: Dispatch<SetStateAction<{ origin: boolean; appearance: boolean; personality: boolean; backstory: boolean; }>>;
  setAllowLockedContext: Dispatch<SetStateAction<boolean>>;
  askIdentitySuggestion: () => Promise<void>;
  acceptIdentitySuggestion: () => void;
  identityDiscarded: RefObject<boolean>;
  setIdentitySuggestionOpen: Dispatch<SetStateAction<boolean>>;
  setIdentitySuggestionNotice: Dispatch<SetStateAction<string>>;
  pollIdentitySuggestion: () => Promise<void>;
  origin: string;
  touchIdentity: (field: IdentityField, value: string) => void;
  appearance: string;
  personality: string;
  backstory: string;
  selectedRegion: CampaignStartRegionOption;
  selectedSetting: CampaignStartSettingOption;
  setSettingId: Dispatch<SetStateAction<string>>;
  setRegionPackId: Dispatch<SetStateAction<string>>;
  setStartingLocationId: Dispatch<SetStateAction<string>>;
  loadingStartOptions: boolean;
  settings: CampaignStartSettingOption[];
  creating: boolean;
  selectedLocation: CampaignStartLocationOption;
};

export function IdentityStep({ name, setName, alignment, setAlignment, selectedLanguages, setSelectedLanguages, identityValues, identityRevision, identityLocked, allowLockedContext, activeIdentityField, identitySuggestion, identitySuggestionOpen, identitySuggestionNotice, identitySuggestionBusy, setActiveIdentityField, identityEpoch, setIdentityLocked, setAllowLockedContext, askIdentitySuggestion, acceptIdentitySuggestion, identityDiscarded, setIdentitySuggestionOpen, setIdentitySuggestionNotice, pollIdentitySuggestion, origin, touchIdentity, appearance, personality, backstory, selectedRegion, selectedSetting, setSettingId, setRegionPackId, setStartingLocationId, loadingStartOptions, settings, creating, selectedLocation }: IdentityStepProps) {
  return (
    <section className="cc-step-panel">
                <div className="cc-step-header">
                  <div className="cc-label">Adım 7</div>
                  <h2 className="cc-step-title-text">Kimlik, Ahlaki Yönelim ve Başlangıç Yeri</h2>
                  <p className="cc-literary">Kahramanına bir isim ver, dünyadaki felsefesini belirle ve ilk adımını atacağı yeri seç.</p>
                </div>

                <div className="cc-identity-grid">
                  {/* Name field */}
                  <label className="cc-field">
                    <span className="cc-label">Karakter Adı</span>
                    <input
                      className="cc-input cc-literary"
                      type="text"
                      value={name}
                      placeholder="Kahramanın Adı"
                      onChange={(e) => setName(e.target.value)}
                      maxLength={40}
                      minLength={1}
                      required
                      autoComplete="off"
                      data-testid="input-character-name"
                    />
                  </label>

                  {/* Alignment field */}
                  <label className="cc-field">
                    <span className="cc-label">Ahlaki Yönelim</span>
                    <span className="cc-select-wrap">
                      <select
                        className="cc-input cc-literary"
                        value={alignment}
                        onChange={(e) => setAlignment(e.target.value)}
                      >
                        <option value="">-- Ahlaki Yönelim Seçiniz --</option>
                        {Object.entries(ALIGNMENT_LABELS).map(([id, label]) => (
                          <option key={id} value={id}>{label}</option>
                        ))}
                      </select>
                      <ChevronDown size={14} aria-hidden="true" />
                    </span>
                  </label>

                  {/* Languages field */}
                  <div className="cc-field">
                    <span className="cc-label">Bilinen Diller (Ortak Dil + 2 Seçim)</span>
                    <span className="cc-select-wrap">
                      <select
                        className="cc-input cc-literary"
                        aria-label="1. ek dil"
                        value={selectedLanguages[0]}
                        onChange={(e) => {
                          const val = e.target.value;
                          if (val !== selectedLanguages[1]) {
                            setSelectedLanguages([val, selectedLanguages[1]]);
                          }
                        }}
                      >
                        <option value="">-- 1. Ek Dil Seçin --</option>
                        {EXTRA_LANGUAGE_IDS.map((l) => (
                          <option key={l} value={l}>{languageLabel(l)}</option>
                        ))}
                      </select>
                      <ChevronDown size={14} aria-hidden="true" />
                    </span>
                    <span className="cc-select-wrap mt-2">
                      <select
                        className="cc-input cc-literary"
                        aria-label="2. ek dil"
                        value={selectedLanguages[1]}
                        onChange={(e) => {
                          const val = e.target.value;
                          if (val !== selectedLanguages[0]) {
                            setSelectedLanguages([selectedLanguages[0], val]);
                          }
                        }}
                      >
                        <option value="">-- 2. Ek Dil Seçin --</option>
                        {EXTRA_LANGUAGE_IDS.map((l) => (
                          <option key={`second-${l}`} value={l}>{languageLabel(l)}</option>
                        ))}
                      </select>
                      <ChevronDown size={14} aria-hidden="true" />
                    </span>
                  </div>

                  {/* Roleplay Identity: Origin, Appearance, Personality, Backstory */}
                  <CharacterIdentitySuggestion
                    values={identityValues}
                    revisions={identityRevision}
                    locked={identityLocked}
                    allowLockedContext={allowLockedContext}
                    activeField={activeIdentityField}
                    job={identitySuggestion}
                    open={identitySuggestionOpen}
                    notice={identitySuggestionNotice}
                    busy={identitySuggestionBusy}
                    onActivate={setActiveIdentityField}
                    onToggleLock={() => {
                      identityEpoch.current += 1;
                      setIdentityLocked((current) => ({
                        ...current,
                        [activeIdentityField]: !current[activeIdentityField],
                      }));
                    }}
                    onAllowLockedContext={setAllowLockedContext}
                    onAsk={() => { void askIdentitySuggestion(); }}
                    onAccept={acceptIdentitySuggestion}
                    onDiscard={() => {
                      identityEpoch.current += 1;
                      identityDiscarded.current = true;
                      setIdentitySuggestionOpen(false);
                      setIdentitySuggestionNotice('Öneri forma yazılmadı.');
                    }}
                    onDismiss={() => {
                      identityEpoch.current += 1;
                      identityDiscarded.current = true;
                      setIdentitySuggestionOpen(false);
                      setIdentitySuggestionNotice(dismissNotice());
                    }}
                    onPoll={() => { void pollIdentitySuggestion(); }}
                  />
                  <label className="cc-field cc-field-full">
                    <span className="cc-label">Nerelisin / Nerede büyüdün? (Kişisel köken) - İsteğe Bağlı</span>
                    <input
                      className="cc-input cc-literary"
                      value={origin}
                      placeholder="Örn. Neverwinter, Waterdeep ya da kuzeyde küçük bir köy"
                      onFocus={() => setActiveIdentityField('origin')}
                      onChange={(e) => touchIdentity('origin', e.target.value)}
                      maxLength={240}
                      data-testid="input-character-origin"
                    />
                  </label>

                  <label className="cc-field cc-field-full">
                    <span className="cc-label">Görünüş - İsteğe Bağlı</span>
                    <textarea
                      className="cc-textarea cc-literary"
                      value={appearance}
                      placeholder="Boy, kilo, saç/göz rengi, belirgin izler veya giyim tarzı..."
                      onFocus={() => setActiveIdentityField('appearance')}
                      onChange={(e) => touchIdentity('appearance', e.target.value)}
                      maxLength={500}
                      rows={2}
                      data-testid="input-character-appearance"
                    />
                  </label>

                  <label className="cc-field cc-field-full">
                    <span className="cc-label">Kişilik Özellikleri ve İdealler - İsteğe Bağlı</span>
                    <textarea
                      className="cc-textarea cc-literary"
                      value={personality}
                      placeholder="Karakterinin huyları, inançları, konuşma tarzı veya korkuları..."
                      onFocus={() => setActiveIdentityField('personality')}
                      onChange={(e) => touchIdentity('personality', e.target.value)}
                      maxLength={500}
                      rows={2}
                      data-testid="input-character-personality"
                    />
                  </label>

                  <label className="cc-field cc-field-full">
                    <span className="cc-label">Arka Plan Hikâyesi - İsteğe Bağlı</span>
                    <textarea
                      className="cc-textarea cc-literary"
                      value={backstory}
                      placeholder="Geçmişinde yaşadığı kritik bir olay, maceraya atılma nedeni..."
                      onFocus={() => setActiveIdentityField('backstory')}
                      onChange={(e) => touchIdentity('backstory', e.target.value)}
                      maxLength={1000}
                      rows={3}
                      data-testid="input-character-backstory"
                    />
                  </label>
                </div>

                {/* Campaign Start Location */}
                <div className="cc-start-section" aria-labelledby="campaign-start-heading">
                  <div className="cc-start-title-row">
                    <div>
                      <span className="cc-label">Sefer Ayarı</span>
                      <h3 className="cc-start-heading" id="campaign-start-heading">Faerûn Başlangıç Noktası</h3>
                    </div>
                    {selectedRegion && (
                      <span className="cc-start-status">
                        {selectedRegion.coverage_status === 'VERIFIED_PARTIAL' ? 'Kısmi Kaynak Kapsamı' : 'Onaylı Kaynak'}
                      </span>
                    )}
                  </div>

                  <div className="cc-start-fields">
                    <label className="cc-field">
                      <span className="cc-label">Dünya</span>
                      <span className="cc-select-wrap">
                        <select
                          className="cc-input cc-literary"
                          value={selectedSetting?.setting_id ?? ''}
                          onChange={(e) => {
                            setSettingId(e.target.value);
                            setRegionPackId('');
                            setStartingLocationId('');
                          }}
                          disabled={loadingStartOptions || !settings.length || creating}
                          data-testid="select-campaign-setting"
                        >
                          {settings.map((item) => (
                            <option value={item.setting_id} key={item.setting_id}>{item.name}</option>
                          ))}
                        </select>
                        <ChevronDown size={14} aria-hidden="true" />
                      </span>
                    </label>

                    <label className="cc-field">
                      <span className="cc-label">Bölge</span>
                      <span className="cc-select-wrap">
                        <select
                          className="cc-input cc-literary"
                          value={selectedRegion?.region_pack_id ?? ''}
                          onChange={(e) => {
                            setRegionPackId(e.target.value);
                            setStartingLocationId('');
                          }}
                          disabled={loadingStartOptions || !selectedSetting?.regions.length || creating}
                          data-testid="select-campaign-region"
                        >
                          {selectedSetting?.regions.map((item) => (
                            <option value={item.region_pack_id} key={item.region_pack_id}>{item.name}</option>
                          ))}
                        </select>
                        <ChevronDown size={14} aria-hidden="true" />
                      </span>
                    </label>

                    <label className="cc-field">
                      <span className="cc-label">Başlangıç Konumu</span>
                      <span className="cc-select-wrap">
                        <select
                          className="cc-input cc-literary"
                          value={selectedLocation?.entity_id ?? ''}
                          onChange={(e) => setStartingLocationId(e.target.value)}
                          disabled={loadingStartOptions || !selectedRegion?.starting_locations.length || creating}
                          data-testid="select-campaign-location"
                        >
                          {selectedRegion?.starting_locations.map((item) => (
                            <option value={item.entity_id} key={item.entity_id}>{item.name}</option>
                          ))}
                        </select>
                        <ChevronDown size={14} aria-hidden="true" />
                      </span>
                    </label>
                  </div>
                </div>
              </section>
  );
}
