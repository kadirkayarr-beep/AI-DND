import type { GameState } from '@workspace/api-client-react';
import type { YuvaSeviyesi } from '@/components/kitap/gostergeler';

/**
 * Spell slots for the candles, levels in number order. `mumlar`: levels whose maximum the engine sent; `kalanlar`:
 * levels with only the slots left (an older client state), which get no candle because the maximum is never guessed.
 * A level with a maximum of 0 is not a level the character has.
 */
export function yuvaSeviyeleri(spellcasting: GameState['spellcasting']): { mumlar: YuvaSeviyesi[]; kalanlar: { seviye: number; dolu: number }[] } {
  const mumlar: YuvaSeviyesi[] = [];
  const kalanlar: { seviye: number; dolu: number }[] = [];
  for (const [ad, dolu] of Object.entries(spellcasting?.slots ?? {}).sort(([a], [b]) => Number(a) - Number(b))) {
    const toplam = spellcasting?.slot_maximums?.[ad];
    if (toplam === undefined) kalanlar.push({ seviye: Number(ad), dolu });
    else if (toplam !== 0) mumlar.push({ seviye: Number(ad), toplam, dolu });
  }
  return { mumlar, kalanlar };
}
