import { showsCounter } from '@/lib/play-panels';
import { createPrimalKnowledgeIntent, primalKnowledgeAvailable } from '@/lib/primal-knowledge';
import { tacticalMindAvailable } from '@/components/fighter-controls';
import { LevelUpControls, levelUpEarned, type LevelUpRequest } from '@/components/level-up-controls';
import { SpellPreparationControls } from '@/components/spell-preparation-screen';
import { preparesSpells } from '@/lib/spell-preparation';
import { EconomicOfferCard, EconomicPrepareControls, ShopControls, shopProbeKey } from '@/components/shop-panel';
import { economicTurnRequest } from '@/lib/shop-controllers';
import { useSaveCampaignAction } from '@/pages/game/use-save-campaign';
import { useUndoLastTurn, type LastTurn } from '@/pages/game/use-undo-last-turn';
import { useTurnSend } from '@/pages/game/use-turn-send';
import { reconcileState, useActionLifetime, RETRY_MESSAGE, ReconciliationError } from '@/lib/action-reconciliation';
import { closePending, createIntentKey, onSpeciesActionChange, readPending, resumePending, speciesActionUnresolved, storedSpeciesAction } from '@/lib/pending-action';
import { findUnresolvedOnServer, RecoveryTimeoutError, settlePending, handleAmbientActionError, type RecoveryApi } from '@/lib/action-recovery';
import { useEffect, useRef, useState, useSyncExternalStore } from 'react';
import { useStoryScroll } from '@/pages/game/use-story-scroll';
import { useQueryClient } from '@tanstack/react-query';
import { type CombatLogEntry } from '@/components/combat-panel';
import { mergeCombatHistory } from '@/lib/combat-history';
import { useKeyboardInset } from '@/pages/game/use-keyboard-inset';
import { removeAdvisoryCache, writeAdvisoryCache } from '@/lib/advisory-cache';
import {
  ambientFollowUpMove,
  createAmbientEventActionRequest,
  isActiveBlueAmbientEvent,
  type AmbientEventActionRequest,
} from '@/components/ambient-event-actions';
import {
  AlertTriangle,
  House,
  RefreshCw,
  Save,
} from 'lucide-react';
import {
  getGetCampaignsQueryKey,
  getGetCampaignStartOptionsQueryKey,
  getGetCharacterOptionsQueryKey,
  getGetCharacterCreationCatalogQueryKey,
  getGetGameSessionStateQueryKey,
  getGameSessionState,
  useCreateCampaign,
  useGetCampaigns,
  useGetCampaignStartOptions,
  useGetCharacterOptions,
  useGetCharacterCreationCatalog,
  useGetGameSessionState,
  applyGameSessionLevelUp,
  getCampaign,
  getGameActionStatus,
  abandonGameAction,
  getUnresolvedGameAction,
  useResolveAmbientEventAction,
  useResumeCampaign,
} from '@workspace/api-client-react';
import { currentAuthEpoch } from '@workspace/api-client-react/custom-fetch';
import type { EconomicAction, LevelUpResult } from '@workspace/api-client-react';
import { LevelUpCard } from '@/components/level-up-card';
import { summarizeTurnOutcome } from '@/lib/turn-outcome';
import { LastTurnBar, undoOffered } from '@/components/last-turn-bar';
import { type Notice } from '@/components/notice-banner';
import { historyToEntries } from '@/lib/transcript-history';
import { resumeComposerMode } from '@/lib/resume-mode';
import { accountWriteAllowed, currentAccountOwner } from '@/lib/account-session';
import { applyGameState, gameStateScope, nextRevision } from '@/lib/game-state-gate';
import { ActionDeadlineError, startDeadline, withActionDeadline } from '@/lib/action-deadline';
import { gatedStateRead, stateStructuralSharing } from '@/lib/state-envelope';
import type { AmbientEventActionInputAction, AmbientEventResult, CampaignStartSelection, CharacterCreateInput } from '@workspace/api-client-react';
import { type TranscriptEntry } from '@/components/campaign-transcript';
import { EnvironmentThemeProvider } from '@/components/environment-theme';
import { EnvironmentAtmosphere } from '@/components/environment-atmosphere';
import { CampaignLibrary } from '@/components/campaign-library';
import { CharacterCreationScreen } from '@/components/character-creation-screen';
import { playGateSound, primeGateSound } from '@/lib/gate-sound';
import '@/components/cinematic-gate.css';
import '@/components/unwritten-play.css';
import type { CombatActionInput } from '@workspace/api-client-react';
import { getTurnInteractionMetadata, type InteractionMode } from '@/lib/action-suggestions';
import { KitapOyun } from '@/pages/game/kitap-oyun';
import type { KayitDurumu } from '@/components/kitap/gostergeler';
import { LOCAL_OWNER, statusCode, friendlyError, OpeningScreen, StateSkeleton } from '@/pages/game/shell-parts';
import { StoryColumn } from '@/pages/game/story-column';
import { KitapCanta } from '@/pages/game/kitap-canta';
import { KitapKarakter } from '@/pages/game/kitap-karakter';
import { type WorldTab, JournalPanel, WorldTabs } from '@/pages/game/world-panels';
import { CharacterReveal } from '@/pages/game/character-reveal';

export { DetailsPanel } from '@/pages/game/world-panels';

const LAST_CAMPAIGN_KEY = 'ai-dnd-last-selected-campaign-id';
const TRANSCRIPT_KEY = 'ai-dnd-transcript-';

const RECOVERY_API: RecoveryApi = {
  status: getGameActionStatus, abandon: abandonGameAction, unresolved: getUnresolvedGameAction,
};
const PENDING_TURN_NOTICE: Notice = {
  tone: 'warning',
  title: 'Önceki hamle henüz doğrulanamadı',
  detail: 'Yeni hamle göndermeden önce önceki hamleyi aynı kimlikle yeniden dene. Yazdığın metin taslakta korunuyor.',
};

export default function GameBrowser() {
  const queryClient = useQueryClient();
  const [sessionId, setSessionId] = useState('');
  const [campaignId, setCampaignId] = useState('');
  const [phase, setPhase] = useState<'opening' | 'library' | 'creation' | 'reveal' | 'adventure'>('opening');
  const [creationReturnPhase, setCreationReturnPhase] = useState<'opening' | 'library'>('opening');
  const [entries, setEntries] = useState<TranscriptEntry[]>([]);
  const [combatEntries, setCombatEntries] = useState<CombatLogEntry[]>([]);
  const [combatEndNotice, setCombatEndNotice] = useState<string | null>(null);
  const [levelUpCard, setLevelUpCard] = useState<LevelUpResult | null>(null);
  const [combatStartNotice, setCombatStartNotice] = useState<string | null>(null);
  const [combatTargetId, setCombatTargetId] = useState('');
  const [conversationTargetId, setConversationTargetId] = useState('');
  const [message, setMessage] = useState('');
  // The draft as it is when an async result lands (a retry must not clear text typed in the meantime).
  const messageRef = useRef(message);
  messageRef.current = message;
  const [interactionMode, setInteractionMode] = useState<InteractionMode>('do');
  const [notice, setNotice] = useState<Notice | null>(null);
  // Bumped when a recovery settles: the counter panel remounts and reads the server again instead of keeping a stale gate.
  const [panelEpoch, setPanelEpoch] = useState(0);
  const [resultCue, setResultCue] = useState('');
  const [newResponseEntryIndex, setNewResponseEntryIndex] = useState<number | null>(null);
  const [activeTab, setActiveTab] = useState<WorldTab>('world');
  const [resumingCampaignId, setResumingCampaignId] = useState<string | null>(null);
  const createCampaign = useCreateCampaign();
  const resumeCampaign = useResumeCampaign();
  // The save result shows in the desk row (KayitBildirimi); a failed save also gives its reason in the story, beside the
  // notice there and not in its place: that one may hold the only way out of an uncertain move (retry, recover).
  const [kayit, setKayit] = useState<{ durum?: KayitDurumu; kimlik: number; neden?: Notice }>({ kimlik: 0 });
  const { handleSave, saving: saveBusy } = useSaveCampaignAction({ campaignId, onLateFailure: (next) => setNotice((current) => (current?.retry || current?.recover || current?.recheck ? current : next)), setNotice: (next) => {
    setKayit((k) => (next.tone === 'success' ? { durum: 'kaydedildi', kimlik: k.kimlik + 1 } : { durum: 'hata', kimlik: k.kimlik + 1, neden: next }));
  } });
  const campaignsQuery = useGetCampaigns({
    query: {
      queryKey: getGetCampaignsQueryKey(),
      retry: false,
      refetchOnWindowFocus: true,
    },
  });
  const characterOptionsQuery = useGetCharacterOptions({
    query: {
      queryKey: getGetCharacterOptionsQueryKey(),
      enabled: phase === 'creation',
      retry: false,
    },
  });
  const characterCatalogQuery = useGetCharacterCreationCatalog({
    query: {
      queryKey: getGetCharacterCreationCatalogQueryKey(),
      enabled: phase === 'creation' || phase === 'reveal' || phase === 'adventure',
      retry: false,
    },
  });
  const campaignStartOptionsQuery = useGetCampaignStartOptions({
    query: {
      queryKey: getGetCampaignStartOptionsQueryKey(),
      enabled: phase === 'creation' || phase === 'library',
      retry: false,
    },
  });
  const turnLifetime = useActionLifetime(sessionId);
  const inFlightSessionsRef = useRef(new Set<string>());
  const [inFlightSessions, setInFlightSessions] = useState<Set<string>>(new Set());
  useEffect(() => { setInFlightSessions(new Set(inFlightSessionsRef.current)); }, [sessionId]);
  const turnSending = inFlightSessions.has(sessionId);
  // A move that goes out ends the reason of an earlier failed save, as it ends the notices.
  useEffect(() => { if (turnSending) setKayit((k) => (k.neden ? { ...k, neden: undefined } : k)); }, [turnSending]);
  const kayitKapat = () => setKayit((k) => ({ kimlik: k.kimlik }));
  // The species card keeps and settles its action itself: redraw when that changes, so what blockingMutation closes opens again.
  useSyncExternalStore(onSpeciesActionChange, () => speciesActionUnresolved(campaignId || sessionId), () => false);
  // LR00-P5/P7: the last completed turn's receipt summary and undo target.
  const [lastTurn, setLastTurn] = useState<LastTurn | null>(null);
  const lastTurnRef = useRef(lastTurn);
  lastTurnRef.current = lastTurn;
  // True right after a successful undo until the next turn reply (or a reset, a new campaign, a resume).
  const [undoneJustNow, setUndoneJustNow] = useState(false);
  const activeSessionRef = useRef(sessionId);
  activeSessionRef.current = sessionId;
  const { undoLastTurn, undoBusy, undoPendingRef, undoRequestsRef, visibleLastTurn } = useUndoLastTurn({
    sessionId, campaignId, lastTurn, lastTurnRef, setLastTurn, setUndoneJustNow, inFlightSessionsRef, activeSessionRef, turnLifetime,
    blockingMutation: () => blockingMutation(), setNotice, setEntries, setCombatEntries, setPanelEpoch,
  });
  // The unresolved turn lives in pending-action storage (owner + campaign). Retry buttons sit in notice
  // state, so they reach the latest submitTurn through this ref instead of a stale render's closure.
  const submitTurnRef = useRef<(text: string, combatAction?: CombatActionInput, mode?: InteractionMode, retryPending?: boolean, economicAction?: EconomicAction) => void>(() => {});
  const submitLevelUpRef = useRef<(request?: LevelUpRequest) => void>(() => {});
  const retryPendingTurn = () => {
    const pending = readPending(currentAccountOwner() ?? LOCAL_OWNER, campaignId || sessionId);
    if (pending?.kind === 'level_up') submitLevelUpRef.current();
    else submitTurnRef.current('', undefined, undefined, true);
  };
  // Server-proven way out of an unresolved action (lost reply, damaged local request, second tab, re-login). The server's
  // stored receipt or durable refusal decides; a 404/503, a timeout or a missing receipt never closes anything, and nothing
  // here creates a new action id or resends a move.
  const serverRecoveryRef = useRef<(mode: 'check' | 'abandon', serverActionId?: string, boundSessionId?: string) => Promise<void>>(async () => {});
  // The handlers are bound to the session they were created for: a notice that outlives a session or campaign switch
  // must never ask (or close) an action id of another campaign.
  const recoveryHandlers = (serverActionId?: string) => {
    const boundSessionId = sessionId;
    return {
      check: () => { void serverRecoveryRef.current('check', serverActionId, boundSessionId); },
      abandon: () => { void serverRecoveryRef.current('abandon', serverActionId, boundSessionId); },
    };
  };
  const pendingTurnNotice = (serverActionId?: string): Notice => ({ ...PENDING_TURN_NOTICE, retry: retryPendingTurn, recover: recoveryHandlers(serverActionId) });
  // Any other unresolved mutation in this campaign (play move, species action, ambient action) blocks the rest:
  // one uncertain move must not be overtaken by another path. The server still decides; this is only the client guard.
  const blockingMutation = (ignoreAmbient = false): Notice | null => {
    const scope = campaignId || sessionId;
    if (readPending(currentAccountOwner() ?? LOCAL_OWNER, scope)) return pendingTurnNotice();
    // B3: a server-only open action (second tab, re-login) has no browser record; an unknown or unresolved server check
    // still locks this campaign until a later check or an explicit abandon settles it.
    if (notice?.recovery && !notice.recovery.mutationAllowed && notice.recovery.scope === scope) return notice;
    if (speciesActionUnresolved(scope)) {
      // A spent Hit Die has its way out on Karakter, where the three buttons are; the card's own text would send the player to the wrong page.
      if (storedSpeciesAction(scope) === 'spend_hit_die') {
        return { tone: 'warning', title: 'Can zarının sonucu henüz doğrulanamadı', detail: 'Karakter sayfasında sonucu sunucudan kontrol et ya da işlemden vazgeç; başka bir işlem ondan sonra gönderilir.' };
      }
      return { tone: 'warning', title: 'Tür yeteneği henüz doğrulanamadı', detail: 'Önce tür yeteneğinin sonucunu doğrula; başka bir işlem göndermeden önce aynı kimlikle yeniden denenmesi gerekiyor.' };
    }
    if (!ignoreAmbient && pendingAmbientActionRef.current) {
      return { tone: 'warning', title: 'Çevre olayı henüz doğrulanamadı', detail: 'Önce çevre olayı yanıtını yeniden dene; başka bir işlem göndermeden önce sonucu bekleniyor.' };
    }
    return null;
  };
  // The server's open action for this campaign (second tab, re-login, lost browser record) is offered for a server check
  // or a server-proven abandon. A failed lookup is not "nothing is open"; the server still refuses a conflicting move.
  // The lookup is bounded and ends with the screen that asked (`signal`), so a silent server leaves no hanging request.
  // A lookup that runs out of time is `unknown`, not "nothing is open": it locks this campaign and offers a manual re-check
  // that runs the same lookup again (`recheck`); when that re-check finds nothing open, the unknown notice is cleared.
  const showServerOpenAction = async (forSession: string, forCampaign: string, stillCurrent: () => boolean, signal?: AbortSignal, recheck = false) => {
    try {
      const open = await findUnresolvedOnServer(RECOVERY_API, forSession, { signal });
      if (!stillCurrent() || readPending(currentAccountOwner() ?? LOCAL_OWNER, forCampaign)) return;
      if (!open) {
        if (recheck) setNotice((current) => (current?.recheck ? null : current));
        return;
      }
      setNotice({
        tone: 'warning',
        title: 'Tamamlanmamış bir hamle var',
        detail: 'Sunucuda bu kampanya için henüz sonuçlanmamış bir hamle kayıtlı (başka bir sekme veya önceki oturum). Yeni hamle göndermeden önce durumunu sunucudan kontrol et ya da bilinçli olarak vazgeç.',
        recover: recoveryHandlers(open.actionId),
        recovery: { status: 'unresolved', loading: false, mutationAllowed: false, scope: forCampaign },
      });
    } catch (error) {
      // A failed lookup stays silent (see above); only a lookup that ran out of time is shown as unknown.
      if (!(error instanceof RecoveryTimeoutError) || !stillCurrent() || readPending(currentAccountOwner() ?? LOCAL_OWNER, forCampaign)) return;
      setNotice({
        tone: 'warning', title: 'Sonuç belirsiz',
        detail: 'Sunucu bu kampanyada açık bir hamle olup olmadığını belirlenen sürede söylemedi. Açık bir hamle olabilir; doğrulanana kadar yeni hamleler kilitli.',
        recheck: () => { void showServerOpenAction(forSession, forCampaign, stillCurrent, signal, true); },
        recovery: { status: 'unknown', loading: false, mutationAllowed: false, scope: forCampaign },
      });
    }
  };
  useEffect(() => {
    const unresolved = Boolean(readPending(currentAccountOwner() ?? LOCAL_OWNER, campaignId || sessionId));
    // A retry button from another session or campaign must not outlive the switch.
    setNotice((current) => (current?.retry || current?.recover || current?.recheck ? null : current));
    // After a reload the unresolved move is offered for a retry instead of being forgotten.
    if (unresolved) setNotice(pendingTurnNotice());
    // A second tab or a re-login has no browser record: the server's open action is read again, never assumed absent or closed.
    if (!sessionId || !campaignId) return undefined;
    let current = true;
    const lookup = new AbortController();
    void showServerOpenAction(sessionId, campaignId, () => current, lookup.signal);
    return () => { current = false; lookup.abort(); };
  }, [campaignId, sessionId]);
  const resolveAmbientEventAction = useResolveAmbientEventAction();
  const stateQuery = useGetGameSessionState(sessionId, { query: {
    enabled: Boolean(sessionId), queryKey: getGetGameSessionStateQueryKey(sessionId), retry: false,
    // A refetch stamped with the moment it was issued cannot overwrite a newer mutation or reconciled state.
    queryFn: ({ signal }) => gatedStateRead(gameStateScope(sessionId))(() => getGameSessionState(sessionId, { signal })),
    structuralSharing: stateStructuralSharing(queryClient, getGetGameSessionStateQueryKey(sessionId)),
  } });
  const state = stateQuery.data;
  const primalKnowledgeRef = useRef<ReturnType<typeof createPrimalKnowledgeIntent> | null>(null);
  if (!primalKnowledgeRef.current) primalKnowledgeRef.current = createPrimalKnowledgeIntent();
  const primalKnowledgeIntent = primalKnowledgeRef.current;
  const tacticalMindRef = useRef<ReturnType<typeof createPrimalKnowledgeIntent> | null>(null);
  if (!tacticalMindRef.current) tacticalMindRef.current = createPrimalKnowledgeIntent();
  const tacticalMindIntent = tacticalMindRef.current;
  const [, redrawPrimalKnowledge] = useState(0);
  // Sync during render so no effect gap (or switch away and back) can resurrect consent.
  primalKnowledgeIntent.sync({
    key: JSON.stringify([currentAccountOwner() ?? LOCAL_OWNER, campaignId, sessionId, interactionMode]),
    available: primalKnowledgeAvailable(state, getTurnInteractionMetadata(state, interactionMode, conversationTargetId, combatTargetId)),
  });
  tacticalMindIntent.sync({
    key: JSON.stringify([currentAccountOwner() ?? LOCAL_OWNER, campaignId, sessionId, interactionMode]),
    available: tacticalMindAvailable(state, getTurnInteractionMetadata(state, interactionMode, conversationTargetId, combatTargetId)),
  });
  const [ambientActionResult, setAmbientActionResult] = useState<AmbientEventResult | null>(null);
  const [ambientActionRequest, setAmbientActionRequest] = useState<AmbientEventActionRequest | null>(null);
  const [ambientActionError, setAmbientActionError] = useState(false);
  const pendingAmbientActionRef = useRef<AmbientEventActionRequest | null>(null);
  useKeyboardInset(phase, sessionId);
  const { storyScrollRef, attachStory, wasAtBottom, handleStoryScroll } = useStoryScroll({ entries, phase, sessionId, setResultCue, setNewResponseEntryIndex });
  const previousCombatActive = useRef<boolean | null>(null);

  useEffect(() => {
    pendingAmbientActionRef.current = null;
    setAmbientActionRequest(null);
    setAmbientActionResult(null);
    setAmbientActionError(false);
  }, [sessionId, state?.scene?.ambient_event?.instance_id]);

  useEffect(() => {
    setCombatStartNotice(null);
  }, [sessionId, campaignId]);

  useEffect(() => {
    setCombatEndNotice(null);
    setCombatTargetId('');
    if (!sessionId) { setEntries([]); return; }
    // Persisted campaigns restore their transcript from the authenticated API.
    // A local text-only cache must never replace a receipt-backed skill card.
    if (campaignId) return;
    try {
      const stored = JSON.parse(window.localStorage.getItem(`${TRANSCRIPT_KEY}${sessionId}`) ?? '[]') as unknown;
      const restored = Array.isArray(stored) ? stored.flatMap((entry): TranscriptEntry[] => {
        if (!entry || typeof entry !== 'object') return [];
        const candidate = entry as { kind?: unknown; text?: unknown; undone?: unknown; undoNote?: unknown; undoTargetUnknown?: unknown };
        if ((candidate.kind !== 'player' && candidate.kind !== 'narration') || typeof candidate.text !== 'string') return [];
        return [{ kind: candidate.kind, text: candidate.text,
          ...(candidate.undone === true ? { undone: true } : {}),
          ...(candidate.undoNote === true ? { undoNote: true } : {}),
          ...(candidate.undoTargetUnknown === true ? { undoTargetUnknown: true } : {}) }];
      }) : [];
      setEntries(restored);
    } catch { setEntries([]); }
  }, [sessionId, campaignId]);

  useEffect(() => {
    if (!state) return;
    const active = Boolean(state.combat.active);
    if (active) {
      setActiveTab('combat');
      setInteractionMode('do');
      setConversationTargetId('');
    }
    else if (previousCombatActive.current === true) setActiveTab('world');
    previousCombatActive.current = active;
  }, [state?.combat.active]);

  useEffect(() => {
    setConversationTargetId((current) => (
      state?.scene?.npcs.some((npc) => npc.id === current) ? current : ''
    ));
  }, [state?.scene]);

  useEffect(() => {
    if (!sessionId || !stateQuery.isError) return;
    if (statusCode(stateQuery.error) === 404) {
      setSessionId('');
      setConversationTargetId('');
      setInteractionMode('do');
      setPhase('library');
      setNotice({ tone: 'warning', title: 'Oturum yeniden açılmalı', detail: 'Kayıtlı macerayı defterden seçerek güvenli biçimde sürdürebilirsin.' });
    }
  }, [sessionId, stateQuery.error, stateQuery.isError]);

  const jumpToNewResponse = (focusTarget = false) => {
    if (newResponseEntryIndex === null) return;
    const target = storyScrollRef.current?.querySelector<HTMLElement>(
      `[data-testid="transcript-narration-${newResponseEntryIndex}"]`,
    );
    target?.scrollIntoView({
      block: 'end',
      behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth',
    });
    if (focusTarget && target) {
      target.tabIndex = -1;
      target.focus({ preventScroll: true });
    }
    setNewResponseEntryIndex(null);
    setResultCue('');
  };

  const reset = () => {
    setSessionId('');
    setCampaignId('');
    setPhase('opening');
    setEntries([]);
    setCombatEntries([]);
    setCombatEndNotice(null); setLevelUpCard(null);
    setCombatStartNotice(null);
    setConversationTargetId('');
    setInteractionMode('do');
    setUndoneJustNow(false);
    setMessage('');
    setNotice(null);
    setResumingCampaignId(null);
    setActiveTab('world');
    setKayit((k) => ({ kimlik: k.kimlik }));
    previousCombatActive.current = null;
  };

  const handleCreate = () => {
    setNotice(null);
    setCreationReturnPhase(phase === 'library' ? 'library' : 'opening');
    setPhase('creation');
  };

  const handleCreateCharacter = (
    character: CharacterCreateInput,
    campaignStart: CampaignStartSelection,
    deathMode: 'NORMAL' | 'PERMADEATH' | 'IRONMAN',
  ) => {
    setNotice(null);
    const epoch = currentAuthEpoch();
    createCampaign.mutate({
      data: { character, campaign_start: campaignStart, death_mode: deathMode },
    }, {
      onSuccess: (created) => {
        if (!accountWriteAllowed(epoch)) return;
        setCampaignId(created.campaign_id);
        writeAdvisoryCache(LAST_CAMPAIGN_KEY, created.campaign_id);
        applyGameState(queryClient, created.session_id, created.state);
        removeAdvisoryCache(`${TRANSCRIPT_KEY}${created.session_id}`);
        setEntries([]);
        setCombatEntries([]);
        setCombatEndNotice(null);
        setCombatStartNotice(null);
        setInteractionMode('do');
        setConversationTargetId('');
        setUndoneJustNow(false);
        setActiveTab('world');
        previousCombatActive.current = null;
        setSessionId(created.session_id);
        setPhase('reveal');
        primeGateSound();
        playGateSound('success');
        void queryClient.invalidateQueries({ queryKey: getGetCampaignsQueryKey() });
      },
      onError: (error) => {
        if (!accountWriteAllowed(epoch)) return;
        setNotice({
        tone: 'error',
        title: 'Kampanya oluşturulamadı',
        detail: statusCode(error) === 422
          ? 'İsim, tür, sınıf, başlangıç seviyesi ve gerekli seviye seçimlerini yeniden gözden geçir. Taslağın korunuyor.'
          : friendlyError(error, 'Dünya şu an yanıt vermiyor.'),
      });
      },
    });
  };

  const handleContinue = () => {
    setNotice(null);
    setPhase('library');
    void campaignsQuery.refetch();
  };

  const handleRevealContinue = () => {
    const opening = state?.scene?.opening;
    if (typeof opening === 'string' && opening.trim()) {
      const transcript: TranscriptEntry[] = [{ kind: 'narration', text: opening, live: true }];
      setEntries(transcript);
      if (sessionId) {
        writeAdvisoryCache(
          `${TRANSCRIPT_KEY}${sessionId}`,
          JSON.stringify(transcript.map(({ kind, text }) => ({ kind, text }))),
        );
      }
    }
    setPhase('adventure');
  };

  const handleResume = (selectedCampaignId: string) => {
    setNotice(null);
    setResumingCampaignId(selectedCampaignId);
    const epoch = currentAuthEpoch();
    resumeCampaign.mutate({ campaignId: selectedCampaignId }, {
      onSuccess: (resumed) => {
        if (!accountWriteAllowed(epoch)) return;
        const transcript: TranscriptEntry[] = historyToEntries(resumed.history, { opening: resumed.state.scene?.opening });
        setCampaignId(resumed.campaign_id);
        writeAdvisoryCache(LAST_CAMPAIGN_KEY, resumed.campaign_id);
        writeAdvisoryCache(`${TRANSCRIPT_KEY}${resumed.session_id}`, JSON.stringify(transcript));
        setEntries(transcript);
        setCombatEntries(mergeCombatHistory(resumed.combat_history));
        setCombatEndNotice(null);
        setCombatStartNotice(null);
        // An open conversation (the engine's projection) stays in "Söyle" with that person; otherwise "Yap".
        const resumedMode = resumeComposerMode(resumed.state);
        setInteractionMode(resumedMode.mode);
        setConversationTargetId(resumedMode.targetId);
        setUndoneJustNow(false);
        setActiveTab('world');
        previousCombatActive.current = null;
        setSessionId(resumed.session_id);
        setMessage('');
        setPhase('adventure');
        setResumingCampaignId(null);
        applyGameState(queryClient, resumed.session_id, resumed.state);
        void queryClient.invalidateQueries({ queryKey: getGetCampaignsQueryKey() });
      },
      onError: (error) => {
        if (!accountWriteAllowed(epoch)) return;
        setResumingCampaignId(null);
        setNotice({ tone: 'error', title: 'Macera açılamadı', detail: friendlyError(error, 'Bu macera güvenli biçimde yüklenemedi.') });
      },
    });
  };

  const submitAmbientEventAction = (request: AmbientEventActionRequest) => {
    // Its own retry is allowed; a play move or species action that is still unresolved is not overtaken.
    const unresolved = blockingMutation(true);
    if (unresolved) {
      setNotice(unresolved);
      return;
    }
    pendingAmbientActionRef.current = request;
    setAmbientActionRequest(request);
    setAmbientActionError(false);
    const issued = nextRevision();
    resolveAmbientEventAction.mutate(
      {
        sessionId: request.sessionId,
        eventInstanceId: request.eventInstanceId,
        data: request.data,
      },
      {
        onSuccess: (response) => {
          applyGameState(queryClient, request.sessionId, response.state, { revision: issued });
          if (pendingAmbientActionRef.current === request) {
            pendingAmbientActionRef.current = null;
            setAmbientActionResult(response.result);
            setAmbientActionRequest(null);
            setAmbientActionError(false);
            const move = ambientFollowUpMove(request.data.action, response.result.status);
            if (move) submitTurnRef.current(move, undefined, 'do');
            // D-128: a joined event is the server's live one-step undo target and its own history row.
            if (response.result.status === 'APPLIED' && activeSessionRef.current === request.sessionId) {
              setLastTurn({ sessionId: request.sessionId, actionId: request.data.action_id, outcome: null, label: null, purseSpentCp: null });
              setUndoneJustNow(false);
              if (campaignId) {
                const readRevision = nextRevision();
                void getCampaign(campaignId).then((detail) => {
                  if (activeSessionRef.current !== request.sessionId) return;
                  // An older read never overwrites a newer story: the state gate decides for both.
                  if (!applyGameState(queryClient, request.sessionId, detail.state, { revision: readRevision })) return;
                  setEntries(historyToEntries(detail.history, { opening: detail.state.scene?.opening }));
                }).catch(() => undefined);
              }
            }
          }
        },
        onError: (error) => {
          handleAmbientActionError(error, request, {
            pendingRef: pendingAmbientActionRef,
            setRequest: setAmbientActionRequest,
            setNotice,
            setError: setAmbientActionError,
          });
        },
      },
    );
  };

  const handleAmbientAction = (action: AmbientEventActionInputAction) => {
    const event = state?.scene?.ambient_event;
    if (
      !sessionId
      || !event
      || !state?.scene
      || pendingAmbientActionRef.current
      || !isActiveBlueAmbientEvent(event, state.scene.referents)
    ) {
      return;
    }

    const request = createAmbientEventActionRequest(
      sessionId,
      event.instance_id,
      action,
    );
    setAmbientActionResult(null);
    submitAmbientEventAction(request);
  };

  const retryAmbientAction = () => {
    const request = pendingAmbientActionRef.current;
    if (!request || resolveAmbientEventAction.isPending) return;
    submitAmbientEventAction(request);
  };

  const { submitTurn } = useTurnSend({
    sessionId, campaignId, state, entries, interactionMode, conversationTargetId, combatTargetId,
    TRANSCRIPT_KEY, RECOVERY_API,
    activeSessionRef, inFlightSessionsRef, undoPendingRef, undoRequestsRef, messageRef, wasAtBottom, submitTurnRef, submitLevelUpRef, serverRecoveryRef,
    turnLifetime, queryClient, primalKnowledgeIntent, tacticalMindIntent, redrawPrimalKnowledge,
    blockingMutation, pendingTurnNotice, recoveryHandlers, retryPendingTurn,
    setNotice, setResultCue, setEntries, setNewResponseEntryIndex, setCombatEntries, setCombatEndNotice, setCombatStartNotice, setCombatTargetId,
    setConversationTargetId, setLevelUpCard, setMessage, setLastTurn, setUndoneJustNow, setInFlightSessions, setPanelEpoch,
  });

  const submitEconomicStep = (action: EconomicAction) => {
    const step = economicTurnRequest(action);
    submitTurn(step.message, undefined, 'do', false, step.economic_action);
  };
  const submitLevelUp = (fresh?: LevelUpRequest) => {
    if (!sessionId || !campaignId || !accountWriteAllowed(currentAuthEpoch()) || inFlightSessionsRef.current.has(sessionId)
      || undoPendingRef.current.has(sessionId) || undoRequestsRef.current.has(sessionId)) return;
    const owner = currentAccountOwner() ?? LOCAL_OWNER;
    const stored = readPending(owner, campaignId);
    if (fresh ? Boolean(stored) : stored?.kind !== 'level_up') { setNotice(pendingTurnNotice()); return; }
    if (fresh) { const blocked = blockingMutation(); if (blocked) { setNotice(blocked); return; } }
    const started = turnLifetime.begin(); if (!started) return;
    const operation = withActionDeadline(started, startDeadline());
    const request = stored ? stored.request as LevelUpRequest : fresh!;
    if (request.campaign_id !== campaignId) { operation.close(); return; }
    let key: ReturnType<typeof createIntentKey>;
    try { key = stored ? resumePending(stored.key, currentAuthEpoch()).key : createIntentKey(owner, campaignId, request, 'level_up'); }
    catch { operation.close(); setNotice(pendingTurnNotice()); return; }
    inFlightSessionsRef.current.add(sessionId);
    setInFlightSessions(new Set(inFlightSessionsRef.current)); setNotice(null);
    void (async () => {
      const response = await applyGameSessionLevelUp(sessionId, { ...request, action_id: key.actionId }, { signal: operation.signal });
      if (!operation.isCurrent()) return;
      if (operation.deadlineExpired()) throw new ActionDeadlineError();
      if (response.action_id !== key.actionId || response.session_id !== sessionId || response.result.status !== 'applied') throw new ReconciliationError();
      await settlePending(key, { kind: 'applied', response }, async () => {
        const revision = nextRevision();
        const snapshot = await reconcileState(queryClient, getGetGameSessionStateQueryKey(sessionId), operation,
          signal => getCampaign(campaignId, { signal }));
        if (!operation.isCurrent() || operation.deadlineExpired()) throw new ReconciliationError();
        if (!applyGameState(queryClient, sessionId, snapshot.state, { revision, isCurrent: operation.isCurrent })) throw new ReconciliationError();
      });
      if (!operation.isCurrent()) return;
      setLastTurn(null);
      setNotice({ tone: 'success', title: `${request.target_level}. seviye seçimleri kaydedildi`, detail: 'Seviye seçimleri sunucudan doğrulandı. Desteklenmeyen etkiler karakter kaydında ayrıca gösterilir.' });
      void queryClient.invalidateQueries({ queryKey: getGetCampaignsQueryKey() });
    })().catch(error => {
      if (!operation.isCurrent()) return;
      if (statusCode(error) === 422) closePending(key, 'cancelled', { kind: 'server_rejected', status: 422 });
      setNotice({ tone: 'warning', title: 'Seviye işlemi doğrulanamadı', detail: error instanceof ReconciliationError ? RETRY_MESSAGE : friendlyError(error, 'İşlem uygulanmış olabilir. Aynı kimlikle yeniden dene veya sunucudan durumunu kontrol et.'),
        ...(readPending(owner, campaignId) ? { retry: retryPendingTurn, recover: recoveryHandlers() } : {}) });
    }).finally(() => {
      inFlightSessionsRef.current.delete(sessionId);
      if (operation.isCurrent()) setInFlightSessions(new Set(inFlightSessionsRef.current));
      operation.close();
    });
  };
  submitLevelUpRef.current = submitLevelUp;



  const submitCurrentTurn = () => submitTurn(message, undefined, interactionMode);
  if (phase === 'library') return <CampaignLibrary campaigns={campaignsQuery.data} locationCatalog={campaignStartOptionsQuery.data} loading={campaignsQuery.isLoading} error={campaignsQuery.error} resuming={resumeCampaign.isPending} resumingCampaignId={resumingCampaignId} notice={notice} onBack={() => { setPhase('opening'); setNotice(null); }} onNew={handleCreate} onResume={handleResume} onRetry={() => void campaignsQuery.refetch()} onDeleted={deletedId => { if (deletedId === campaignId) { setSessionId(''); setCampaignId(''); setEntries([]); setCombatEntries([]); } }} />;
  if (phase === 'creation') return (
    <CharacterCreationScreen
      options={characterOptionsQuery.data}
      catalog={characterCatalogQuery.data}
      startOptions={campaignStartOptionsQuery.data}
      loadingOptions={characterOptionsQuery.isLoading || characterCatalogQuery.isLoading}
      loadingStartOptions={campaignStartOptionsQuery.isLoading}
      optionsError={characterOptionsQuery.error || characterCatalogQuery.error}
      startOptionsError={campaignStartOptionsQuery.error}
      creating={createCampaign.isPending}
      notice={notice}
      onBack={() => { setPhase(creationReturnPhase); setNotice(null); }}
      onCreate={handleCreateCharacter}
      onRetryOptions={() => {
        void characterOptionsQuery.refetch();
        void characterCatalogQuery.refetch();
      }}
      onRetryStartOptions={() => void campaignStartOptionsQuery.refetch()}
    />
  );
  if (!sessionId || phase === 'opening') return <OpeningScreen onCreate={handleCreate} onContinue={handleContinue} creating={createCampaign.isPending} notice={notice} loadingCampaigns={campaignsQuery.isLoading} hasCampaigns={Boolean(campaignsQuery.data?.length)} showNoCampaigns={!campaignsQuery.isLoading && !campaignsQuery.error} />;
  if (phase === 'reveal' && state) return <CharacterReveal state={state} catalog={characterCatalogQuery.data} onContinue={handleRevealContinue} onBack={() => { setPhase('opening'); setSessionId(''); }} />;
  // Why a rest cannot go out now: submitTurn would drop the press (a move or an Undo on its way) or refuse it (an unresolved action).
  const engel = blockingMutation();
  const restBlocked = turnSending ? 'Hamlen işleniyor.'
    : undoBusy ? 'Son hamle geri alınıyor.'
      : engel ? `${engel.title}. ${engel.retry || engel.recover || engel.recheck ? 'Sonucunu Hikâye sayfasından doğrula.' : engel.detail}`
        : undoRequestsRef.current.has(sessionId) ? 'Geri almanın sonucu belirsiz. Hikâye sayfasından yeniden dene.' : undefined;
  const decisionScope = JSON.stringify([currentAccountOwner() ?? LOCAL_OWNER, campaignId, sessionId]);
  return (
    <EnvironmentThemeProvider state={state}>
      <EnvironmentAtmosphere />
      {state && !stateQuery.isLoading && !stateQuery.isError ? (
        <KitapOyun
          state={state}
          hikaye={(sayfala) => (
      <StoryColumn
                sayfala={sayfala}
                topControls={<>
      <LevelUpCard levelUp={levelUpCard} onClose={() => setLevelUpCard(null)} />
      {campaignId && levelUpEarned(state.character) && <LevelUpControls key={`${currentAccountOwner() ?? LOCAL_OWNER}:${campaignId}:${sessionId}`} sessionId={sessionId} campaignId={campaignId}
        disabled={turnSending || undoBusy || Boolean(blockingMutation())} onConfirm={submitLevelUp} />}
      {campaignId && preparesSpells(state) && <SpellPreparationControls key={`${currentAccountOwner() ?? LOCAL_OWNER}:${campaignId}:${sessionId}`} state={state} sessionId={sessionId} campaignId={campaignId} catalog={characterCatalogQuery.data}
        disabled={turnSending || undoBusy || Boolean(blockingMutation())} />}
      {state.economic_offer && <EconomicOfferCard key={state.economic_offer.offer_id} offer={state.economic_offer}
        disabled={turnSending || undoBusy || Boolean(blockingMutation())}
        onConfirm={async (offerId, digest) => { submitEconomicStep({ kind: 'confirm', offer_id: offerId, confirmation_digest: digest }); }}
        onCancel={async (offerId) => { submitEconomicStep({ kind: 'cancel', offer_id: offerId }); }} />}
      {!state.combat.active && <details className="economic-prepare-drawer" data-testid="economic-prepare-drawer">
        <summary>Para ver ya da teklif hazırla</summary>
        <EconomicPrepareControls
        counterparties={(state.npcs ?? []).filter(npc => npc.location === state.location).map(npc => ({ id: npc.id, label: npc.name }))}
        disabled={Boolean(state.economic_offer) || turnSending || undoBusy || Boolean(blockingMutation())}
        onPrepare={async (proposal) => { submitEconomicStep({ kind: 'prepare', proposal }); }} />
      </details>}
      {showsCounter(state, campaignId) && <ShopControls key={`${currentAccountOwner() ?? LOCAL_OWNER}:${campaignId}:${sessionId}:${panelEpoch}`} sessionId={sessionId} campaignId={campaignId}
        disabled={turnSending || undoBusy || Boolean(blockingMutation())} outcome={visibleLastTurn?.outcome ?? null} outcomeKey={visibleLastTurn?.actionId ?? null}
        probeKey={shopProbeKey(state)} onTrade={(text) => submitTurn(text, undefined, 'do')} />}
                </>}
                decisionScope={decisionScope}
                state={state}
                entries={entries}
                message={message}
                setMessage={setMessage}
                tacticalMindOptIn={tacticalMindIntent.selected}
                onTacticalMindChange={(checked) => { tacticalMindIntent.choose(checked); redrawPrimalKnowledge(value => value + 1); }}
                primalKnowledgeOptIn={primalKnowledgeIntent.selected}
                onPrimalKnowledgeChange={(checked) => { primalKnowledgeIntent.choose(checked); redrawPrimalKnowledge(value => value + 1); }}
                interactionMode={interactionMode}
                setInteractionMode={setInteractionMode}
                conversationTargetId={conversationTargetId}
                setConversationTargetId={setConversationTargetId}
                onEndConversation={() => submitTurn('Konuşmayı bitiriyorum.', undefined, 'do')}
                onNewAdventure={reset}
                onDeathMove={(text) => submitTurn(text, undefined, 'do')}
                sessionId={sessionId}
                campaignId={campaignId}
                onKeyboardSubmit={submitCurrentTurn}
                onEconomyCommand={(text, command) => submitTurn(text, command, 'do')}
                sending={turnSending}
                notice={notice}
                saveNotice={kayit.neden}
                scrollRef={attachStory}
                onScroll={handleStoryScroll}
                resultCue={resultCue}
                newResponseEntryIndex={newResponseEntryIndex}
                onJumpToNewResponse={jumpToNewResponse}
                combatEndNotice={combatEndNotice}
                combatStartNotice={combatStartNotice}
                combatTargetId={combatTargetId}
                setCombatTargetId={setCombatTargetId}
                ambientActionResult={ambientActionResult}
                ambientActionRequest={ambientActionRequest}
                ambientActionSending={resolveAmbientEventAction.isPending}
                ambientActionError={ambientActionError}
                onAmbientAction={handleAmbientAction}
                onRetryAmbientAction={retryAmbientAction}
              />
          )}
          karakter={(hikayeyeGec, gecUyari) => <KitapKarakter state={state} sessionId={sessionId} campaignId={campaignId} catalog={characterCatalogQuery.data} decisionScope={decisionScope} conversionBlocked={turnSending || undoBusy || Boolean(blockingMutation())} onCommand={(text, command) => { submitTurn(text, command, 'do'); hikayeyeGec(); }} onRest={(text) => { submitTurn(text, undefined, 'do'); hikayeyeGec(); }} restBlocked={restBlocked} onLateQuestFailure={gecUyari} />}
          canta={<KitapCanta state={state} />}
          dunya={(hikayeyeDon, hikayeyeGec) => <WorldTabs state={state} activeTab={activeTab} setActiveTab={setActiveTab} combatEntries={combatEntries} sessionId={sessionId} campaignId={campaignId} sending={turnSending || undoBusy} onExplorationCommand={(text) => { submitTurn(text, undefined, 'do'); hikayeyeGec(); }} onSetCombatTarget={setCombatTargetId} onDraft={(text, mode = 'do', targetId) => { setInteractionMode(mode); setConversationTargetId(mode === 'say' ? targetId ?? '' : ''); if (state.combat.active && targetId) setCombatTargetId(targetId); setMessage(text); hikayeyeDon(); }} />}
          gunluk={(kabuleGit, gecUyari) => <JournalPanel state={state} sessionId={sessionId} campaignId={campaignId} onGoToAccept={kabuleGit} onLateQuestFailure={gecUyari} />}
          sonHamle={<LastTurnBar
                summary={summarizeTurnOutcome(visibleLastTurn?.outcome)}
                canUndo={undoOffered(state, Boolean(visibleLastTurn))}
                recoveringUndo={undoRequestsRef.current.has(sessionId)}
                busy={undoBusy || turnSending}
                onUndo={undoLastTurn}
                justUndone={undoneJustNow}
                turnLabel={visibleLastTurn?.label}
                purseSpentCp={visibleLastTurn?.purseSpentCp}
              />}
          kaydet={handleSave}
          kaydediliyor={saveBusy}
          kayit={kayit}
          kayitKapat={kayitKapat}
          anaEkran={reset}
        />
      ) : (
        <main className="kitap-oyun-bekle" data-testid="app-session" aria-label="Kampanya hikâyesi">
          {stateQuery.isLoading ? (
            <>
              <div className="dnd-card p-7" data-testid="story-loading">
                <div className="dnd-skeleton h-4 w-36" />
                <div className="dnd-skeleton mt-6 h-28 w-full" />
                <div className="dnd-skeleton mt-4 h-24 w-4/5" />
              </div>
              <StateSkeleton />
            </>
          ) : stateQuery.isError ? (
            <div className="dnd-card p-7 workspace-error" data-testid="error-session-state">
              <div className="flex items-center gap-2 text-(color:--unw-danger-text)">
                <AlertTriangle size={16} /> {statusCode(stateQuery.error) === 503 ? 'Dünya şu an sessiz.' : 'Yolculuğun izleri görünmüyor.'}
              </div>
              <p className="dnd-serif mt-3 text-lg text-(color:--unw-text-soft)">{friendlyError(stateQuery.error, 'Dünya şu an görünmüyor.')}</p>
              {/* The book is closed here, and its desk row with it: saving and the way home stand on the card. */}
              <div className="kitap-oyun-bekle-dugmeler">
                <button className="dnd-button secondary" type="button" data-testid="button-retry-session-state" onClick={() => { if (kayit.durum === 'kaydedildi') kayitKapat(); void stateQuery.refetch(); }}>
                  <RefreshCw size={14} /> Tekrar dene
                </button>
                {campaignId ? (
                  <button className="dnd-button secondary" type="button" data-testid="button-save-campaign" onClick={handleSave} disabled={saveBusy}>
                    {saveBusy ? <RefreshCw className="animate-spin" size={14} /> : <Save size={14} />} Kaydet
                  </button>
                ) : null}
                <button className="dnd-button secondary" type="button" data-testid="button-new-session" onClick={reset}>
                  <House size={14} /> Ana ekrana dön
                </button>
              </div>
              <p className="mt-3" role="status" data-testid="error-session-save">
                {kayit.durum === 'kaydedildi' ? 'Kaydedildi' : kayit.neden ? `${kayit.neden.title}. ${kayit.neden.detail}` : ''}
              </p>
            </div>
          ) : <div className="empty-line" data-testid="empty-session-state">Bu günlük henüz bir durum döndürmedi.</div>}
        </main>
      )}
    </EnvironmentThemeProvider>
  );
}
