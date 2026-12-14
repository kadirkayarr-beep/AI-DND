/*
 * A2.7: the story in the book's voice. Where the right page starts in the two-page story, the margin sentence of a dice
 * check, and the writing field's modes against the turn modes. Pure functions: the screen shows only what the engine sent.
 */
import type { SkillCheckResult } from '@workspace/api-client-react';
import type { YazmaKipi } from '@/components/kitap/yazma-alani';
import type { InteractionMode } from '@/lib/action-suggestions';
import { DEFAULT_CATALOG } from '@/lib/character-catalog-defaults';

type Satir = { kind: 'player' | 'narration' };

/**
 * Two-page story: the right page opens at the player's second-to-last line (the turn before the last and the last one),
 * at the only player line when there is one, and nowhere (everything left) when there is none.
 */
export function hikayeBol(entries: ReadonlyArray<Satir>): { sagIlk: number } {
  const oyuncu = entries.flatMap((e, i) => (e.kind === 'player' ? [i] : []));
  if (oyuncu.length >= 2) return { sagIlk: oyuncu[oyuncu.length - 2] };
  if (oyuncu.length === 1) return { sagIlk: oyuncu[0] };
  return { sagIlk: entries.length };
}

const sayi = (v: unknown): number | undefined => (typeof v === 'number' && Number.isFinite(v) ? v : undefined);

/** The skill's Turkish name from the catalog; the engine's name when the catalog does not know it. */
export function beceriAdi(r: Pick<SkillCheckResult, 'skill'>): string {
  const kayit = DEFAULT_CATALOG.skills[r.skill] as { name_tr?: string } | undefined;
  return kayit?.name_tr ?? r.skill;
}

/** "<Beceri> zarı <total>, zorluk <dc>. Başardın." / "… Başaramadın."; without a DC only "<Beceri> zarı <total>." */
export function zarNotuMetni(r: SkillCheckResult): string {
  const toplam = sayi(r.total);
  const zorluk = sayi(r.dc);
  const bas = toplam === undefined ? `${beceriAdi(r)} zarı` : `${beceriAdi(r)} zarı ${toplam}`;
  if (zorluk === undefined) return `${bas}.`;
  const sonuc = r.outcome === 'success' ? ' Başardın.' : r.outcome === 'failure' ? ' Başaramadın.' : '';
  return `${bas}, zorluk ${zorluk}.${sonuc}`;
}

/** Turn mode -> writing field mode, and back. */
export const KIP_ESLEME: Record<InteractionMode, YazmaKipi> = { do: 'yap', say: 'soyle', ask_dm: 'sor' };
export const HAMLE_TURU: Record<YazmaKipi, InteractionMode> = { yap: 'do', soyle: 'say', sor: 'ask_dm' };

/**
 * The writing field's length note. Only near (200 below) or over the cap is there anything to show. `duyuru` is what a
 * screen reader hears: it changes only when the state changes (near, then over), not on every keystroke.
 */
export function uzunlukUyarisi(uzunluk: number, sinir: number): { gorunen: string | null; duyuru: string } {
  if (uzunluk > sinir) return { gorunen: `Metin ${sinir} karakteri geçiyor (${uzunluk}); göndermek için kısalt.`, duyuru: `Metin ${sinir} karakteri geçiyor; göndermek için kısalt.` };
  if (uzunluk >= sinir - 200) return { gorunen: `Sınıra yaklaştın: ${uzunluk} / ${sinir} karakter.`, duyuru: 'Sınıra yaklaştın.' };
  return { gorunen: null, duyuru: '' };
}
