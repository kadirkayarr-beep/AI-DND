// A2.10 (target images 03 and 12): the Karakter bookmark. Head with the health seal, the slot candles, the rest buttons
// right under them (K26), the abilities by hand, the people here, the open jobs; then everything else the old panels
// showed. Only what the engine sends: no notes block, because there is no note data.
import type { CombatActionInput, GameState } from '@workspace/api-client-react';
import { CharacterPanel } from '@/components/character-panel';
import { BuyuYuvalari, CanMuhru, KenarNotu } from '@/components/kitap/gostergeler';
import { BolumBasligi, BosSatirlar, KitapDugme } from '@/components/kitap/kontroller';
import { RestControls } from '@/components/rest-controls';
import { SpellcastingPanel } from '@/components/spellcasting-panel';
import { classLabel, currentSceneContext, speciesLabel } from '@/lib/campaign-presentation';
import { yuvaSeviyeleri } from '@/lib/spell-slots';
import { useQuestCommands } from '@/pages/game/use-quest-commands';

const NITELIKLER = [
  ['Kuvvet', 'strength'], ['Çeviklik', 'dexterity'], ['Dayanıklılık', 'constitution'],
  ['Zekâ', 'intelligence'], ['Bilgelik', 'wisdom'], ['Karizma', 'charisma'],
] as const;

function Yuvalar({ spellcasting }: { spellcasting: GameState['spellcasting'] }) {
  const { mumlar, kalanlar } = yuvaSeviyeleri(spellcasting);
  if (mumlar.length + kalanlar.length === 0) return null;
  return (
    <section className="kitap-blok" data-testid="karakter-yuvalar">
      <BolumBasligi duzey={3}>Büyü yuvaları</BolumBasligi>
      {mumlar.length > 0 && <BuyuYuvalari seviyeler={mumlar} />}
      {kalanlar.length > 0 && <div className="kitap-yuvalar">
        {kalanlar.map(({ seviye, dolu }) => (
          <div key={seviye} className="kitap-yuva-sayi" role="img" aria-label={`${seviye}. seviye: kalan yuva ${dolu}`}>
            <span className="kitap-el">{dolu}</span><span className="kitap-etiket">{`${seviye}. seviye`}</span>
          </div>
        ))}
      </div>}
    </section>
  );
}

function Yaninda({ state }: { state: GameState }) {
  const { people } = currentSceneContext(state);
  return (
    <section className="kitap-blok" data-testid="karakter-yaninda">
      <BolumBasligi duzey={3}>Yanında</BolumBasligi>
      {people.length ? (
        <ul className="kitap-liste-duz">
          {people.map((kisi) => <li key={kisi.id}><span className="kitap-ad">{kisi.name}</span>{kisi.role ? `, ${kisi.role}` : null}</li>)}
        </ul>
      ) : <BosSatirlar satir={1} etiket="Yanında kimse yok" />}
    </section>
  );
}

/** Accepted jobs, then the offers with their accept button; declining and cancelling stay on the Günlük page. */
function AcikIsler({ state, sessionId, campaignId }: { state: GameState; sessionId: string; campaignId?: string }) {
  const { accept, pending, hasError, notice } = useQuestCommands(sessionId, campaignId);
  const { quests, quest_offers: teklifler, quest_log: kayit } = state;
  // The log repeats the world quests (quest-journal-section.tsx draws the same split): each job is one line.
  const kayitta = (satirlar: { quest_id: string; title: string }[] = []) => satirlar.filter((satir) => !quests.some((is) => is.quest_id === satir.quest_id));
  const alinanlar = [...quests.filter((is) => is.status === 'accepted'), ...kayitta(kayit?.active)];
  const bekleyenler = [...teklifler, ...kayitta(kayit?.offered)];
  return (
    <section className="kitap-blok" data-testid="karakter-acik-isler">
      <BolumBasligi duzey={3}>Açık işler</BolumBasligi>
      {hasError && <p className="kitap-is-hata" role="alert" data-testid="quest-command-error">Görev işlemi kaydedilemedi. Lütfen yeniden dene.</p>}
      {notice && <p className="kitap-etiket" role="status" data-testid="quest-command-outcome">{notice}</p>}
      {alinanlar.length + bekleyenler.length ? (
        <ul className="kitap-liste-duz">
          {alinanlar.map((is) => <li key={is.quest_id}><span className="kitap-is-adi">{is.title}</span></li>)}
          {bekleyenler.map((is) => (
            <li key={is.quest_id} className="kitap-is-teklif">
              <span className="kitap-is-adi">{is.title}</span>
              <KenarNotu simge="is">Henüz kabul etmedin.</KenarNotu>
              <KitapDugme disabled={pending} data-testid={`button-accept-quest-${is.quest_id}`} data-quest-id={is.quest_id}
                aria-label={`Kabul et: ${is.title}`} onClick={() => accept(is.quest_id)}>Kabul et</KitapDugme>
            </li>
          ))}
        </ul>
      ) : <BosSatirlar satir={1} etiket="Açık iş yok" />}
    </section>
  );
}

export function KitapKarakter({ state, sessionId, campaignId, catalog, decisionScope = '', conversionBlocked = true, onCommand, onRest, sending }: {
  state: GameState;
  sessionId: string;
  campaignId?: string;
  catalog?: unknown;
  decisionScope?: string;
  conversionBlocked?: boolean;
  onCommand?: (message: string, command: CombatActionInput) => void;
  onRest: (message: string) => void;
  sending?: boolean;
}) {
  const { character, combat } = state;
  return (
    <section className="kitap-karakter" data-testid="panel-character-column">
      <header className="kitap-karakter-bas" data-testid="karakter-bas">
        <div>
          <h2 className="kitap-karakter-ad" data-testid="text-character-name">{character.name}</h2>
          <p className="kitap-karakter-alt">{`${speciesLabel(character.race)} ${classLabel(character.class)}, ${character.level}. seviye`}</p>
        </div>
        <div data-testid="text-character-hp"><CanMuhru boy="buyuk" can={character.current_hp} enCok={character.max_hp} basHarf={character.name.charAt(0)} /></div>
      </header>
      <Yuvalar spellcasting={state.spellcasting} />
      <RestControls state={state} onSend={onRest} sending={sending} />
      <dl className="kitap-nitelikler" aria-label="Yetenekler" data-testid="karakter-nitelikler">
        {NITELIKLER.map(([ad, alan]) => <div key={alan}><dt className="kitap-etiket">{ad}</dt><dd className="kitap-el">{character[alan]}</dd></div>)}
      </dl>
      <div className="kitap-iki-sutun">
        <Yaninda state={state} />
        <AcikIsler state={state} sessionId={sessionId} campaignId={campaignId} />
      </div>
      <section className="kitap-ayrintilar" data-testid="karakter-ayrintilar">
        <BolumBasligi duzey={3}>Ayrıntılar</BolumBasligi>
        <CharacterPanel character={state.character} catalog={catalog} inventory={state.inventory} walletTotalCp={state.wallet?.total_cp ?? null} />
        <SpellcastingPanel spellcasting={state.spellcasting} concentration={state.concentration} slotList={false}
          decisionScope={JSON.stringify([decisionScope, combat?.combat_id, combat?.round, combat?.current_turn_index, combat?.current_actor_id, combat?.active])}
          conversionBlocked={conversionBlocked} onCommand={onCommand} />
      </section>
    </section>
  );
}
