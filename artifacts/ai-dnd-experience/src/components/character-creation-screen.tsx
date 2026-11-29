import { BarbarianStartingLevelControl } from '@/components/barbarian-starting-creation';
import { PaladinStartingLevelControl } from '@/components/paladin-starting-creation';
import { FighterStartingLevelControl, MonkStartingLevelControl, RogueStartingLevelControl } from '@/components/simple-class-starting-creation';
import { readBarbarianStartingCreationOptions, pruneBarbarianDraft } from '@/lib/barbarian-starting-creation';
import { readPaladinStartingCreationOptions, prunePaladinDraft } from '@/lib/paladin-starting-creation';
import { readFighterStartingCreationOptions, pruneFighterDraft, readMonkStartingCreationOptions, pruneMonkDraft, readRogueStartingCreationOptions, pruneRogueDraft } from '@/lib/simple-class-starting-creation';
import { startingCreationPayload } from '@/lib/starting-creation-payload';
import { PreparedCasterStartingLevelControl } from '@/components/prepared-caster-starting-creation';
import { casterOptions, isCasterStartClass, pruneCasterDraft, readClericStartingCreationOptions, readWizardStartingCreationOptions } from '@/lib/prepared-caster-starting-creation';
import { StartingLevelControl, StartingHitPoints, StartingArmorClass, StartingDerivedValue } from '@/components/sorcerer-starting-creation';
import { emptyStartingDraft, changeStartingLevel, pruneStartingDraft, readStartingCreationOptions } from '@/lib/sorcerer-starting-creation';
import { useEffect, useMemo, useRef, useState, type FormEvent } from 'react';
import {
  ArrowLeft,
  ArrowRight,
  Compass,
  RefreshCw,
} from 'lucide-react';
import type {
  CampaignStartOptionsResponse,
  CampaignStartSelection,
  CharacterCreateInput,
  CharacterCreationOptions,
  CharacterCreationCatalogResponse,
} from '@workspace/api-client-react';
import { skillLabel } from '@/lib/skill-label';
import { DEFAULT_CATALOG } from '@/lib/character-catalog-defaults';
import {
  applyObservedJob,
  applySuggestion,
  buildSuggestionRequest,
  jobFromRemote,
  noticeForJob,
  submitIdentitySuggestion,
  type IdentityField,
  type IdentitySuggestionJob,
  type IdentityValues,
} from '@/lib/character-identity-suggestion';
import { customFetch } from '@workspace/api-client-react/custom-fetch';
import {
  getFightingStyleOptions,
  getClassSkillOptions,
  getExpertiseChoiceCount,
  getOriginFeatOptions,
  getRequiredSkillCount,
  getSpeciesBonusSkillCount,
  getSpeciesBonusSkillOptions,
  normalizeCharacterCreationCatalog,
} from '@/lib/character-catalog-normalizer';
import { calculateCharacterPreviewStats } from '@/lib/character-preview-stats';
import classPortraitSheet from '@assets/generated_images/ai-dnd-class-portraits.jpg';
import speciesPortraitSheet from '@assets/generated_images/ai-dnd-species-portraits.jpg';
import halfElfPortrait from '@assets/generated_images/ai-dnd-half-elf-portrait.png';
import { ABILITY_KEYS, ABILITY_NAMES_TR, POINT_BUY_COSTS, STANDARD_ARRAY, formatModifier, presentedClassName, type AbilityKey, type DeathMode } from '@/components/character-creation-shared';
import { AbilitiesStep } from '@/components/creation-steps/abilities-step';
import { ChoicesStep } from '@/components/creation-steps/choices-step';
import { IdentityStep } from '@/components/creation-steps/identity-step';
import { ReviewStep } from '@/components/creation-steps/review-step';
import { ClassStep } from '@/components/creation-steps/class-step';
import { BackgroundStep } from '@/components/creation-steps/background-step';
import { SpeciesStep } from '@/components/creation-steps/species-step';
import { EquipmentStep } from '@/components/creation-steps/equipment-step';
import './character-creation-screen.css';
import { playGateSound, primeGateSound } from '@/lib/gate-sound';
import './cinematic-gate.css';

import { SpellSelectionHeading } from '@/components/creation-steps/spell-selection-heading';
export { SpellSelectionHeading };

type Notice = { tone: 'error' | 'success' | 'warning'; title: string; detail: string };

type CharacterCreationScreenProps = {
  options?: CharacterCreationOptions;
  startOptions?: CampaignStartOptionsResponse;
  catalog?: CharacterCreationCatalogResponse;
  loadingOptions: boolean;
  loadingStartOptions: boolean;
  optionsError: unknown;
  startOptionsError: unknown;
  creating: boolean;
  notice: Notice | null;
  onBack: () => void;
  initialStep?: StepId;
  onCreate: (
    character: CharacterCreateInput,
    campaignStart: CampaignStartSelection,
    deathMode: DeathMode,
  ) => void;
  onRetryOptions: () => void;
  onRetryStartOptions: () => void;
};

const STEPS = [
  { id: 'species', label: '1. Tür', desc: 'Soyun ve ırksal özelliklerin' },
  { id: 'class', label: '2. Sınıf', desc: 'Mesleğin ve dövüş tarzın' },
  { id: 'background', label: '3. Geçmiş', desc: 'Kökenin ve geçmiş yeteneklerin' },
  { id: 'abilities', label: '4. Yetenekler', desc: 'Nitelik puanları ve bonuslar' },
  { id: 'choices', label: '5. Beceriler & Büyü', desc: 'Uzmanlıklar ve büyüler' },
  { id: 'equipment', label: '6. Ekipman', desc: 'Başlangıç teçhizatı' },
  { id: 'identity', label: '7. Kimlik', desc: 'İsim, yönelim ve başlangıç yeri' },
  { id: 'review', label: '8. Karakter Sayfası', desc: 'Son inceleme ve maceraya başlangıç' },
] as const;

type StepId = typeof STEPS[number]['id'];
const CHARACTER_CREATION_LEVEL = 1;

function calculateModifier(score: number): number {
  return Math.floor((score - 10) / 2);
}

export function CharacterCreationScreen({
  options,
  startOptions,
  catalog: propCatalog,
  loadingOptions,
  loadingStartOptions,
  optionsError,
  startOptionsError,
  creating,
  notice,
  initialStep = 'species',
  onBack,
  onCreate,
  onRetryOptions,
  onRetryStartOptions,
}: CharacterCreationScreenProps) {
  const catalog = useMemo(
    () => normalizeCharacterCreationCatalog(propCatalog ?? DEFAULT_CATALOG),
    [propCatalog],
  );

  // Wizard state
  const [currentStep, setCurrentStep] = useState<StepId>(initialStep);
  const [deathMode, setDeathMode] = useState<DeathMode>('PERMADEATH');

  // Form selections (no silent preselection: all start unchosen)
  const [characterClass, setCharacterClass] = useState('');
  const [background, setBackground] = useState('');
  const [species, setSpecies] = useState('');
  const [giantAncestry, setGiantAncestry] = useState('');
  const [name, setName] = useState('');
  const [alignment, setAlignment] = useState('');

  // Character roleplay identity (non-mechanical, player-owned)
  const [origin, setOrigin] = useState('');
  const [appearance, setAppearance] = useState('');
  const [personality, setPersonality] = useState('');
  const [backstory, setBackstory] = useState('');
  const identityDraftId = useRef(crypto.randomUUID());
  const identityRequestLock = useRef(false);
  const identityEpoch = useRef(0);
  const identityDiscarded = useRef(false);
  const suggestionRef = useRef<IdentitySuggestionJob | null>(null);
  const identityLive = useRef({
    revisions: { origin: 0, appearance: 0, personality: 0, backstory: 0 },
    locked: { origin: false, appearance: false, personality: false, backstory: false },
  });
  const [activeIdentityField, setActiveIdentityField] = useState<IdentityField>('origin');
  const [identityRevision, setIdentityRevision] = useState({ origin: 0, appearance: 0, personality: 0, backstory: 0 });
  const [identityLocked, setIdentityLocked] = useState({ origin: false, appearance: false, personality: false, backstory: false });
  const [allowLockedContext, setAllowLockedContext] = useState(false);
  const [identitySuggestion, setIdentitySuggestion] = useState<IdentitySuggestionJob | null>(null);
  const [identitySuggestionOpen, setIdentitySuggestionOpen] = useState(false);
  const [identitySuggestionNotice, setIdentitySuggestionNotice] = useState('');
  const [identitySuggestionBusy, setIdentitySuggestionBusy] = useState(false);

  // Ability scores state
  const [abilityMethod, setAbilityMethod] = useState<'standard_array' | 'point_buy' | null>(null);
  const [baseScores, setBaseScores] = useState<Record<AbilityKey, number>>({
    strength: 10,
    dexterity: 10,
    constitution: 10,
    intelligence: 10,
    wisdom: 10,
    charisma: 10,
  });

  // Background ability bonus allocation
  const [bonusMode, setBonusMode] = useState<'+2/+1' | '+1/+1/+1'>('+2/+1');
  const [bonusTarget2, setBonusTarget2] = useState<AbilityKey | ''>('');
  const [bonusTarget1, setBonusTarget1] = useState<AbilityKey | ''>('');
  const [bonusTargetThree, setBonusTargetThree] = useState<[AbilityKey, AbilityKey, AbilityKey] | null>(null);

  // Class choices
  const [selectedClassSkills, setSelectedClassSkills] = useState<string[]>([]);
  const [selectedExpertiseSkills, setSelectedExpertiseSkills] = useState<string[]>([]);
  const [selectedSpeciesSkills, setSelectedSpeciesSkills] = useState<string[]>([]);
  const [speciesBonusFeat, setSpeciesBonusFeat] = useState('');
  const [fightingStyle, setFightingStyle] = useState('');
  const [equipmentPackage, setEquipmentPackage] = useState<string>('');
  const [backgroundEquipmentOption, setBackgroundEquipmentOption] = useState<'A' | 'B' | ''>('');
  const [artisanTool, setArtisanTool] = useState("Smith's Tools");
  const [selectedLanguages, setSelectedLanguages] = useState<[string, string]>(['', '']);

  // Spell choices
  const [selectedCantrips, setSelectedCantrips] = useState<string[]>([]);
  const [selectedSpells, setSelectedSpells] = useState<string[]>([]);
  const [startingDraft, setStartingDraft] = useState(emptyStartingDraft);
  const startingMetadata = useMemo(
    () => readStartingCreationOptions(propCatalog?.sorcerer_starting_creation),
    [propCatalog?.sorcerer_starting_creation],
  );
  const barbarianStartingMetadata = useMemo(
    () => readBarbarianStartingCreationOptions(propCatalog?.barbarian_starting_creation),
    [propCatalog?.barbarian_starting_creation],
  );
  const fighterStartingMetadata = useMemo(
    () => readFighterStartingCreationOptions(propCatalog?.fighter_starting_creation),
    [propCatalog?.fighter_starting_creation],
  );
  const paladinStartingMetadata = useMemo(
    () => readPaladinStartingCreationOptions(propCatalog?.paladin_starting_creation),
    [propCatalog?.paladin_starting_creation],
  );
  const rogueStartingMetadata = useMemo(
    () => readRogueStartingCreationOptions(propCatalog?.rogue_starting_creation),
    [propCatalog?.rogue_starting_creation],
  );
  const monkStartingMetadata = useMemo(
    () => readMonkStartingCreationOptions(propCatalog?.monk_starting_creation),
    [propCatalog?.monk_starting_creation],
  );
  const casterStarting = useMemo(() => ({ wizard: readWizardStartingCreationOptions(propCatalog?.wizard_starting_creation), cleric: readClericStartingCreationOptions(propCatalog?.cleric_starting_creation) }), [propCatalog?.wizard_starting_creation, propCatalog?.cleric_starting_creation]);
  const startingSources = { caster: casterStarting, sorcerer: startingMetadata, barbarian: barbarianStartingMetadata, fighter: fighterStartingMetadata, paladin: paladinStartingMetadata, rogue: rogueStartingMetadata, monk: monkStartingMetadata };
  const startingValidation = startingCreationPayload(characterClass, startingDraft, { ...startingSources, spells: selectedSpells, cantrips: selectedCantrips });
  useEffect(() => {
    // Sorcerer metadata must never rewrite another class's draft (a Berserker pick is not a Sorcerer subclass).
    if (characterClass === 'Sorcerer') setStartingDraft(draft => pruneStartingDraft(draft, selectedSpells, startingMetadata, selectedCantrips));
  }, [characterClass, selectedSpells, selectedCantrips, startingMetadata, startingDraft]);


  // Campaign start state
  const [settingId, setSettingId] = useState('');
  const [regionPackId, setRegionPackId] = useState('');
  const [startingLocationId, setStartingLocationId] = useState('');

  const settings = startOptions?.settings ?? [];
  const selectedSetting = settings.find((item) => item.setting_id === settingId) ?? settings[0];
  const selectedRegion = selectedSetting?.regions.find(
    (item) => item.region_pack_id === regionPackId,
  ) ?? selectedSetting?.regions[0];
  const selectedLocation = selectedRegion?.starting_locations.find(
    (item) => item.entity_id === startingLocationId,
  ) ?? selectedRegion?.starting_locations[0];
  const hasCampaignStart = Boolean(selectedSetting && selectedRegion && selectedLocation);

  // Sync campaign start selections
  useEffect(() => {
    if (selectedSetting && selectedSetting.setting_id !== settingId) {
      setSettingId(selectedSetting.setting_id);
    }
    if (selectedRegion && selectedRegion.region_pack_id !== regionPackId) {
      setRegionPackId(selectedRegion.region_pack_id);
    }
    if (selectedLocation && selectedLocation.entity_id !== startingLocationId) {
      setStartingLocationId(selectedLocation.entity_id);
    }
  }, [
    regionPackId,
    selectedLocation,
    selectedRegion,
    selectedSetting,
    settingId,
    startingLocationId,
  ]);

  // Catalog lookups
  const classData = useMemo(() => {
    if (!catalog?.classes || !characterClass) return null;
    return (catalog.classes as Record<string, any>)[characterClass] ?? null;
  }, [catalog, characterClass]);
  const fightingStyleOptions = getFightingStyleOptions(classData);

  const backgroundData = useMemo(() => {
    if (!catalog?.backgrounds || !background) return null;
    return (catalog.backgrounds as Record<string, any>)[background] ?? null;
  }, [background, catalog]);

  const speciesData = useMemo(() => {
    if (!catalog?.races || !species) return null;
    return (catalog.races as Record<string, any>)[species] ?? null;
  }, [catalog, species]);

  const speciesBonusSkillCount = getSpeciesBonusSkillCount(speciesData);
  const speciesBonusSkillOptions = useMemo(
    () => getSpeciesBonusSkillOptions(catalog?.skills, speciesBonusSkillCount),
    [catalog?.skills, speciesBonusSkillCount],
  );
  const originFeatOptions = useMemo(
    () => getOriginFeatOptions(catalog?.origin_feats, backgroundData?.origin_feat),
    [backgroundData?.origin_feat, catalog?.origin_feats],
  );
  const selectedSpeciesBonusFeat = originFeatOptions.find(
    (feat) => feat.id === speciesBonusFeat,
  );

  const availableSpellsForClass = useMemo(() => {
    if (!catalog?.spells_catalog || !characterClass) return { cantrips: [], level_1: [] };
    const sc = (catalog.spells_catalog as Record<string, any>)[characterClass];
    return sc ?? { cantrips: [], level_1: [] };
  }, [catalog, characterClass]);

  // Allowed background bonus attributes
  const allowedBonusAttributes: AbilityKey[] = useMemo(() => {
    const options = backgroundData?.ability_bonuses_options;
    if (!Array.isArray(options)) return [];
    return options.filter((ability: string): ability is AbilityKey =>
      ABILITY_KEYS.includes(ability as AbilityKey),
    );
  }, [backgroundData]);

  // Ensure background bonus picks are valid when background changes
  useEffect(() => {
    if (bonusTarget2 && !allowedBonusAttributes.includes(bonusTarget2 as AbilityKey)) {
      setBonusTarget2('');
    }
    if (bonusTarget1 && !allowedBonusAttributes.includes(bonusTarget1 as AbilityKey)) {
      setBonusTarget1('');
    }
    if (allowedBonusAttributes.length >= 3) {
      setBonusTargetThree([allowedBonusAttributes[0], allowedBonusAttributes[1], allowedBonusAttributes[2]]);
    }
  }, [allowedBonusAttributes, bonusTarget1, bonusTarget2]);

  // Reset skills and spells when class changes so player explicitly chooses
  useEffect(() => {
    setSelectedClassSkills([]);
    setSelectedExpertiseSkills([]);
    setSelectedCantrips([]);
    setSelectedSpells([]);
    setStartingDraft(emptyStartingDraft());
    setFightingStyle('');
    setEquipmentPackage('');
  }, [characterClass]);

  useEffect(() => {
    setSelectedSpeciesSkills([]);
    setSpeciesBonusFeat('');
  }, [background, species]);

  // Calculate background ability bonuses
  const calculatedBackgroundBonuses = useMemo<Record<AbilityKey, number>>(() => {
    const bonuses: Record<AbilityKey, number> = {
      strength: 0, dexterity: 0, constitution: 0, intelligence: 0, wisdom: 0, charisma: 0,
    };
    if (bonusMode === '+2/+1') {
      if (bonusTarget2) bonuses[bonusTarget2 as AbilityKey] = 2;
      if (bonusTarget1) bonuses[bonusTarget1 as AbilityKey] = (bonuses[bonusTarget1 as AbilityKey] || 0) + 1;
    } else if (bonusTargetThree) {
      for (const k of bonusTargetThree) {
        bonuses[k] = (bonuses[k] || 0) + 1;
      }
    }
    return bonuses;
  }, [bonusMode, bonusTarget1, bonusTarget2, bonusTargetThree]);

  // Final ability scores & modifiers
  const finalAbilityScores = useMemo<Record<AbilityKey, number>>(() => {
    const result: Record<AbilityKey, number> = {} as any;
    for (const key of ABILITY_KEYS) {
      result[key] = (baseScores[key] ?? 10) + (calculatedBackgroundBonuses[key] ?? 0);
    }
    return result;
  }, [baseScores, calculatedBackgroundBonuses]);

  useEffect(() => {
    setStartingDraft(draft => draft.level4ConConfirmed ? { ...draft, level4ConConfirmed: false } : draft);
  }, [species, background, finalAbilityScores]);

  const modifiers = useMemo<Record<AbilityKey, number>>(() => {
    const result: Record<AbilityKey, number> = {} as any;
    for (const key of ABILITY_KEYS) {
      result[key] = calculateModifier(finalAbilityScores[key]);
    }
    return result;
  }, [finalAbilityScores]);

  // Derived statistics
  const derivedStats = useMemo(() => {
    const dexMod = modifiers.dexterity ?? 0;
    const wisMod = modifiers.wisdom ?? 0;
    const previewStats = calculateCharacterPreviewStats({
      characterClass,
      classData,
      speciesData,
      backgroundData,
      abilityScores: finalAbilityScores,
      equipmentPackage,
      backgroundEquipmentOption,
      fightingStyle,
      speciesBonusFeat,
      originFeats: catalog.origin_feats,
      equipmentRules: catalog.equipment_rules,
    });
    const hp = previewStats.hp;
    const baseAc = previewStats.ac;
    const hasShield = previewStats.hasShield;
    const speed = speciesData?.speed ?? '9 metre (30 ft)';
    const initiative = dexMod;
    const proficiencyBonus = 2;

    const bgSkills = (backgroundData?.skills ?? []) as string[];
    const allSkills = Array.from(
      new Set([...bgSkills, ...selectedClassSkills, ...selectedSpeciesSkills]),
    );

    const isPerceptionProficient = allSkills.includes('Perception');
    const passivePerception = 10 + wisMod + (isPerceptionProficient ? proficiencyBonus : 0);

    let spellSaveDc: number | null = null;
    let spellAttackBonus: number | null = null;
    if (classData?.is_spellcaster) {
      const spellAbility = (classData.spellcasting_ability ?? 'intelligence') as AbilityKey;
      const spellMod = modifiers[spellAbility] ?? 0;
      spellSaveDc = 8 + proficiencyBonus + spellMod;
      spellAttackBonus = proficiencyBonus + spellMod;
    }

    return {
      hp,
      ac: baseAc,
      speed,
      initiative,
      proficiencyBonus,
      passivePerception,
      allSkills,
      spellSaveDc,
      spellAttackBonus,
      hasShield,
    };
  }, [
    backgroundData,
    backgroundEquipmentOption,
    catalog,
    characterClass,
    classData,
    equipmentPackage,
    finalAbilityScores,
    fightingStyle,
    modifiers,
    selectedClassSkills,
    selectedSpeciesSkills,
    speciesBonusFeat,
    speciesData,
  ]);

  // A Primal Knowledge pick the character now owns (species/background/class change) or the source no longer offers is cleared, never submitted.
  useEffect(() => {
    if (characterClass === 'Barbarian') setStartingDraft(draft => pruneBarbarianDraft(draft, barbarianStartingMetadata, derivedStats.allSkills));
  }, [characterClass, barbarianStartingMetadata, derivedStats.allSkills]);
  useEffect(() => {
    if (characterClass === 'Fighter') setStartingDraft(draft => pruneFighterDraft(draft, fighterStartingMetadata));
    if (characterClass === 'Rogue') setStartingDraft(draft => pruneRogueDraft(draft, rogueStartingMetadata));
    if (isCasterStartClass(characterClass)) setStartingDraft(draft => pruneCasterDraft(characterClass, draft, casterOptions(characterClass, casterStarting), selectedSpells, selectedCantrips));
  }, [characterClass, fighterStartingMetadata, rogueStartingMetadata, casterStarting, selectedSpells, selectedCantrips]);
  useEffect(() => {
    if (characterClass === 'Monk') setStartingDraft(draft => pruneMonkDraft(draft, monkStartingMetadata));
  }, [characterClass, monkStartingMetadata]);
  useEffect(() => {
    if (characterClass === 'Paladin') setStartingDraft(draft => prunePaladinDraft(draft, paladinStartingMetadata));
  }, [characterClass, paladinStartingMetadata]);

  // Point Buy calculation
  const pointBuyRemaining = useMemo(() => {
    let spent = 0;
    for (const key of ABILITY_KEYS) {
      const val = baseScores[key] ?? 8;
      spent += POINT_BUY_COSTS[val] ?? 0;
    }
    return 27 - spent;
  }, [baseScores]);

  // Standard Array validation
  const isStandardArrayValid = useMemo(() => {
    if (abilityMethod !== 'standard_array') return false;
    const sorted = Object.values(baseScores).slice().sort((a, b) => b - a);
    return sorted.length === 6 && STANDARD_ARRAY.every((v, i) => sorted[i] === v);
  }, [abilityMethod, baseScores]);

  // Validation helpers
  const classSkillOptions = useMemo(
    () => getClassSkillOptions(classData?.skill_options),
    [classData],
  );
  const requiredClassSkillCount = getRequiredSkillCount(classData?.skill_count);
  const requiredExpertiseCount = getExpertiseChoiceCount(
    classData?.expertise_progression,
    CHARACTER_CREATION_LEVEL,
  );
  const isExpertiseValid =
    selectedExpertiseSkills.length === requiredExpertiseCount &&
    selectedExpertiseSkills.every((skill) => derivedStats.allSkills.includes(skill));
  const isSkillsValid =
    selectedClassSkills.length === requiredClassSkillCount &&
    selectedSpeciesSkills.length === speciesBonusSkillCount;

  useEffect(() => {
    const allowedSkills = new Set(derivedStats.allSkills);
    setSelectedExpertiseSkills((selected) => {
      const next = selected
        .filter((skill) => allowedSkills.has(skill))
        .slice(0, requiredExpertiseCount);
      return next.length === selected.length ? selected : next;
    });
  }, [derivedStats.allSkills, requiredExpertiseCount]);

  const requiredCantripsCount = classData?.cantrips_count ?? 0;
  const isCantripsValid = !classData?.is_spellcaster || selectedCantrips.length === requiredCantripsCount;

  const requiredSpellsCount = classData?.spells_count ?? 0;
  const isSpellsValid = !classData?.is_spellcaster || selectedSpells.length === requiredSpellsCount;

  const isPointBuyValid = abilityMethod === 'point_buy' && pointBuyRemaining === 0;

  const isStepValid = (stepId: StepId): boolean => {
    switch (stepId) {
      case 'class':
        return Boolean(characterClass) && (startingDraft.startingLevel === 1 || (characterClass === 'Sorcerer' && !!startingMetadata) || (characterClass === 'Barbarian' && !!barbarianStartingMetadata?.supported_starting_levels.includes(startingDraft.startingLevel)) || (characterClass === 'Rogue' && !!rogueStartingMetadata?.supported_starting_levels.includes(startingDraft.startingLevel)) || (characterClass === 'Monk' && !!monkStartingMetadata?.supported_starting_levels.includes(startingDraft.startingLevel)) || (characterClass === 'Fighter' && !!fighterStartingMetadata?.supported_starting_levels.includes(startingDraft.startingLevel)) || (characterClass === 'Paladin' && !!paladinStartingMetadata?.supported_starting_levels.includes(startingDraft.startingLevel)) || (isCasterStartClass(characterClass) && !!casterOptions(characterClass, casterStarting)?.supported_starting_levels.includes(startingDraft.startingLevel)));
      case 'background':
        return Boolean(
          background &&
          (
            !(Number(speciesData?.origin_feat_bonus_count) > 0) ||
            originFeatOptions.some((feat) => feat.id === speciesBonusFeat)
          )
        );
      case 'species':
        return Boolean(species);
      case 'abilities': {
        if (!abilityMethod) return false;
        if (abilityMethod === 'standard_array' && !isStandardArrayValid) return false;
        if (abilityMethod === 'point_buy' && !isPointBuyValid) return false;
        if (bonusMode === '+2/+1') {
          return Boolean(
            bonusTarget2 &&
            bonusTarget1 &&
            bonusTarget2 !== bonusTarget1 &&
            allowedBonusAttributes.includes(bonusTarget2 as AbilityKey) &&
            allowedBonusAttributes.includes(bonusTarget1 as AbilityKey)
          );
        }
        return Boolean(
          bonusTargetThree &&
          new Set(bonusTargetThree).size === 3 &&
          bonusTargetThree.every((ability) => allowedBonusAttributes.includes(ability))
        );
      }
      case 'choices': {
        if (!startingValidation.ok) return false;
        if (!isSkillsValid || !isExpertiseValid) return false;
        if (characterClass === 'Fighter' && !fightingStyle) return false;
        if (classData?.is_spellcaster) {
          if (!isCantripsValid || !isSpellsValid) return false;
        }
        return true;
      }
      case 'equipment':
        return Boolean(equipmentPackage && backgroundEquipmentOption);
      case 'identity':
        return Boolean(
          name.trim().length >= 1 &&
          name.trim().length <= 40 &&
          alignment &&
          selectedLanguages[0] &&
          selectedLanguages[1] &&
          selectedLanguages[0] !== selectedLanguages[1] &&
          hasCampaignStart
        );
      case 'review':
        return isFormValid;
      default:
        return true;
    }
  };

  const getStepValidationHint = (stepId: StepId): string => {
    switch (stepId) {
      case 'class':
        return startingDraft.startingLevel > 1 && !(characterClass === 'Barbarian' ? barbarianStartingMetadata : characterClass === 'Fighter' ? fighterStartingMetadata : characterClass === 'Rogue' ? rogueStartingMetadata : characterClass === 'Monk' ? monkStartingMetadata : characterClass === 'Paladin' ? paladinStartingMetadata : isCasterStartClass(characterClass) ? casterOptions(characterClass, casterStarting) : startingMetadata) ? 'Seviye kataloğunu yeniden deneyin veya seviye 1 seçin.' : 'İlerlemek için bir sınıf seçin.';
      case 'background':
        if (!background) return 'İlerlemek için bir geçmiş seçin.';
        if (
          Number(speciesData?.origin_feat_bonus_count) > 0 &&
          !originFeatOptions.some((feat) => feat.id === speciesBonusFeat)
        ) {
          return 'İnsan için geçmiş hünerinden farklı bir ek Başlangıç Hüneri seçmelisin.';
        }
        return '';
      case 'species':
        if (!species) return 'İlerlemek için bir tür seçin.';
        if (species === 'Goliath' && !giantAncestry) {
          return 'Devsoylu karakterin için bir Dev Atası seçmelisin.';
        }
        return '';
      case 'abilities': {
        if (!abilityMethod) return 'Lütfen bir yetenek puanı yöntemi seçin.';
        if (abilityMethod === 'standard_array' && !isStandardArrayValid) {
          return 'Standart dizideki her değer (15, 14, 13, 12, 10, 8) yalnızca bir niteliğe atanmalıdır.';
        }
        if (abilityMethod === 'point_buy' && pointBuyRemaining !== 0) {
          return `Puan satın almada 27 puanın tamamı harcanmalıdır (Kalan: ${pointBuyRemaining}).`;
        }
        if (bonusMode === '+2/+1' && (!bonusTarget2 || !bonusTarget1 || bonusTarget2 === bonusTarget1)) {
          return 'Geçmiş bonusu için iki farklı nitelik seçin (+2 ve +1).';
        }
        return '';
      }
      case 'choices': {
        if (!startingValidation.ok) return startingValidation.message;
        if (selectedClassSkills.length !== requiredClassSkillCount) {
          return `Sınıfın için ${requiredClassSkillCount} beceri seçmelisin (${selectedClassSkills.length}/${requiredClassSkillCount} seçildi).`;
        }
        if (selectedSpeciesSkills.length !== speciesBonusSkillCount) {
          return `${species} için ${speciesBonusSkillCount} ek tür becerisi seçmelisin (${selectedSpeciesSkills.length}/${speciesBonusSkillCount} seçildi).`;
        }
        if (characterClass === 'Fighter' && !fightingStyle) {
          return 'Lütfen bir dövüş tarzı (fighting style) seçin.';
        }
        if (classData?.is_spellcaster) {
          if (!isCantripsValid) {
            return `${requiredCantripsCount} büyü sözü (cantrip) seçmelisin (${selectedCantrips.length}/${requiredCantripsCount} seçildi).`;
          }
          if (!isSpellsValid) {
            return `${requiredSpellsCount} 1. seviye büyü seçmelisin (${selectedSpells.length}/${requiredSpellsCount} seçildi).`;
          }
        }
        return '';
      }
      case 'equipment': {
        if (!equipmentPackage) return 'Lütfen bir sınıf ekipman paketi seçin.';
        if (!backgroundEquipmentOption) return 'Lütfen arka plan teçhizat seçeneği (A veya B) seçin.';
        return '';
      }
      case 'identity': {
        if (!name.trim()) return 'Karakterine bir isim vermelisin.';
        if (!alignment) return 'Ahlaki yönelim seçmelisin.';
        if (!selectedLanguages[0] || !selectedLanguages[1] || selectedLanguages[0] === selectedLanguages[1]) {
          return 'Birbirinden farklı 2 ek dil seçmelisin.';
        }
        if (!hasCampaignStart) return 'Başlangıç konumu seçmelisin.';
        return '';
      }
      default:
        return '';
    }
  };

  const isFormValid = Boolean(
    characterClass &&
    background &&
    isStepValid('species') &&
    name.trim() &&
    alignment &&
    selectedLanguages[0] &&
    selectedLanguages[1] &&
    selectedLanguages[0] !== selectedLanguages[1] &&
    isStepValid('abilities') &&
    isStepValid('choices') &&
    isStepValid('equipment') &&
    hasCampaignStart
  );

  // Submit final character to start campaign
  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    if (!isFormValid || !selectedSetting || !selectedRegion || !selectedLocation || creating) return;

    const campaignStart: CampaignStartSelection = {
      setting_id: selectedSetting.setting_id,
      region_pack_id: selectedRegion.region_pack_id,
      region_id: selectedRegion.region_id,
      starting_location_id: selectedLocation.entity_id,
    };

    const progression = startingCreationPayload(characterClass, startingDraft, { ...startingSources, spells: selectedSpells, cantrips: selectedCantrips, ownedSkills: derivedStats.allSkills });
    if (!progression.ok) return;

    const characterInput: CharacterCreateInput = {
      ...progression.fields,
      mode: 'custom',
      name: name.trim(),
      class: characterClass,
      species,
      giant_ancestry: species === 'Goliath' && giantAncestry
        ? giantAncestry as CharacterCreateInput['giant_ancestry']
        : undefined,
      background,
      alignment,
      ability_score_method: abilityMethod!,
      ability_scores: baseScores,
      background_ability_bonuses: calculatedBackgroundBonuses,
      proficient_skills: derivedStats.allSkills,
      expertise_skills: selectedExpertiseSkills,
      species_bonus_skills: selectedSpeciesSkills,
      proficient_tools: [background === 'Artisan' ? artisanTool : backgroundData?.tool ?? 'Tools'],
      origin_feat: backgroundData?.origin_feat,
      species_bonus_feat: speciesBonusFeat || undefined,
      fighting_style: characterClass === 'Fighter' ? fightingStyle : undefined,
      equipment_package: equipmentPackage,
      equipment_choices: classData?.equipment_packages?.find((p: any) => p.id === equipmentPackage)?.items ?? [],
      background_equipment_option: backgroundEquipmentOption as 'A' | 'B',
      languages: ['Common', ...selectedLanguages],
      cantrips: selectedCantrips,
      spells: selectedSpells,
      origin: origin.trim() || undefined,
      appearance: appearance.trim() || undefined,
      personality: personality.trim() || undefined,
      backstory: backstory.trim() || undefined,
    };

    onCreate(characterInput, campaignStart, deathMode);
  };

  useEffect(() => {
    const root = document.querySelector('[data-testid="screen-character-creation"]');
    if (!root) return;
    root.querySelectorAll<HTMLElement>('.cc-choice-card, .cc-choice-card-sm').forEach((node) => {
      if (node.tabIndex < 0) node.tabIndex = 0;
      if (!node.hasAttribute('role')) node.setAttribute('role', 'button');
    });
  }, [currentStep, catalog, characterClass, background, species, equipmentPackage]);

  useEffect(() => {
    identityEpoch.current += 1;
  }, [currentStep]);

  const identityValues: IdentityValues = { origin, appearance, personality, backstory };
  identityLive.current = {
    revisions: identityRevision,
    locked: identityLocked,
  };

  function touchIdentity(field: IdentityField, value: string) {
    identityEpoch.current += 1;
    if (field === 'origin') setOrigin(value);
    if (field === 'appearance') setAppearance(value);
    if (field === 'personality') setPersonality(value);
    if (field === 'backstory') setBackstory(value);
    setIdentityRevision((current) => ({ ...current, [field]: current[field] + 1 }));
  }

  async function askIdentitySuggestion() {
    if (identityRequestLock.current) return;
    const field = activeIdentityField;
    if (identityLocked[field]) {
      setIdentitySuggestionNotice('Kilitli alan değişmez.');
      return;
    }
    identityRequestLock.current = true;
    identityDiscarded.current = false;
    setIdentitySuggestionBusy(true);
    setIdentitySuggestionOpen(true);
    const requestId = crypto.randomUUID();
    const epoch = identityEpoch.current;
    const baseText = identityValues[field];
    const body = buildSuggestionRequest({
      draftId: identityDraftId.current,
      requestId,
      field,
      revision: identityRevision[field],
      values: identityValues,
      locked: identityLocked,
      allowLockedContext,
      name,
      species,
      characterClass,
    });
    const pending: IdentitySuggestionJob = {
      requestId,
      draftId: identityDraftId.current,
      field,
      revision: identityRevision[field],
      baseText,
      status: 'pending',
      suggestion: null,
      code: null,
    };
    suggestionRef.current = pending;
    setIdentitySuggestion(pending);
    const gate = {
      requestId,
      draftId: identityDraftId.current,
      field,
      revision: identityRevision[field],
      epoch,
    };
    try {
      const job = await submitIdentitySuggestion(
        (payload) => customFetch('/api/game/character-identity-suggestions', {
          method: 'POST',
          body: JSON.stringify(payload),
        }),
        (id) => customFetch(`/api/game/character-identity-suggestions/${id}`),
        body,
        baseText,
      );
      commitObservedSuggestion(job, gate);
    } finally {
      identityRequestLock.current = false;
      setIdentitySuggestionBusy(false);
    }
  }

  function commitObservedSuggestion(
    observed: IdentitySuggestionJob,
    gate: { requestId: string; draftId: string; field: IdentityField; revision: number; epoch: number },
  ) {
    const next = applyObservedJob(suggestionRef.current, observed, {
      ...gate,
      currentEpoch: identityEpoch.current,
      currentRevision: identityLive.current.revisions[gate.field],
      locked: identityLive.current.locked[gate.field],
      discarded: identityDiscarded.current,
    });
    if (!next || next === suggestionRef.current) return;
    suggestionRef.current = next;
    setIdentitySuggestion(next);
    setIdentitySuggestionNotice(noticeForJob(next.status, next.code));
  }

  async function pollIdentitySuggestion() {
    const expected = suggestionRef.current;
    if (!expected) return;
    const gate = {
      requestId: expected.requestId,
      draftId: expected.draftId,
      field: expected.field,
      revision: expected.revision,
      epoch: identityEpoch.current,
    };
    try {
      const remote = await Promise.race([
        customFetch<{
          status: IdentitySuggestionJob['status'];
          suggestion?: string | null;
          code?: string | null;
        }>(`/api/game/character-identity-suggestions/${expected.requestId}`),
        new Promise<never>((_resolve, reject) => {
          setTimeout(() => reject(new Error('status-timeout')), 8000);
        }),
      ]);
      commitObservedSuggestion(jobFromRemote({
        request_id: expected.requestId,
        draft_id: expected.draftId,
        field: expected.field,
        input_revision: expected.revision,
        status: remote.status,
        suggestion: remote.suggestion,
        code: remote.code,
      }, expected.baseText), gate);
    } catch {
      const current = suggestionRef.current;
      if (current?.status === 'ready' && current.suggestion) return;
      if (
        identityEpoch.current === gate.epoch
        && !identityDiscarded.current
        && current?.requestId === gate.requestId
      ) {
        setIdentitySuggestionNotice(noticeForJob(current.status, 'status_unavailable'));
      }
    }
  }

  function acceptIdentitySuggestion() {
    const result = applySuggestion(identityValues, identitySuggestion, identityRevision, identityLocked);
    if (!result.applied || !identitySuggestion) {
      setIdentitySuggestionNotice('Bu öneri artık uygulanamaz.');
      return;
    }
    const text = result.values[identitySuggestion.field];
    if (identitySuggestion.field === 'origin') setOrigin(text);
    if (identitySuggestion.field === 'appearance') setAppearance(text);
    if (identitySuggestion.field === 'personality') setPersonality(text);
    if (identitySuggestion.field === 'backstory') setBackstory(text);
    setIdentityRevision((current) => ({
      ...current,
      [identitySuggestion.field]: current[identitySuggestion.field] + 1,
    }));
    setIdentitySuggestionOpen(false);
    setIdentitySuggestionNotice('Öneri bu alana yazıldı. Sayfa yenilenirse form metni kaybolur.');
  }

  return (
    <main className="character-creation-screen dnd-frame dnd-creation cinematic-create gate-fade" data-testid="screen-character-creation" onClick={(event) => {
      const target = event.target as HTMLElement;
      if (target.closest('.cc-choice-card')) { primeGateSound(); playGateSound('select'); }
    }} onKeyDown={(event) => {
      const target = event.target as HTMLElement;
      if ((event.key === 'Enter' || event.key === ' ') && target.matches('.cc-choice-card, .cc-choice-card-sm')) {
        event.preventDefault();
        target.click();
      }
    }}>
      <div className="cc-shell">
        {/* Top Header */}
        <header className="cc-header">
          <div className="cc-brand" aria-label="Unwritten">
            <span className="cc-brand-mark"><Compass size={17} strokeWidth={1.3} /></span>
            <span>
              <strong>Unwritten</strong>
              <small>Solo Sefer · {selectedRegion?.name ?? 'Kanonik Başlangıç Yeri'}</small>
            </span>
          </div>

          <button
            type="button"
            className="cc-back"
            onClick={onBack}
            data-testid="button-back-character-creation"
          >
            <ArrowLeft size={13} /> Geri dön
          </button>
        </header>

        {/* Intro Banner */}
        <section className="cc-content">
          <div className="cc-intro">
            <div>
              <div className="cc-label">Karakter Defteri</div>
              <h1 className="cc-display">Karakterini Yarat.</h1>
              <p className="cc-literary">Her karar sana ait; kurallar ve zarlar yolunu belirleyecek.</p>
            </div>
          </div>

          {/* Stepper Navigation */}
          <nav className="cc-steps-nav" aria-label="Karakter yaratım adımları">
            {STEPS.map((step, idx) => {
              const isActive = currentStep === step.id;
              const canNavigate = STEPS.slice(0, idx).every((s) => isStepValid(s.id));
              return (
                <button
                  key={step.id}
                  type="button"
                  disabled={!canNavigate}
                  className={`cc-step-btn ${isActive ? 'active' : ''} ${!canNavigate ? 'disabled' : ''}`}
                  onClick={() => { if (!canNavigate) return; identityEpoch.current += 1; setCurrentStep(step.id); }}
                >
                  <span className="cc-step-title">{step.label}</span>
                  <small className="cc-step-desc">{step.desc}</small>
                </button>
              );
            })}
          </nav>

          <form className="cc-main-form" onSubmit={handleSubmit}>
            <div className="cc-step-stage">
            {characterClass === 'Sorcerer' && startingDraft.startingLevel > 1 && !startingMetadata && currentStep !== 'class' && (
              <StartingLevelControl draft={startingDraft} metadata={startingMetadata} disabled={creating} onRetry={onRetryOptions}
                onChange={level => setStartingDraft(draft => changeStartingLevel(draft, level))} />
            )}
            {startingDraft.startingLevel > 1 && !casterOptions(characterClass, casterStarting) && currentStep !== 'class' && <PreparedCasterStartingLevelControl characterClass={characterClass} sources={casterStarting} draft={startingDraft} disabled={creating} onRetry={onRetryOptions} onChange={level => setStartingDraft(draft => changeStartingLevel(draft, level))} />}
            {characterClass === 'Paladin' && startingDraft.startingLevel > 1 && !paladinStartingMetadata && currentStep !== 'class' && (
              <PaladinStartingLevelControl draft={startingDraft} metadata={paladinStartingMetadata} disabled={creating} onRetry={onRetryOptions}
                onChange={level => setStartingDraft(draft => changeStartingLevel(draft, level))} />
            )}
            {characterClass === 'Rogue' && startingDraft.startingLevel > 1 && !rogueStartingMetadata && currentStep !== 'class' && (
              <RogueStartingLevelControl draft={startingDraft} metadata={rogueStartingMetadata} disabled={creating} onRetry={onRetryOptions}
                onChange={level => setStartingDraft(draft => changeStartingLevel(draft, level))} />
            )}
            {characterClass === 'Fighter' && startingDraft.startingLevel > 1 && !fighterStartingMetadata && currentStep !== 'class' && (
              <FighterStartingLevelControl draft={startingDraft} metadata={fighterStartingMetadata} disabled={creating} onRetry={onRetryOptions}
                onChange={level => setStartingDraft(draft => changeStartingLevel(draft, level))} />
            )}
            {characterClass === 'Monk' && startingDraft.startingLevel > 1 && !monkStartingMetadata && currentStep !== 'class' && (
              <MonkStartingLevelControl draft={startingDraft} metadata={monkStartingMetadata} disabled={creating} onRetry={onRetryOptions}
                onChange={level => setStartingDraft(draft => changeStartingLevel(draft, level))} />
            )}
            {characterClass === 'Barbarian' && startingDraft.startingLevel > 1 && !barbarianStartingMetadata && currentStep !== 'class' && (
              <BarbarianStartingLevelControl draft={startingDraft} metadata={barbarianStartingMetadata} disabled={creating} onRetry={onRetryOptions}
                onChange={level => setStartingDraft(draft => changeStartingLevel(draft, level))} />
            )}
            {/* STEP 1: CLASS */}
            {currentStep === 'class' && (
              <ClassStep characterClass={characterClass} catalog={catalog} setCharacterClass={setCharacterClass} startingDraft={startingDraft} startingMetadata={startingMetadata} creating={creating} onRetryOptions={onRetryOptions} setStartingDraft={setStartingDraft} paladinStartingMetadata={paladinStartingMetadata} rogueStartingMetadata={rogueStartingMetadata} fighterStartingMetadata={fighterStartingMetadata} monkStartingMetadata={monkStartingMetadata} barbarianStartingMetadata={barbarianStartingMetadata} casterStarting={casterStarting} classPortraitSheet={classPortraitSheet} />
            )}

            {/* STEP 2: BACKGROUND */}
            {currentStep === 'background' && (
              <BackgroundStep background={background} catalog={catalog} setBackground={setBackground} speciesData={speciesData} originFeatOptions={originFeatOptions} speciesBonusFeat={speciesBonusFeat} setSpeciesBonusFeat={setSpeciesBonusFeat} selectedSpeciesBonusFeat={selectedSpeciesBonusFeat} onRetryOptions={onRetryOptions} />
            )}

            {/* STEP 3: SPECIES */}
            {currentStep === 'species' && (
              <SpeciesStep species={species} catalog={catalog} setGiantAncestry={setGiantAncestry} setSpecies={setSpecies} speciesData={speciesData} giantAncestry={giantAncestry} speciesPortraitSheet={speciesPortraitSheet} halfElfPortrait={halfElfPortrait} />
            )}

            {/* STEP 4: ABILITY SCORES */}
            {currentStep === 'abilities' && (
              <AbilitiesStep abilityMethod={abilityMethod} setAbilityMethod={setAbilityMethod} setBaseScores={setBaseScores} pointBuyRemaining={pointBuyRemaining} baseScores={baseScores} calculatedBackgroundBonuses={calculatedBackgroundBonuses} finalAbilityScores={finalAbilityScores} modifiers={modifiers} backgroundData={backgroundData} background={background} allowedBonusAttributes={allowedBonusAttributes} bonusMode={bonusMode} setBonusMode={setBonusMode} bonusTarget2={bonusTarget2} setBonusTarget2={setBonusTarget2} bonusTarget1={bonusTarget1} setBonusTarget1={setBonusTarget1} />
            )}

            {/* STEP 5: CHOICES & SPELLS */}
            {currentStep === 'choices' && (
              <ChoicesStep selectedClassSkills={selectedClassSkills} requiredClassSkillCount={requiredClassSkillCount} classSkillOptions={classSkillOptions} backgroundData={backgroundData} selectedSpeciesSkills={selectedSpeciesSkills} setSelectedClassSkills={setSelectedClassSkills} catalog={catalog} speciesBonusSkillCount={speciesBonusSkillCount} species={species} speciesBonusSkillOptions={speciesBonusSkillOptions} setSelectedSpeciesSkills={setSelectedSpeciesSkills} onRetryOptions={onRetryOptions} requiredExpertiseCount={requiredExpertiseCount} selectedExpertiseSkills={selectedExpertiseSkills} derivedStats={derivedStats} setSelectedExpertiseSkills={setSelectedExpertiseSkills} characterClass={characterClass} fightingStyleOptions={fightingStyleOptions} fightingStyle={fightingStyle} setFightingStyle={setFightingStyle} classData={classData} requiredCantripsCount={requiredCantripsCount} selectedCantrips={selectedCantrips} availableSpellsForClass={availableSpellsForClass} setSelectedCantrips={setSelectedCantrips} requiredSpellsCount={requiredSpellsCount} selectedSpells={selectedSpells} startingDraft={startingDraft} startingMetadata={startingMetadata} creating={creating} setSelectedSpells={setSelectedSpells} setStartingDraft={setStartingDraft} casterStarting={casterStarting} paladinStartingMetadata={paladinStartingMetadata} rogueStartingMetadata={rogueStartingMetadata} fighterStartingMetadata={fighterStartingMetadata} monkStartingMetadata={monkStartingMetadata} barbarianStartingMetadata={barbarianStartingMetadata} />
            )}

            {/* STEP 6: EQUIPMENT */}
            {currentStep === 'equipment' && (
              <EquipmentStep characterClass={characterClass} propCatalog={propCatalog} equipmentPackage={equipmentPackage} background={background} backgroundEquipmentOption={backgroundEquipmentOption} classData={classData} setEquipmentPackage={setEquipmentPackage} setBackgroundEquipmentOption={setBackgroundEquipmentOption} artisanTool={artisanTool} setArtisanTool={setArtisanTool} backgroundData={backgroundData} />
            )}

            {/* STEP 7: IDENTITY & CAMPAIGN START */}
            {currentStep === 'identity' && (
              <IdentityStep name={name} setName={setName} alignment={alignment} setAlignment={setAlignment} selectedLanguages={selectedLanguages} setSelectedLanguages={setSelectedLanguages} identityValues={identityValues} identityRevision={identityRevision} identityLocked={identityLocked} allowLockedContext={allowLockedContext} activeIdentityField={activeIdentityField} identitySuggestion={identitySuggestion} identitySuggestionOpen={identitySuggestionOpen} identitySuggestionNotice={identitySuggestionNotice} identitySuggestionBusy={identitySuggestionBusy} setActiveIdentityField={setActiveIdentityField} identityEpoch={identityEpoch} setIdentityLocked={setIdentityLocked} setAllowLockedContext={setAllowLockedContext} askIdentitySuggestion={askIdentitySuggestion} acceptIdentitySuggestion={acceptIdentitySuggestion} identityDiscarded={identityDiscarded} setIdentitySuggestionOpen={setIdentitySuggestionOpen} setIdentitySuggestionNotice={setIdentitySuggestionNotice} pollIdentitySuggestion={pollIdentitySuggestion} origin={origin} touchIdentity={touchIdentity} appearance={appearance} personality={personality} backstory={backstory} selectedRegion={selectedRegion} selectedSetting={selectedSetting} setSettingId={setSettingId} setRegionPackId={setRegionPackId} setStartingLocationId={setStartingLocationId} loadingStartOptions={loadingStartOptions} settings={settings} creating={creating} selectedLocation={selectedLocation} />
            )}

            {/* STEP 8: REVIEW & CONFIRM */}
            {currentStep === 'review' && (
              <ReviewStep deathMode={deathMode} setDeathMode={setDeathMode} name={name} speciesData={speciesData} species={species} characterClass={characterClass} classData={classData} startingDraft={startingDraft} backgroundData={backgroundData} background={background} alignment={alignment} selectedLanguages={selectedLanguages} selectedLocation={selectedLocation} derivedStats={derivedStats} finalAbilityScores={finalAbilityScores} modifiers={modifiers} catalog={catalog} selectedSpeciesSkills={selectedSpeciesSkills} selectedExpertiseSkills={selectedExpertiseSkills} speciesBonusFeat={speciesBonusFeat} selectedSpeciesBonusFeat={selectedSpeciesBonusFeat} fightingStyleOptions={fightingStyleOptions} fightingStyle={fightingStyle} selectedCantrips={selectedCantrips} selectedSpells={selectedSpells} requiredSpellsCount={requiredSpellsCount} startingMetadata={startingMetadata} barbarianStartingMetadata={barbarianStartingMetadata} casterStarting={casterStarting} rogueStartingMetadata={rogueStartingMetadata} fighterStartingMetadata={fighterStartingMetadata} paladinStartingMetadata={paladinStartingMetadata} monkStartingMetadata={monkStartingMetadata} propCatalog={propCatalog} equipmentPackage={equipmentPackage} backgroundEquipmentOption={backgroundEquipmentOption} origin={origin} appearance={appearance} personality={personality} backstory={backstory} />
            )}

            {currentStep !== 'review' && (
              <aside className="cc-verified-summary" aria-label="Doğrulanmış özet">
                <div className="cc-label">Seçilenler</div>
                <h2 className="cc-summary-title">Karakter özeti</h2>
                <dl className="cc-summary-list">
                  <div><dt>Sınıf</dt><dd>{characterClass ? presentedClassName(characterClass, classData?.name_tr) : 'Seçilmedi'}</dd></div>
                  <div><dt>Geçmiş</dt><dd>{backgroundData?.name_tr ?? 'Seçilmedi'}</dd></div>
                  <div><dt>Tür</dt><dd>{speciesData?.name_tr ?? 'Seçilmedi'}</dd></div>
                  {name.trim() && <div><dt>Ad</dt><dd>{name.trim()}</dd></div>}
                </dl>
                {currentStep === 'class' && classData && (
                  <p className="cc-summary-note">{classData.desc}</p>
                )}
                {currentStep === 'background' && backgroundData && (
                  <p className="cc-summary-note">{backgroundData.desc}</p>
                )}
                {currentStep === 'species' && speciesData && (
                  <p className="cc-summary-note">{speciesData.desc}</p>
                )}
                {classData && (
                  <p className="cc-summary-note">Can zarı d{classData.hit_die}. Öncelik: {ABILITY_NAMES_TR[classData.primary_ability as AbilityKey]?.short ?? classData.primary_ability}.</p>
                )}
                {abilityMethod && (
                  <div className="cc-summary-scores">
                    {ABILITY_KEYS.map((key) => (
                      <span key={key}>{ABILITY_NAMES_TR[key].short} <StartingDerivedValue level={startingDraft.startingLevel} value={`${finalAbilityScores[key]} (${formatModifier(modifiers[key])})`} fromLevel={(startingDraft.level4Asi ? Object.hasOwn(startingDraft.level4Asi.increase, key) : key === 'constitution') ? 4 : Infinity} /></span>
                    ))}
                  </div>
                )}
                {abilityMethod && (
                  <p className="cc-summary-note">Can <StartingHitPoints level={startingDraft.startingLevel} hitPoints={derivedStats.hp} />. Zırh <StartingArmorClass level={startingDraft.startingLevel} characterClass={characterClass} armorClass={derivedStats.ac} />. İnisiyatif <StartingDerivedValue level={startingDraft.startingLevel} value={formatModifier(derivedStats.initiative)} />. Hız {derivedStats.speed}.</p>
                )}
                {derivedStats.allSkills.length > 0 && (
                  <p className="cc-summary-note">Beceriler: {derivedStats.allSkills.map(skillLabel).join(', ')}.</p>
                )}
                {equipmentPackage && (
                  <p className="cc-summary-note">
                    Teçhizat: {classData?.equipment_packages?.find((pack: { id: string; name?: string }) => pack.id === equipmentPackage)?.name ?? equipmentPackage}
                    {backgroundEquipmentOption ? ` · geçmiş ${backgroundEquipmentOption}` : ''}.
                  </p>
                )}
              </aside>
            )}
            </div>

            {/* Stepper Footer Controls */}
            <div className="cc-wizard-footer">
              <div>
                {currentStep !== STEPS[0].id && (
                  <button
                    type="button"
                    className="cc-nav-btn cc-nav-prev"
                    onClick={() => {
                      const idx = STEPS.findIndex((s) => s.id === currentStep);
                      if (idx > 0) { primeGateSound(); playGateSound('page'); identityEpoch.current += 1; setCurrentStep(STEPS[idx - 1].id); }
                    }}
                  >
                    <ArrowLeft size={14} /> Önceki Adım
                  </button>
                )}
              </div>

              <div className="cc-footer-actions">
                {currentStep !== 'review' ? (
                  <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                    {!isStepValid(currentStep) && (
                      <span className="cc-nav-hint">{getStepValidationHint(currentStep)}</span>
                    )}
                    <button
                      type="button"
                      className="cc-nav-btn cc-nav-next"
                      disabled={!isStepValid(currentStep)}
                      onClick={() => {
                        const idx = STEPS.findIndex((s) => s.id === currentStep);
                        primeGateSound();
                        if (idx < STEPS.length - 1 && isStepValid(currentStep)) {
                          playGateSound('page');
                          identityEpoch.current += 1; setCurrentStep(STEPS[idx + 1].id);
                        } else playGateSound('warn');
                      }}
                    >
                      Sonraki Adım <ArrowRight size={14} />
                    </button>
                  </div>
                ) : (
                  <button
                    type="submit"
                    className="cc-entry"
                    disabled={!isFormValid || creating}
                    data-testid="button-create-character"
                  >
                    {creating ? <RefreshCw size={14} className="animate-spin" /> : <ArrowRight size={14} />}
                    {creating ? 'Maceraya Hazırlanıyor…' : 'Karakteri Onayla ve Maceraya Başla'}
                  </button>
                )}
              </div>
            </div>

            {notice && (
              <div className={`cc-feedback ${notice.tone === 'error' ? 'cc-error' : ''}`} role="status">
                <strong>{notice.title}</strong> {notice.detail}
              </div>
            )}
          </form>

        </section>
      </div>
    </main>
  );
}