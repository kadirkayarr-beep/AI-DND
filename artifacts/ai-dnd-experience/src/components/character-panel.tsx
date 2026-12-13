function XpBar({ xp, level }: { xp: number; level: number }) {
  const progress = xpProgress(xp, level);
  if (progress.atTop) return <div className="data-row mt-3" data-testid="text-character-xp">Deneyim: {xp} · {TOP_LEVEL_LABEL}</div>;
  return (
    <div className="xp-bar mt-3" data-testid="text-character-xp">
      <div className="health-row"><span>Deneyim</span><span>{xp} / {progress.next} · Seviye {progress.nextLevel}'e</span></div>
      <div className="health-track" role="progressbar" aria-label="Sonraki seviyeye deneyim" aria-valuemin={0} aria-valuemax={progress.next} aria-valuenow={xp}>
        <div className="health-fill" style={{ width: `${progress.percent}%` }} />
      </div>
    </div>
  );
}

const METAMAGIC_LABELS: Record<string, string> = {"Careful Spell": "Özenli Büyü", "Distant Spell": "Uzak Büyü", "Empowered Spell": "Güçlendirilmiş Büyü", "Extended Spell": "Uzatılmış Büyü", "Heightened Spell": "Yoğunlaştırılmış Büyü", "Quickened Spell": "Hızlandırılmış Büyü", "Seeking Spell": "Arayıcı Büyü", "Subtle Spell": "Gizli Büyü", "Transmuted Spell": "Dönüştürülmüş Büyü", "Twinned Spell": "İkiz Büyü"};

import type { ReactNode } from 'react';
import type { GameCharacter } from '@workspace/api-client-react';
import { RageStatus } from '@/components/rage-controls';
import { FighterStatus } from '@/components/fighter-controls';
import { PaladinStatus } from '@/components/paladin-controls';
import { RogueStatus } from '@/components/rogue-controls';
import { MonkStatus } from '@/components/monk-controls';
import { skillLabel } from '@/lib/skill-label';
import { TOP_LEVEL_LABEL, xpProgress } from '@/lib/xp-progress';
import { inventoryDisplay, inventoryHand, inventoryTwoHanded } from '@/lib/inventory-display';
import { trName } from '@/lib/tr-names';
import { CharacterIdentityNotes } from '@/components/character-identity-notes';
import { coinText } from '@/lib/coins';
import { subclassCatalogName } from '@/lib/catalog-display';

function Kicker({ children }: { children: ReactNode }) {
  return <div className="dnd-kicker">{children}</div>;
}

/** The purse as the wallet says it; not a number: nothing. */
export function PurseLine({ totalCp }: { totalCp?: number | null }) {
  if (typeof totalCp !== 'number') return null;
  return <div className="data-row mt-3" data-testid="text-character-purse">{`Kese: ${coinText(totalCp)}`}</div>;
}

export function StoredProgressionChoices({ character, catalog }: { character: GameCharacter; catalog?: unknown }) {
  const subclassName = subclassCatalogName(catalog, character.class, character.subclass_id);
  // A raw subclass identifier is not a player-facing catalog name.
  return <>{character.metamagic?.length ? <p>Üstbüyü seçimleri: {character.metamagic.map(id => METAMAGIC_LABELS[id] ?? id).join(', ')}</p> : null}{character.subclass_id && subclassName?.trim() ? <p>Alt sınıf: {subclassName}</p> : null}</>;
}

/** Main hand and off hand, read from the labels the server put its hand marks on; a shield stands in the off hand. */
function HandsLine({ items }: { items: string[] }) {
  const held = (hand: 'main' | 'off') => { const label = items.find(item => inventoryHand(item) === hand); return label ? trName(inventoryDisplay(label).name, 'items') : hand === 'off' && items.some(inventoryTwoHanded) ? 'İki elli silahla dolu' : 'boş'; };
  return <div className="key-values mt-3"><div className="key-value" data-testid="text-character-main-hand"><Kicker>Ana el</Kicker><span>{held('main')}</span></div><div className="key-value" data-testid="text-character-off-hand"><Kicker>İkinci el</Kicker><span>{held('off')}</span></div></div>;
}

/** What the Karakter page shows under "Ayrıntılar"; its head (kitap-karakter.tsx) has the name, level, health and abilities. */
export function CharacterPanel({ character, walletTotalCp, catalog, inventory }: { character: GameCharacter; walletTotalCp?: number | null; catalog?: unknown; inventory?: string[] }) {
  return (
    <section className="state-panel" data-testid="panel-character">
      <div className="key-values"><div className="key-value"><Kicker>Zırh</Kicker><span>{character.armor_class}</span></div><div className="key-value"><Kicker>Ustalık</Kicker><span>+{character.proficiency_bonus}</span></div></div>
      {inventory && <HandsLine items={inventory} />}
      <XpBar xp={character.xp} level={character.level} />
      <PurseLine totalCp={walletTotalCp} />
      <div className="mt-5 border-t border-(color:--unw-border) pt-4"><Kicker>Usta olunan beceriler</Kicker><div className="mt-3 flex flex-wrap gap-2">{character.proficient_skills.length ? character.proficient_skills.map((skill) => <span className="status-pill" key={skill}>{skillLabel(skill)}</span>) : <span className="subtle-text">Henüz bir beceride ustalaşmadın.</span>}</div></div>
      <RageStatus rage={character.rage} />
      <FighterStatus fighter={character.fighter} />
      <PaladinStatus paladin={character.paladin} />
      <RogueStatus rogue={character.rogue} />
      <MonkStatus monk={character.monk} />
      <StoredProgressionChoices character={character} catalog={catalog} />
      <CharacterIdentityNotes character={character} />
    </section>
  );
}
