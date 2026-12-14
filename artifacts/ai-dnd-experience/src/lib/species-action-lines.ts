/**
 * The story shows a species action as a sentence, not as the id it was saved with. Display only; the saved line stays the id.
 * The keys are the ids the API accepts (`SpeciesTraitActionRequest.action`); a test keeps the two lists equal.
 */
export const SPECIES_ACTION_LINES: Record<string, string> = {
  healing_hands: 'Şifa Veren Eller ile iyileşiyorum.',
  celestial_revelation: 'Göksel Tecelli’yi açıyorum.',
  large_form: 'Büyük Biçim’e giriyorum.',
  adrenaline_rush: 'Adrenalin Patlaması’nı kullanıyorum.',
  cloud_jaunt: 'Bulut Devi Işınlanması’nı kullanıyorum.',
  arm_giant_ancestry: 'Dev Atası etkisini hazırlıyorum.',
  choose_giant_ancestry: 'Dev Atamı seçiyorum.',
  choose_draconic_ancestry: 'Ejderha Soyumu seçiyorum.',
  breath_weapon: 'Nefes Silahı’nı kullanıyorum.',
  short_rest: 'Kısa dinleniyorum.',
  long_rest: 'Uzun dinleniyorum.',
  spend_hit_die: 'Bir can zarı harcıyorum.',
  second_wind: 'Second Wind’i kullanıyorum.',
  lay_on_hands: 'Lay On Hands’i kullanıyorum.',
  divine_sense: 'Divine Sense’i açıyorum.',
};

/** The sentence for a saved species action id, or null when the text is anything else. */
export function speciesActionLine(text: string): string | null {
  return Object.hasOwn(SPECIES_ACTION_LINES, text) ? SPECIES_ACTION_LINES[text] : null;
}
