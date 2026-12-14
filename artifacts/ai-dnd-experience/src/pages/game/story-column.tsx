import { CombatStatusStrip, CombatTransitionBanner } from '@/components/combat-status-strip';
import { PrimalKnowledgeControl } from '@/components/primal-knowledge-controls';
import { TacticalMindControl } from '@/components/fighter-controls';
import { useEffect, useRef, type ReactNode, type Ref } from 'react';
import { DeathEndNotice, DeathRecoveryControls } from '@/components/death-recovery-controls';
import {
  AmbientEventActionPanel,
  findPersistedAmbientEventResult,
  type AmbientEventActionRequest,
} from '@/components/ambient-event-actions';
import { MessageCircle } from 'lucide-react';
import { NoticeBanner, type Notice } from '@/components/notice-banner';
import type { AmbientEventActionInputAction, AmbientEventResult, GameState } from '@workspace/api-client-react';
import { Transcript, type AkisBolumu, type TranscriptEntry } from '@/components/campaign-transcript';
import { AcilirListe } from '@/components/kitap/kontroller';
import { YazmaAlani } from '@/components/kitap/yazma-alani';
import { ActionEconomyPanel } from '@/components/action-economy-panel';
import { OuroborosMark } from '@/components/ouroboros-mark';
import type { CombatActionInput } from '@workspace/api-client-react';
import { getTurnInteractionMetadata, type InteractionMode } from '@/lib/action-suggestions';
import { HAMLE_TURU, KIP_ESLEME, uzunlukUyarisi } from '@/lib/kitap-hikaye';
import { useDikte } from '@/lib/use-dikte';
import { ZarNotlari } from '@/components/kitap/zar-notu';
import type { HikayeParcalari } from '@/pages/game/kitap-oyun';
import { SceneIdeas } from '@/pages/game/world-panels';

// The kit list cannot hold an empty value: "decide in my words" is this marker on screen and '' in the turn.
const BELIRTMEDEN = 'belirtmeden';
const MESAJ_SINIRI = 4000;

export function StoryColumn({
  topControls,
  sayfala,
  state,
  entries,
  message,
  setMessage,
  interactionMode,
  setInteractionMode,
  conversationTargetId,
  setConversationTargetId,
  onEndConversation,
  onNewAdventure,
  onDeathMove,
  sessionId,
  campaignId,
  primalKnowledgeOptIn,
  onPrimalKnowledgeChange,
  tacticalMindOptIn,
  onTacticalMindChange,
  onKeyboardSubmit,
  onEconomyCommand,
  decisionScope,
  sending,
  notice,
  saveNotice,
  scrollRef,
  onScroll,
  resultCue,
  newResponseEntryIndex,
  onJumpToNewResponse,
  combatEndNotice,
  combatStartNotice,
  combatTargetId,
  setCombatTargetId,
  ambientActionResult,
  ambientActionRequest,
  ambientActionSending,
  ambientActionError,
  onAmbientAction,
  onRetryAmbientAction,
}: {
  topControls?: ReactNode;
  /** The book (kitap-oyun.tsx) places the three parts on its pages; without it they stand in one column. */
  sayfala?: (parcalar: HikayeParcalari) => ReactNode;
  state: GameState;
  decisionScope: string;
  entries: TranscriptEntry[];
  message: string;
  setMessage: (value: string) => void;
  interactionMode: InteractionMode;
  setInteractionMode: (value: InteractionMode) => void;
  conversationTargetId: string;
  setConversationTargetId: (value: string) => void;
  onEndConversation: () => void;
  onNewAdventure: () => void;
  onDeathMove: (message: string) => void;
  sessionId: string;
  campaignId: string;
  primalKnowledgeOptIn: boolean;
  onPrimalKnowledgeChange: (checked: boolean) => void;
  tacticalMindOptIn: boolean;
  onTacticalMindChange: (checked: boolean) => void;
  onKeyboardSubmit: () => void;
  onEconomyCommand: (message: string, command: CombatActionInput) => void;
  sending: boolean;
  notice: Notice | null;
  /** Why the last save failed; it stands beside `notice`, which may hold the only way out of an uncertain move. */
  saveNotice?: Notice;
  scrollRef: Ref<HTMLDivElement>;
  onScroll: () => void;
  resultCue: string;
  newResponseEntryIndex: number | null;
  onJumpToNewResponse: (focusTarget?: boolean) => void;
  combatEndNotice: string | null;
  combatStartNotice: string | null;
  combatTargetId: string;
  setCombatTargetId: (value: string) => void;
  ambientActionResult: AmbientEventResult | null;
  ambientActionRequest: AmbientEventActionRequest | null;
  ambientActionSending: boolean;
  ambientActionError: boolean;
  onAmbientAction: (action: AmbientEventActionInputAction) => void;
  onRetryAmbientAction: () => void;
}) {
  const ambientEvent = state.scene?.ambient_event ?? null;
  const currentAmbientResult = ambientActionResult?.event_instance_id === ambientEvent?.instance_id
    ? ambientActionResult
    : ambientEvent
      ? findPersistedAmbientEventResult(state, ambientEvent.instance_id)
      : null;
  const combatTargets = state.combat.participant_records.filter(
    (participant) => participant.kind === 'npc'
      && participant.status === 'active'
      && participant.current_hp > 0,
  );
  const conversationTargets = (state.scene?.npcs ?? []).filter(
    (npc) => typeof npc.id === 'string' && typeof npc.name === 'string' && npc.name.trim().length > 0,
  );
  const currentActor = state.combat.participant_records.find(
    (participant) => participant.id === state.combat.current_actor_id,
  );
  const messageInputRef = useRef<HTMLTextAreaElement>(null);
  // Plan part L: once the character is dead the writing box closes; only the final call into the dark may still be written.
  const lastCall = state.death_state?.status === 'dead' && Boolean(state.death_state.last_call_open);
  const writingClosed = state.death_state?.status === 'dead' && !lastCall;
  const desktopEnterSupported = typeof window !== 'undefined'
    && typeof navigator !== 'undefined'
    && !(window.matchMedia?.('(pointer: coarse)').matches
      || window.matchMedia?.('(max-width: 760px)').matches
      || navigator.maxTouchPoints > 0);
  const wasSending = useRef(sending);
  useEffect(() => {
    // The input is disabled while a move is sent, which drops focus; give it back on a keyboard device.
    if (wasSending.current && !sending && desktopEnterSupported && document.activeElement === document.body) {
      messageInputRef.current?.focus({ preventScroll: true });
    }
    wasSending.current = sending;
  }, [sending, desktopEnterSupported]);
  // Dictation adds the player's final words to the draft, after what is already written.
  const draft = useRef(message);
  draft.current = message;
  const dikte = useDikte((words) => {
    const before = draft.current.replace(/\s+$/, '');
    const next = before ? `${before} ${words}` : words;
    draft.current = next;
    setMessage(next);
  }, sending || writingClosed);
  // Three parts the book places on its pages (kitap-oyun.tsx): the action area, the transcript, the writing field.
  const islem = (
      <div className="story-scene-context" role="region" aria-label="Sahne bilgileri" tabIndex={0}>
        {topControls}
        <CombatStatusStrip combat={state.combat} />
        <ActionEconomyPanel decisionScope={decisionScope} state={state} targetId={combatTargetId} sending={sending} onCommand={onEconomyCommand} />
        <AmbientEventActionPanel
          event={ambientEvent}
          referents={state.scene?.referents ?? []}
          result={currentAmbientResult}
          retryRequest={ambientActionRequest}
          sending={ambientActionSending}
          hasError={ambientActionError}
          onAction={onAmbientAction}
          onRetry={onRetryAmbientAction}
        />
        {combatStartNotice && <CombatTransitionBanner kind="start" text={combatStartNotice} />}
        {combatEndNotice && <CombatTransitionBanner kind="end" text={combatEndNotice} />}
        {state.combat.active && currentActor && currentActor.id !== 'player' && (
          <div className="command-combat-turn-note" role="status" data-testid="status-combat-turn-owner">
            Sıra {currentActor.name}'de. Önce bu anı tamamlayacak bir söz gönder; ardından kendi hamleni anlat.
          </div>
        )}
      {notice && <div className="mt-5"><NoticeBanner notice={notice} /></div>}
      {saveNotice && <div className="mt-5"><NoticeBanner notice={saveNotice} /></div>}
      {state.conversation.active && state.conversation.interlocutor && (
          <div className="active-interlocutor" role="status" data-testid="active-interlocutor">
            <MessageCircle size={13} aria-hidden="true" />
            <span>Konuşuyorsun: <strong>{state.conversation.interlocutor.name}</strong></span>
            <button className="action-suggestion" type="button" disabled={sending} onClick={onEndConversation} data-testid="button-end-conversation">Konuşmayı bitir</button>
          </div>
      )}
      <DeathEndNotice state={state} onNewAdventure={onNewAdventure} />
      {state.character.current_hp === 0 && <DeathRecoveryControls state={state} sessionId={sessionId} campaignId={campaignId} onSend={onDeathMove} sending={sending} />}
      <SceneIdeas state={state} recentText={entries.at(-1)?.text ?? ''} sending={sending} onDraft={(text, mode = 'do', targetId) => {
        setInteractionMode(mode);
        setConversationTargetId(mode === 'say' ? targetId ?? '' : '');
        if (state.combat.active && targetId) setCombatTargetId(targetId);
        setMessage(text);
        messageInputRef.current?.focus();
      }} />
      </div>
  );
  const akis = (bolum: AkisBolumu, sonra?: ReactNode) => <Transcript entries={entries} scrollRef={scrollRef} onScroll={onScroll} resultCue={resultCue} newResponseEntryIndex={newResponseEntryIndex} onJumpToNewResponse={onJumpToNewResponse} bolum={bolum} sonra={sonra} />;
  const targetId = getTurnInteractionMetadata(state, interactionMode, conversationTargetId, combatTargetId).target_id;
  // Only near or over the cap is there anything to say about the length; a screen reader hears it once per state.
  const uzunluk = uzunlukUyarisi(message.length, MESAJ_SINIRI);
  // The writing field (kit YazmaAlani) with the target lists and the one-shot choices above it.
  const yazma = writingClosed ? null : (
    <div className="kitap-yazma" data-testid="command-box">
      <div className="kitap-yazma-ust">
        {state.combat.active && combatTargets.length > 0 && (
          <div data-testid="select-combat-target">
            <AcilirListe etiket="Hedef" deger={combatTargetId || BELIRTMEDEN} disabled={sending}
              degisince={(value) => setCombatTargetId(value === BELIRTMEDEN ? '' : value)}
              secenekler={[{ deger: BELIRTMEDEN, etiket: 'Hamlemde belirteceğim' }, ...combatTargets.map((participant) => ({ deger: participant.id, etiket: participant.name }))]} />
          </div>
        )}
        {interactionMode === 'say' && conversationTargets.length > 1 && (
          <div data-testid="select-conversation-target">
            <AcilirListe etiket="Konuşma hedefi" deger={conversationTargetId || BELIRTMEDEN} disabled={sending}
              degisince={(value) => setConversationTargetId(value === BELIRTMEDEN ? '' : value)}
              secenekler={[{ deger: BELIRTMEDEN, etiket: 'Sözlerimde belirteceğim' }, ...conversationTargets.map((npc) => ({ deger: npc.id, etiket: npc.name }))]} />
          </div>
        )}
        <PrimalKnowledgeControl state={state} mode={interactionMode} targetId={targetId} checked={primalKnowledgeOptIn} blocked={sending} onChange={onPrimalKnowledgeChange} />
        <TacticalMindControl state={state} mode={interactionMode} targetId={targetId} checked={tacticalMindOptIn} blocked={sending} onChange={onTacticalMindChange} />
      </div>
      <YazmaAlani kip={KIP_ESLEME[interactionMode]} kipDegisince={(kip) => setInteractionMode(HAMLE_TURU[kip])} kipKapali={sending || state.combat.active}
        metin={message} metinDegisince={setMessage} gonder={onKeyboardSubmit} disabled={sending} gonderKapali={message.length > MESAJ_SINIRI}
        mikrofonDestegi={dikte.destek} dinliyor={dikte.dinliyor} dinlemeDegisince={dikte.degistir}
        yerTutucu={lastCall ? 'Karanlığa seslen' : undefined} alanRef={messageInputRef} girdi={{ id: 'player-message', 'data-testid': 'input-player-message', maxLength: MESAJ_SINIRI }} gonderKimligi="button-send-turn" />
      {dikte.hata && <p className="kitap-kenar-metin" role="status" data-testid="text-dictation-error">{dikte.hata}</p>}
      {uzunluk.gorunen && <p className="kitap-kenar-metin" data-testid="text-message-count">{uzunluk.gorunen}</p>}
      <span className="sr-only" role="status" data-testid="status-message-length">{uzunluk.duyuru}</span>
      {sending && <div className="pending-turn-status" data-testid="pending-turn-status" role="status" aria-live="polite" aria-atomic="true">
        <span className="pending-turn-mark"><OuroborosMark /></span>
        <span>Hamlen işleniyor</span>
      </div>}
    </div>
  );
  // The open dice notes belong to this campaign's play screen, above both pages (zar-notu.tsx).
  if (sayfala) return <ZarNotlari key={campaignId}>{sayfala({ islem, akis, yazma })}</ZarNotlari>;
  return (
    <section className="story-column workspace-story" data-testid="panel-story">
      {islem}
      <div className="story-reading-column">{akis('hepsi')}{yazma}</div>
    </section>
  );
}
