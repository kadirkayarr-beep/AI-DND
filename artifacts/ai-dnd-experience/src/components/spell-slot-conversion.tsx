import { useRef, useState } from 'react';
import type { CombatActionInput } from '@workspace/api-client-react';
import { SpellSlotConversionChoice, conversionOptions, createConversionDraft, type Casting } from './spell-slot-conversion-choice';

export function SpellSlotConversionControl({ spellcasting, decisionScope, blocked, onCommand }: {
  spellcasting: Casting; decisionScope: string; blocked: boolean; onCommand: (message: string, command: CombatActionInput) => void;
}) {
  const ref = useRef<ReturnType<typeof createConversionDraft> | null>(null);
  if (!ref.current) ref.current = createConversionDraft();
  const draft = ref.current;
  const [, redraw] = useState(0);
  draft.sync(JSON.stringify([decisionScope, blocked, spellcasting?.slots, spellcasting?.sorcery_points, conversionOptions(spellcasting)]));
  return <SpellSlotConversionChoice spellcasting={spellcasting} slot={draft.slot} blocked={blocked}
    onSlotChange={value => { draft.choose(value); redraw(n => n + 1); }} onCommand={(message, command) => {
      draft.choose(''); redraw(n => n + 1); onCommand(message, command);
    }} />;
}
