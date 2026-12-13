import { nameLang, trName } from '@/lib/tr-names';
import { term, termTitle } from '@/lib/tr-terms';
import { SpellSlotConversionControl } from './spell-slot-conversion';
import type { CombatActionInput, GameState, SpellPrepareViewResponse } from '@workspace/api-client-react';
import { WINDOW_SHORT } from '@/lib/spell-preparation';
import { spellLabel } from '@/lib/spell-names';

/** Read-only rows from the server's preparation view (D-065): window, prepared count and the Wizard spellbook. */
export function SpellStatusRows({ view, combatActive, label }: { view: SpellPrepareViewResponse; combatActive: boolean; label: (id: string) => string }) {
  const windowText = !view.supported ? 'Kullanılamıyor' : view.open ? WINDOW_SHORT[view.reason ?? ''] ?? 'Açık' : combatActive ? 'Kapalı · çatışma' : 'Kapalı';
  return <dl className="spell-status-rows" data-testid="spell-status-rows">
    <div className="spell-status-row"><dt>Hazırlık penceresi</dt><dd data-testid="spell-window-row">{windowText}</dd></div>
    <div className="spell-status-row"><dt>Hazırlanan büyüler</dt><dd data-testid="spell-prepared-count-row">{view.prepared.length} / {view.limit}</dd></div>
    {view.spellbook && <div className="spell-status-row spell-status-book"><dt>Büyü kitabı</dt><dd data-testid="spell-spellbook-row">
      <span>{view.spellbook.length} büyü</span>
      <ul>{view.spellbook.map(id => <li key={id}>{label(id)}</li>)}</ul>
    </dd></div>}
  </dl>;
}

/** Read-only character information; preparation, resources and legality stay in Python. slotList: off where the candles show the slots. headingLevel: the panel title's level, its parts one below. */
export function SpellcastingPanel({ spellcasting, concentration, slotList = true, headingLevel = 2, decisionScope = '', conversionBlocked = true, onCommand }: { spellcasting: GameState['spellcasting']; slotList?: boolean; headingLevel?: 2 | 4; concentration?: GameState['concentration']; decisionScope?: string; conversionBlocked?: boolean; onCommand?: (message: string, command: CombatActionInput) => void }) {
  if (!spellcasting) return null;
  const Title = `h${headingLevel}` as 'h2' | 'h4';
  const Part = headingLevel === 2 ? 'h3' : 'h5';
  return (
    <section className="state-panel spellcasting-panel" aria-label="Büyüler ve büyü yuvaları" data-testid="panel-spellcasting">
      <div className="dnd-kicker">Büyü bilgisi</div>
      <Title>Büyüler</Title>
      <div className="mt-4">
        <Part className="dnd-kicker">Hileler</Part>
        {spellcasting.cantrips.length ? <ul className="mt-2 flex flex-wrap gap-2" data-testid="spell-cantrips">
          {spellcasting.cantrips.map((spell) => <li className="status-pill" lang={nameLang(spell, 'spells')} key={spell}>{trName(spell, 'spells')}</li>)}
        </ul> : <p className="subtle-text mt-2">Bilinen hile yok.</p>}
      </div>
      <div className="mt-4">
        <Part className="dnd-kicker">Hazırlanmış büyüler</Part>
        {spellcasting.prepared.length ? <ul className="mt-2 flex flex-wrap gap-2" data-testid="spell-prepared">
          {spellcasting.prepared.map((spell) => <li className="status-pill" lang={nameLang(spell, 'spells')} key={spell}>{trName(spell, 'spells')}</li>)}
        </ul> : <p className="subtle-text mt-2" data-testid="spell-prepared-empty">Hazırlanmış büyü yok.</p>}
      </div>
      {slotList && <div className="mt-4">
        <Part className="dnd-kicker">Kalan büyü yuvaları</Part>
        <dl className="mt-2" data-testid="spell-slots">
          {Object.entries(spellcasting.slots).map(([level, remaining]) => <div className="data-row flex items-center justify-between gap-3" key={level}>
            <dt>{level}. seviye</dt><dd className="font-mono" data-testid={`spell-slots-${level}`}>{remaining}</dd>
          </div>)}
        </dl>
      </div>}
      {concentration !== undefined && <dl className="mt-3" data-testid="spell-concentration">
        {/* D-065: the held Concentration read only (D-073); an Undo response's null shows "Yok". */}
        <div className="data-row flex items-center justify-between gap-3"><dt>Konsantrasyon</dt>
          <dd data-testid="spell-concentration-row">{concentration ? `${spellLabel(concentration.spell_id)} · ${concentration.slot_level}. seviye yuva · başlangıç: Raunt ${concentration.started_round}` : 'Yok'}</dd></div>
      </dl>}
      {spellcasting.sorcery_points && <p className="subtle-text mt-3" data-testid="spell-sorcery-points"><span title={termTitle('sorcery_points')}>{term('sorcery_points')}</span>: {spellcasting.sorcery_points.current}/{spellcasting.sorcery_points.max}</p>}
      {onCommand && <SpellSlotConversionControl spellcasting={spellcasting} decisionScope={decisionScope} blocked={conversionBlocked} onCommand={onCommand} />}
      {spellcasting.slot_turn && <p className="subtle-text mt-3" data-testid="spell-slot-turn">
        Son yuva kullanımı: Raunt {spellcasting.slot_turn[1]} · Sıra {spellcasting.slot_turn[2]}
      </p>}
      <p className="subtle-text mt-3">Büyü kullanımı hedefe ve sıra koşullarına bağlıdır.</p>
    </section>
  );
}