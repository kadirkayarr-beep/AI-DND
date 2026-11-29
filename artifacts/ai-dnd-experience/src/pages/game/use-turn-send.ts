import type { Dispatch, MutableRefObject, SetStateAction } from 'react';
import type { QueryClient } from '@tanstack/react-query';
import {
  getGetCampaignsQueryKey,
  getGetGameSessionStateQueryKey,
  getGameSessionState,
  playGameTurn,
  getCampaign,
} from '@workspace/api-client-react';
import type { CampaignDetail, CombatActionInput, EconomicAction, GameState, LevelUpResult, TurnOutcome } from '@workspace/api-client-react';
import { currentAuthEpoch } from '@workspace/api-client-react/custom-fetch';
import type { TranscriptEntry } from '@/components/campaign-transcript';
import type { CombatLogEntry } from '@/components/combat-panel';
import { tacticalMindAvailable } from '@/components/fighter-controls';
import type { Notice, RecoveryState } from '@/components/notice-banner';
import { economicResolutionNotice } from '@/lib/shop-controllers';
import { getTurnInteractionMetadata, type InteractionMode } from '@/lib/action-suggestions';
import { ActionDeadlineError, startDeadline, withActionDeadline } from '@/lib/action-deadline';
import { ReconciliationError, RETRY_MESSAGE, reconcileState, type useActionLifetime } from '@/lib/action-reconciliation';
import { askServer, settlePending, unresolvedActionFrom, type RecoveryApi, type ServerVerdict } from '@/lib/action-recovery';
import { retainCombatTarget } from '@/lib/combat-ui-contract';
import { mergeCombatHistory } from '@/lib/combat-history';
import { applyGameState, nextRevision } from '@/lib/game-state-gate';
import { writeAdvisoryCache } from '@/lib/advisory-cache';
import { closePending, createIntentKey, readPending, resumePending } from '@/lib/pending-action';
import { primalKnowledgeAvailable, type createPrimalKnowledgeIntent } from '@/lib/primal-knowledge';
import { transcriptFollowsBottom } from '@/lib/play-viewport';
import { historyToEntries } from '@/lib/transcript-history';
import { currentAccountOwner } from '@/lib/account-session';
import { LOCAL_OWNER, friendlyError, statusCode } from '@/pages/game/shell-parts';
import type { LevelUpRequest } from '@/components/level-up-controls';
import type { LastTurn } from '@/pages/game/use-undo-last-turn';

type KnowledgeIntent = ReturnType<typeof createPrimalKnowledgeIntent>;

/**
 * Turn send and server recovery, moved out of GameBrowser unchanged (D-574). Both closures keep the names and bodies they had in the
 * component, so the browserless harnesses select them by name; every free name below arrives as a parameter of the same name.
 */
export function useTurnSend({
  sessionId, campaignId, state, entries, interactionMode, conversationTargetId, combatTargetId,
  TRANSCRIPT_KEY, RECOVERY_API,
  activeSessionRef, inFlightSessionsRef, undoPendingRef, undoRequestsRef, messageRef, wasAtBottom, submitTurnRef, submitLevelUpRef, serverRecoveryRef,
  turnLifetime, queryClient, primalKnowledgeIntent, tacticalMindIntent, redrawPrimalKnowledge,
  blockingMutation, pendingTurnNotice, recoveryHandlers, retryPendingTurn,
  setNotice, setResultCue, setEntries, setNewResponseEntryIndex, setCombatEntries, setCombatEndNotice, setCombatStartNotice, setCombatTargetId,
  setConversationTargetId, setLevelUpCard, setMessage, setLastTurn, setUndoneJustNow, setInFlightSessions, setPanelEpoch,
}: {
  sessionId: string;
  campaignId: string;
  state: GameState | undefined;
  entries: TranscriptEntry[];
  interactionMode: InteractionMode;
  conversationTargetId: string;
  combatTargetId: string;
  TRANSCRIPT_KEY: string;
  RECOVERY_API: RecoveryApi;
  activeSessionRef: MutableRefObject<string>;
  inFlightSessionsRef: MutableRefObject<Set<string>>;
  undoPendingRef: MutableRefObject<Set<string>>;
  undoRequestsRef: MutableRefObject<globalThis.Map<string, unknown>>;
  messageRef: MutableRefObject<string>;
  wasAtBottom: MutableRefObject<boolean>;
  submitTurnRef: MutableRefObject<(text: string, combatAction?: CombatActionInput, mode?: InteractionMode, retryPending?: boolean, economicAction?: EconomicAction) => void>;
  submitLevelUpRef: MutableRefObject<(request?: LevelUpRequest) => void>;
  serverRecoveryRef: MutableRefObject<(mode: 'check' | 'abandon', serverActionId?: string, boundSessionId?: string) => Promise<void>>;
  turnLifetime: ReturnType<typeof useActionLifetime>;
  queryClient: QueryClient;
  primalKnowledgeIntent: KnowledgeIntent;
  tacticalMindIntent: KnowledgeIntent;
  redrawPrimalKnowledge: Dispatch<SetStateAction<number>>;
  blockingMutation: (ignoreAmbient?: boolean) => Notice | null;
  pendingTurnNotice: (serverActionId?: string) => Notice;
  recoveryHandlers: (serverActionId?: string) => Notice['recover'];
  retryPendingTurn: () => void;
  setNotice: Dispatch<SetStateAction<Notice | null>>;
  setResultCue: Dispatch<SetStateAction<string>>;
  setEntries: Dispatch<SetStateAction<TranscriptEntry[]>>;
  setNewResponseEntryIndex: Dispatch<SetStateAction<number | null>>;
  setCombatEntries: Dispatch<SetStateAction<CombatLogEntry[]>>;
  setCombatEndNotice: Dispatch<SetStateAction<string | null>>;
  setCombatStartNotice: Dispatch<SetStateAction<string | null>>;
  setCombatTargetId: Dispatch<SetStateAction<string>>;
  setConversationTargetId: Dispatch<SetStateAction<string>>;
  setLevelUpCard: Dispatch<SetStateAction<LevelUpResult | null>>;
  setMessage: Dispatch<SetStateAction<string>>;
  setLastTurn: Dispatch<SetStateAction<LastTurn | null>>;
  setUndoneJustNow: Dispatch<SetStateAction<boolean>>;
  setInFlightSessions: Dispatch<SetStateAction<Set<string>>>;
  setPanelEpoch: Dispatch<SetStateAction<number>>;
}) {
  const submitTurn = (
    text: string,
    combatAction?: CombatActionInput,
    mode: InteractionMode = interactionMode,
    retryPending = false,
    economicAction?: EconomicAction,
  ) => {
    const draft = text.trim();
    if (!sessionId || undoPendingRef.current.has(sessionId) || undoRequestsRef.current.has(sessionId) || inFlightSessionsRef.current.has(sessionId)) return;
    if (!retryPending && (draft.length < 1 || draft.length > 4000)) return;
    const actionScope = campaignId || sessionId;
    const ownerId = currentAccountOwner() ?? LOCAL_OWNER;
    const stored = readPending(ownerId, actionScope);
    if (retryPending ? !stored : stored) {
      // An earlier move is unresolved: no new move goes out, the typed draft stays as it is.
      if (stored) setNotice(pendingTurnNotice());
      return;
    }
    if (stored?.kind === 'level_up') { submitLevelUpRef.current(); return; }
    const elsewhere = retryPending ? null : blockingMutation();
    if (elsewhere) {
      setNotice(elsewhere);
      return;
    }
    const startedOperation = turnLifetime.begin();
    if (!startedOperation) return;
    // One absolute budget for the whole action (token read, mutation, reconciliation): it is never reset by a sub-step.
    const actionDeadline = startDeadline();
    const operation = withActionDeadline(startedOperation, actionDeadline);
    setResultCue('');
    setNotice(null);
    const fresh = stored ? null : getTurnInteractionMetadata(
      state, mode, conversationTargetId, combatTargetId, Boolean(combatAction),
    );
    // Fresh consent is scoped again at dispatch. A stored retry never consults current controls.
    if (!stored) tacticalMindIntent.sync({ key: JSON.stringify([ownerId, campaignId, sessionId, mode]), available: tacticalMindAvailable(state, fresh, combatAction) });
    if (!stored) primalKnowledgeIntent.sync({
      key: JSON.stringify([ownerId, campaignId, sessionId, mode]),
      available: primalKnowledgeAvailable(state, fresh, combatAction),
    });
    // The original request body is stored with the pending action, so a retry resends exactly that.
    // A card step is its own request: the fixed message and the economic action only, never the composer's draft.
    const cardStep: Record<string, unknown> | null = economicAction ? { message: draft, economic_action: economicAction } : null;
    const request: Record<string, unknown> = stored?.request ?? cardStep ?? {
      message: draft,
      interaction_mode: fresh?.interaction_mode,
      ...(combatAction ? { combat_action: combatAction } : {}),
      ...(state?.combat.active && state.combat.combat_id ? {
        combat_id: state.combat.combat_id, combat_round: state.combat.round,
        combat_turn_index: state.combat.current_turn_index,
      } : {}),
      ...(fresh?.target_id ? { target_id: fresh.target_id } : {}),
      ...(primalKnowledgeIntent.selected ? { check_feature: 'primal_knowledge' } : tacticalMindIntent.selected ? { check_feature: 'tactical_mind' } : {}),
    };
    let key: ReturnType<typeof createIntentKey>;
    try {
      key = stored ? resumePending(stored.key, currentAuthEpoch()).key : createIntentKey(ownerId, actionScope, request);
    } catch {
      // The move could not be recorded (no secure UUID, or an earlier move already holds the slot): say so, send nothing.
      operation.close();
      setNotice({ tone: 'error', title: 'Hamle kaydedilemedi', detail: 'Hamle güvenle kaydedilemediği için gönderilmedi. Sayfayı yenileyip tekrar dene; yazdığın metin taslakta duruyor.' });
      return;
    }
    // Consume only a newly recorded command. Unknown outcomes keep their original request in pending storage;
    // retry/refusal/recovery must not consume consent belonging to an unrelated later draft.
    if (!stored) { primalKnowledgeIntent.choose(false); tacticalMindIntent.choose(false); redrawPrimalKnowledge(value => value + 1); }
    const actionId = key.actionId;
    const trimmed = String(request.message ?? '');
    // Görev 26: the purse before this move, for the undo confirmation; a retried stored move cannot know it.
    const purseBefore = stored ? null : state?.wallet?.total_cp ?? null;
    const metadata = { interaction_mode: request.interaction_mode as InteractionMode };
    inFlightSessionsRef.current.add(sessionId);
    setInFlightSessions(new Set(inFlightSessionsRef.current));
    const epoch = currentAuthEpoch();
    let receiptReceived = false;
    void playGameTurn(sessionId, {
        ...request,
        action_id: actionId,
    } as Parameters<typeof playGameTurn>[1], { signal: operation.signal }).then(async (result) => {
        // A reply that arrives after the deadline is never applied: the outcome was already declared unknown.
        if (!operation.isCurrent() || operation.deadlineExpired()) return;
        receiptReceived = true;
        const stateKey = getGetGameSessionStateQueryKey(sessionId);
        const readRevision = nextRevision();
        const snapshot = await reconcileState<{ state: GameState; history: CampaignDetail['history'] | null; combat_history: CampaignDetail['combat_history'] | null }>(queryClient, stateKey, operation, (signal) =>
          campaignId ? getCampaign(campaignId, { signal })
            : getGameSessionState(sessionId, { signal }).then(state => ({ state, history: null, combat_history: null })));
        if (!operation.isCurrent()) return;
        result = { ...result, state: snapshot.state };
        const stillVisible = activeSessionRef.current === sessionId;
        // Only a reconciled, committed result closes the pending action.
        closePending(key, 'confirmed');
        const next: TranscriptEntry[] = snapshot.history ? historyToEntries(snapshot.history, {
          opening: snapshot.state.scene?.opening, lastPlayerMode: metadata.interaction_mode,
        }) : [
          ...entries,
          { kind: 'player' as const, text: trimmed, mode: metadata.interaction_mode },
          {
            kind: 'narration' as const,
            text: result.narration,
            skillCheckResult: result.skill_check_result ?? undefined,
            live: true,
          },
        ];
        const wasFollowingResponse = transcriptFollowsBottom(wasAtBottom.current);
        if (stillVisible) {
          setEntries(next);
          setNewResponseEntryIndex(wasFollowingResponse ? null : next.length - 1);
        }
        writeAdvisoryCache(
          `${TRANSCRIPT_KEY}${sessionId}`,
          JSON.stringify(next.map(({ kind, text, skillCheckResult, mode, undone, undoNote, undoTargetUnknown }) => ({
            kind, text, ...(mode ? { mode } : {}), ...(skillCheckResult ? { skillCheckResult } : {}),
            ...(undone ? { undone } : {}), ...(undoNote ? { undoNote } : {}), ...(undoTargetUnknown ? { undoTargetUnknown } : {}),
          }))),
        );
        const combatResult = result.combat_result;
        const combatHistoryEntry = result.combat_history_entry;
        if (stillVisible && snapshot.combat_history) {
          setCombatEntries(mergeCombatHistory(snapshot.combat_history));
        } else if (stillVisible && combatHistoryEntry) {
          setCombatEntries((current) => mergeCombatHistory(
            [combatHistoryEntry],
            current,
          ));
        }
        if (stillVisible && combatResult) {
          if (combatResult.combat_ended) {
            const endReason = combatResult.end_reason;
            setCombatEndNotice(
              endReason === 'target_defeated'
                ? 'Rakip etkisiz hale getirildi.'
                : endReason === 'player_defeated'
                  ? 'Karakter bilinç kaybetti.'
                  : 'Çatışma sona erdi.',
            );
          } else {
            setCombatEndNotice(null);
          }
          if (!retainCombatTarget(combatTargetId, result.state.combat, Boolean(combatResult.combat_ended))) {
            setCombatTargetId('');
          }
        } else if (stillVisible) {
          setCombatEndNotice(null);
        }
        if (stillVisible) {
          const actor = result.state.combat.participant_records?.find((participant) => participant.is_current_actor);
          setCombatStartNotice(combatResult?.combat_started === true ? `Sıra: ${actor?.name ?? result.state.combat.current_actor_id ?? ''}` : null);
        }
        if (stillVisible) setLevelUpCard(result.level_up ?? null);
        applyGameState(queryClient, sessionId, result.state, { revision: readRevision, isCurrent: operation.isCurrent });
        if (stillVisible && !stored) setConversationTargetId('');
        const outcomeMessages = (result.quest_outcomes ?? []).map((outcome) => {
          const quest = result.state.quests.find((item) => item.quest_id === outcome.quest_id);
          const objective = quest?.objectives.find((item) => item.objective_id === outcome.objective_id);
          const transition = {
            accepted: 'görev kabul edildi',
            objective_progress: 'görev hedefinde ilerleme kaydedildi',
            objective_completed: 'görev hedefi tamamlandı',
            completed: 'görev tamamlandı',
            cancelled: 'görev iptal edildi',
          }[outcome.transition] ?? 'görev durumu güncellendi';
          return `${quest?.title ?? 'Görev'}: ${transition}${objective ? ` — ${objective.description}` : ''}.`;
        });
        if (stillVisible && outcomeMessages.length) {
          setNotice({
            tone: 'success',
            title: 'Görev güncellendi',
            detail: outcomeMessages.join(' '),
          });
        }
  // A retry resends the stored move; a draft that is still that same text is consumed with it, but text the
  // player changed or typed meanwhile belongs to a later, deliberate move and stays.
  // A card step never carried the composer's draft, so it leaves the draft as it is.
  if (stillVisible && !request.economic_action && (!stored || messageRef.current.trim() === trimmed)) {
    setMessage('');
  }
  // The engine's own receipt for a card step.
  const receipt = result.economic_resolution;
  if (stillVisible && receipt) {
    setNotice({ tone: receipt.status === 'applied' ? 'success' : 'warning', title: 'Teklif',
      detail: economicResolutionNotice(receipt) ?? '' });
  }
        // Prepare/cancel and non-consuming confirm refusals retain the engine's previous undo checkpoint.
        // Other refusals consume the card and are turns, just like applied confirmations.
        const nonConsumingConfirm = result.turn_outcome?.action === 'economic_confirm'
          && receipt?.status === 'refused'
          && ['offer_not_prepared', 'digest_mismatch', 'stale'].includes(receipt.reason_code ?? '');
        const cardStepOnly = result.turn_outcome?.action === 'economic_prepare'
          || result.turn_outcome?.action === 'economic_cancel' || nonConsumingConfirm;
        if (stillVisible && !cardStepOnly) {
          const purseAfter = snapshot.state.wallet?.total_cp ?? null;
          setLastTurn({ sessionId, actionId, outcome: result.turn_outcome ?? null,
            // A card's fixed words name nothing: its engine summary names the turn instead.
            label: receipt?.public_summary ?? (request.economic_action ? null : trimmed),
            purseSpentCp: purseBefore !== null && purseAfter !== null ? purseBefore - purseAfter : null });
          setUndoneJustNow(false);
        }
        void queryClient.invalidateQueries({ queryKey: getGetCampaignsQueryKey() });
      }).catch((error) => {
        // A superseded or closed screen proves nothing about the server: the pending action stays.
        if (!operation.isCurrent()) return;
        if (activeSessionRef.current !== sessionId) return;
        const failure = statusCode(error) ?? 0;
        const refusal = (error as { data?: { detail?: { not_applied?: unknown; code?: unknown } } } | null)?.data?.detail;
        let evidence: Parameters<typeof closePending>[2];
        if (refusal?.not_applied === true && typeof refusal.code === 'string') evidence = { kind: 'server_not_applied', code: refusal.code };
        // A schema-invalid body proves nothing if the stored request itself was lost or damaged: the original body may have committed.
        else if (failure === 422 && typeof request.message === 'string') evidence = { kind: 'server_rejected', status: failure };
        if (!receiptReceived && evidence) {
          // After a reload the composer is empty and the text lived only in the pending record: give it back.
          // Only a move that came from the composer (it always carries an interaction mode) gives its text back;
          // a pending passive wait has no draft to restore.
          if (!messageRef.current.trim() && request.interaction_mode) setMessage(trimmed);
          // Only the server's own "never applied" answer (or a schema-invalid body) closes the move; the draft stays,
          // and the next Send is a new move with a new UUID. A bare 404/409/500 never gets here.
          closePending(key, 'cancelled', evidence);
          void queryClient.invalidateQueries({ queryKey: getGetGameSessionStateQueryKey(sessionId) });
        }
        const unresolved = Boolean(readPending(ownerId, actionScope));
        const blockedBy = unresolvedActionFrom(error);
        if (blockedBy) {
          // This NEW move was refused (and durably closed) because an earlier action of the campaign is still unresolved,
          // e.g. started in another tab or before a re-login. The draft stays; the player decides, with the server's help.
          setNotice({
            tone: 'warning', title: 'Tamamlanmamış bir hamle var',
            detail: 'Bu kampanyada sonucu henüz kesinleşmemiş bir hamle var (başka bir sekme veya önceki oturum). Yeni hamle uygulanmadı; yazdığın metin taslakta duruyor. Önce o hamlenin durumunu sunucudan kontrol et ya da bilinçli olarak vazgeç.',
            recover: recoveryHandlers(blockedBy.actionId),
          });
          return;
        }
        // An expired budget is an UNKNOWN outcome: the server may have committed it. The draft and the key stay, and only
        // the player's own retry (same id) or the server's verdict can settle it.
        const deadlineExpired = error instanceof ActionDeadlineError || operation.deadlineExpired();
        setNotice({
          tone: deadlineExpired ? 'warning' : 'error',
          title: deadlineExpired ? 'Hamlenin sonucu belirsiz' : statusCode(error) === 503 ? 'Dünya şu an sessiz' : Number(statusCode(error)) >= 500 ? 'Bir aksaklık oldu' : 'Hamle sonuçlanamadı',
          detail: deadlineExpired
            ? 'Süre doldu ve sunucudan yanıt alınamadı; hamle uygulanmış olabilir. Aynı hamleyi yeniden dene: kayıtlı işlem kimliği korunuyor, yazdığın metin taslakta duruyor.'
            : error instanceof ReconciliationError ? RETRY_MESSAGE : friendlyError(error, 'Bu hamleyi şu haliyle gerçekleştiremiyorsun.'),
          ...(unresolved ? { retry: retryPendingTurn, recover: recoveryHandlers() } : {}),
        });
      }).finally(() => {
        inFlightSessionsRef.current.delete(sessionId);
        if (operation.isCurrent()) setInFlightSessions(new Set(inFlightSessionsRef.current));
        operation.close();
    });
  };
  submitTurnRef.current = submitTurn;

  // Asks the server what it recorded for the unresolved action (or closes it for good on `abandon`). The browser record is
  // only a convenience: a verdict comes from the server's stored receipt or durable refusal, never from a timeout or a 404/503.
  const serverRecovery = async (mode: 'check' | 'abandon', serverActionId?: string, boundSessionId?: string) => {
    // A notice created for another session or campaign must not ask or close an id of this one.
    if (boundSessionId !== undefined && boundSessionId !== sessionId) {
      setNotice((current) => (current?.recover ? null : current));
      return;
    }
    const scope = campaignId || sessionId;
    const storedAny = readPending(currentAccountOwner() ?? LOCAL_OWNER, scope);
    const actionId = serverActionId ?? storedAny?.key.actionId;
    // The local record is settled only when it is the very id being asked about.
    const stored = storedAny && storedAny.key.actionId === actionId ? storedAny : null;
    if (!sessionId || !actionId || inFlightSessionsRef.current.has(sessionId)) return;
    const operation = turnLifetime.begin();
    if (!operation) return;
    inFlightSessionsRef.current.add(sessionId);
    setInFlightSessions(new Set(inFlightSessionsRef.current));
    const reconcileFromServer = async () => {
      const stateKey = getGetGameSessionStateQueryKey(sessionId);
      const readRevision = nextRevision();
      const snapshot = await reconcileState<{ state: GameState; history: CampaignDetail['history'] | null; combat_history: CampaignDetail['combat_history'] | null }>(
        queryClient, stateKey, operation,
        async (signal) => (campaignId
          ? getCampaign(campaignId, { signal })
          : { state: await getGameSessionState(sessionId, { signal }), history: null, combat_history: null }));
      if (!operation.isCurrent()) throw new ReconciliationError();
      const accepted = applyGameState(queryClient, sessionId, snapshot.state, { revision: readRevision, isCurrent: operation.isCurrent });
      if (!accepted) throw new ReconciliationError();
      setCombatStartNotice(null);
      if (snapshot.history) {
        const next: TranscriptEntry[] = historyToEntries(snapshot.history, { opening: snapshot.state.scene?.opening });
        setEntries(next);
        writeAdvisoryCache(`${TRANSCRIPT_KEY}${sessionId}`, JSON.stringify(next.map(({ kind, text, skillCheckResult, undone, undoNote, undoTargetUnknown }) => ({
          kind, text, ...(skillCheckResult ? { skillCheckResult } : {}),
          ...(undone ? { undone } : {}), ...(undoNote ? { undoNote } : {}), ...(undoTargetUnknown ? { undoTargetUnknown } : {}),
        }))));
      }
      if (snapshot.combat_history) setCombatEntries(mergeCombatHistory(snapshot.combat_history));
      void queryClient.invalidateQueries({ queryKey: getGetCampaignsQueryKey() });
    };
    // B3: a settled verdict unlocks only when no unresolved local record is left; anything else stays locked.
    const settled = (status: 'applied' | 'not_applied'): RecoveryState => ({
      status, loading: false, mutationAllowed: !readPending(currentAccountOwner() ?? LOCAL_OWNER, scope), scope,
    });
    const unknownNotice = (detail: string, title = 'Sonuç belirsiz'): Notice => ({
      tone: 'warning', title, detail,
      ...(stored ? { retry: retryPendingTurn } : {}),
      recover: recoveryHandlers(serverActionId), checkLabel: 'Tekrar kontrol et',
      recovery: { status: 'unknown', loading: false, mutationAllowed: false, scope },
    });
    const noticeFor = (verdict: ServerVerdict): Notice => {
      if (verdict.kind === 'applied') {
        // The stored answer may be historical (the move was undone later): the screen shows the server's present, never the old receipt.
        return { tone: 'success', title: 'Hamle sonucu sunucudan alındı', recovery: settled('applied'),
          detail: 'Sunucu bu hamlenin kaydını doğruladı; hamle yeniden gönderilmedi. Ekran sunucudaki güncel durumu gösteriyor: hamle sonradan geri alındıysa geri alınmış hâli görünür. Yeni bir hamle gönderebilirsin.' };
      }
      if (verdict.kind === 'unresolved' && verdict.timedOut) {
        return unknownNotice('Sunucu belirlenen sürede yanıt vermedi. Hamle kaydedilmiş de olabilir, kaydedilmemiş de; ödeme yeniden gönderilmedi. Sonuç doğrulanana kadar yeni hamleler kilitli.');
      }
      if (verdict.kind === 'not_applied') {
        return {
          tone: 'warning', title: 'Hamle uygulanmadı', recovery: settled('not_applied'),
          detail: stored
            ? 'Sunucu bu hamlenin hiç uygulanmadığını ve sonradan da uygulanamayacağını doğruladı. Yazdığın metin taslakta duruyor; istersen yeniden gönderebilirsin.'
            : 'Sunucu bu hamlenin hiç uygulanmadığını ve sonradan da uygulanamayacağını doğruladı. Hamle başka bir sekmeden veya önceki oturumdan kalmıştı; istersen yeni bir hamle gönderebilirsin.',
        };
      }
      return {
        tone: 'warning',
        title: verdict.processing ? 'Hamle şu anda işleniyor' : 'Sunucuda henüz sonuç yok',
        detail: verdict.processing
          ? 'Sunucu bu hamleyi hâlâ işliyor. Biraz sonra durumu yeniden kontrol et; kimlik korunuyor.'
          : 'Sunucu bu hamle için bir sonuç kaydetmedi, ama bu hamlenin hiç uygulanmayacağı anlamına gelmez. Aynı hamleyi yeniden deneyebilir ya da bilinçli olarak vazgeçebilirsin.',
        ...(stored ? { retry: retryPendingTurn } : {}),
        recover: recoveryHandlers(serverActionId),
        recovery: { status: verdict.state === 'unknown' ? 'unknown' : 'unresolved', loading: false, mutationAllowed: false, scope },
      };
    };
    try {
      // Bounded (B3): a silent server ends as `unknown`; the switch to another campaign aborts the wait (operation.signal).
      const verdict = await askServer(RECOVERY_API, mode, sessionId, actionId, { signal: operation.signal });
      if (!operation.isCurrent()) return;
      if (stored) await settlePending(stored.key, verdict, reconcileFromServer);
      else if (verdict.kind === 'applied') await reconcileFromServer();
      // State, story and the last-turn slot come from the same server read: an earlier turn's outcome or undo target is
      // dropped, and a historical answer (an undone move) is never put back as the last turn.
      // A recovered applied move is a turn reply too: the "only the last turn" line no longer applies.
      // D-110: only a move the server still names as its live undo target is put back, so a lost reply keeps its undo.
      if (verdict.kind === 'applied') {
        const reply = (verdict.response && typeof verdict.response === 'object' ? verdict.response : {}) as {
          turn_outcome?: TurnOutcome | null; economic_resolution?: { public_summary?: string | null } | null };
        const typed = stored && !stored.request.economic_action && typeof stored.request.message === 'string' ? stored.request.message.trim() : null;
        setLastTurn(verdict.undoAvailable ? { sessionId, actionId, outcome: reply.turn_outcome ?? null,
          label: reply.economic_resolution?.public_summary ?? typed, purseSpentCp: null } : null);
        setUndoneJustNow(false);
      }
      // A settled verdict also resets the counter panel (its waiting gate and old quote/seq) from the same server read.
      if (verdict.kind === 'applied' || verdict.kind === 'not_applied') setPanelEpoch((epoch) => epoch + 1);
      if (verdict.kind === 'not_applied' && stored && typeof stored.request.message === 'string' && stored.request.interaction_mode && !messageRef.current.trim()) {
        setMessage(stored.request.message);
      }
      setNotice(noticeFor(verdict));
    } catch (error) {
      if (!operation.isCurrent()) return;
      setNotice({
        tone: 'error', title: 'Sunucudan yanıt alınamadı',
        detail: error instanceof ReconciliationError ? RETRY_MESSAGE : friendlyError(error, 'Sunucu bu hamle hakkında bir şey söylemedi. Bu bir iptal kanıtı değildir; hamlenin kimliği korunuyor.'),
        ...(stored ? { retry: retryPendingTurn } : {}),
        recover: recoveryHandlers(serverActionId), checkLabel: 'Tekrar kontrol et',
        recovery: { status: 'unknown', loading: false, mutationAllowed: false, scope },
      });
    } finally {
      inFlightSessionsRef.current.delete(sessionId);
      if (operation.isCurrent()) setInFlightSessions(new Set(inFlightSessionsRef.current));
      operation.close();
    }
  };
  serverRecoveryRef.current = serverRecovery;

  return { submitTurn };
}
