import { useRef, useState, type Dispatch, type MutableRefObject, type SetStateAction } from 'react';
import { useQueryClient } from '@tanstack/react-query';
import {
  getGetCampaignsQueryKey,
  getGetGameSessionStateQueryKey,
  getGameSessionState,
  undoGameTurn,
  getCampaign,
} from '@workspace/api-client-react';
import type { CampaignDetail, GameState, TurnOutcome } from '@workspace/api-client-react';
import { ApiError } from '@workspace/api-client-react/custom-fetch';
import type { TranscriptEntry } from '@/components/campaign-transcript';
import type { CombatLogEntry } from '@/components/combat-panel';
import type { Notice } from '@/components/notice-banner';
import { applyGameState, nextRevision } from '@/lib/game-state-gate';
import { ReconciliationError, reconcileState, type useActionLifetime } from '@/lib/action-reconciliation';
import { startDeadline, withActionDeadline } from '@/lib/action-deadline';
import { mergeCombatHistory } from '@/lib/combat-history';
import { historyToEntries } from '@/lib/transcript-history';
import { friendlyError, statusCode } from '@/pages/game/shell-parts';

export type LastTurn = { sessionId: string; actionId: string; outcome: TurnOutcome | null; label?: string | null; purseSpentCp?: number | null };

/** Undo of the last turn: one request per session, a request kept while its outcome is unknown, and the state read back from the server. */
export function useUndoLastTurn({ sessionId, campaignId, lastTurn, lastTurnRef, setLastTurn, setUndoneJustNow, inFlightSessionsRef, activeSessionRef, turnLifetime, blockingMutation, setNotice, setEntries, setCombatEntries, setPanelEpoch }: {
  sessionId: string;
  campaignId: string;
  lastTurn: LastTurn | null;
  lastTurnRef: MutableRefObject<LastTurn | null>;
  setLastTurn: Dispatch<SetStateAction<LastTurn | null>>;
  setUndoneJustNow: Dispatch<SetStateAction<boolean>>;
  inFlightSessionsRef: MutableRefObject<Set<string>>;
  activeSessionRef: MutableRefObject<string>;
  turnLifetime: ReturnType<typeof useActionLifetime>;
  blockingMutation: () => Notice | null;
  setNotice: Dispatch<SetStateAction<Notice | null>>;
  setEntries: Dispatch<SetStateAction<TranscriptEntry[]>>;
  setCombatEntries: Dispatch<SetStateAction<CombatLogEntry[]>>;
  setPanelEpoch: Dispatch<SetStateAction<number>>;
}) {
  const queryClient = useQueryClient();
  const [undoPendingSessions, setUndoPendingSessions] = useState<Set<string>>(new Set());
  const undoPendingRef = useRef(new Set<string>());
  const undoRequestsRef = useRef(new globalThis.Map<string, {
    generation: number;
    scope: string;
    actionId: string;
    targetActionId: string;
  }>());
  const undoGenerationRef = useRef(0);
  const undoScope = `${campaignId ?? ''}:${sessionId}`;
  const undoScopeRef = useRef(undoScope);
  if (undoScopeRef.current !== undoScope) {
    undoScopeRef.current = undoScope;
    undoGenerationRef.current += 1;
  }
  const undoBusy = undoPendingSessions.has(sessionId);
  const visibleLastTurn = lastTurn && lastTurn.sessionId === sessionId ? lastTurn : null;
  const undoLastTurn = () => {
    const pendingRequest = undoRequestsRef.current.get(sessionId);
    if (!sessionId || (!visibleLastTurn && !pendingRequest) || undoPendingRef.current.has(sessionId) || inFlightSessionsRef.current.has(sessionId)) return;
    // An unresolved move may still commit; undoing around it would let a later retry land after the undo.
    const unresolved = blockingMutation();
    if (unresolved) {
      setNotice(unresolved);
      return;
    }
    const target = pendingRequest?.targetActionId ?? visibleLastTurn!.actionId;
    if (pendingRequest && visibleLastTurn && pendingRequest.targetActionId !== target) return;
    const startedOperation = turnLifetime.begin();
    if (!startedOperation) return;
    const operation = withActionDeadline(startedOperation, startDeadline());
    const recoveringRequest = Boolean(pendingRequest);
    const request = pendingRequest
      ? { ...pendingRequest, generation: undoGenerationRef.current, scope: undoScope }
      : {
        generation: undoGenerationRef.current,
        scope: undoScope,
        actionId: crypto.randomUUID(),
        targetActionId: target,
      };
    undoRequestsRef.current.set(sessionId, request);
    undoPendingRef.current.add(sessionId);
    setUndoPendingSessions(new Set(undoPendingRef.current));
    const isCurrent = () => activeSessionRef.current === sessionId
      && undoScopeRef.current === request.scope
      && undoGenerationRef.current === request.generation
      && undoRequestsRef.current.get(sessionId) === request
      && operation.isCurrent()
      && (recoveringRequest || (
        lastTurnRef.current?.sessionId === sessionId
        && lastTurnRef.current.actionId === target
      ));
    const stateKey = getGetGameSessionStateQueryKey(sessionId);
    let retainRequest = false;
    void undoGameTurn(sessionId, { action_id: request.actionId, target_action_id: target }, { signal: operation.signal })
      .then(async (result) => {
        if (!isCurrent() || operation.deadlineExpired()) return;
        let snapshot: {
          state: GameState;
          history: CampaignDetail['history'] | null;
          combat_history: CampaignDetail['combat_history'] | null;
        };
        const readRevision = nextRevision();
        try {
          snapshot = await reconcileState(queryClient, stateKey, operation, (signal) =>
            campaignId
              ? getCampaign(campaignId, { signal })
              : getGameSessionState(sessionId, { signal }).then((state) => ({
                state, history: null, combat_history: null,
              })),
          );
        } catch {
          if (!isCurrent()) return;
          retainRequest = true;
          void queryClient.invalidateQueries({ queryKey: stateKey });
          setNotice({
            tone: 'warning',
            title: 'Geri alma kaydı güncel durumla uzlaştırılamadı',
            detail: 'Aynı geri alma isteği korunuyor; güncel durum doğrulanana kadar yeni hamle gönderilemez.',
          });
          return;
        }
        if (!isCurrent()) return;
        if (!applyGameState(queryClient, sessionId, snapshot.state, { revision: readRevision, isCurrent })) throw new ReconciliationError();
        if (snapshot.history) {
          setEntries(historyToEntries(snapshot.history, { opening: snapshot.state.scene?.opening }));
        }
        if (snapshot.combat_history) setCombatEntries(mergeCombatHistory(snapshot.combat_history));
        // Undo invalidates an open quote even when the same vendor remains here.
        setPanelEpoch((epoch) => epoch + 1);
        if (lastTurnRef.current?.sessionId === sessionId && lastTurnRef.current.actionId === target) setLastTurn(null);
        // One step only (the engine's rule): until a new turn lands the bar says why there is no second undo.
        setUndoneJustNow(true);
        setNotice({ tone: 'success', title: 'Son tur geri alındı', detail: 'Dünya o turdan önceki hâline döndü.' });
        void queryClient.invalidateQueries({ queryKey: getGetCampaignsQueryKey() });
      })
      .catch(async (error) => {
        if (!isCurrent()) return;
        const status = statusCode(error);
        const definitiveRejection = error instanceof ApiError && status !== undefined && status >= 400 && status < 500;
        if (definitiveRejection) {
          if (undoRequestsRef.current.get(sessionId) === request) undoRequestsRef.current.delete(sessionId);
          setNotice({ tone: 'error', title: 'Geri alınamadı', detail: friendlyError(error, 'Bu tur artık geri alınamıyor.') });
          return;
        }
        retainRequest = true;
        setNotice({
          tone: 'warning',
          title: 'Geri alma sonucu belirsiz',
          detail: 'Sunucu durumu yeniden okunuyor. Sonuç doğrulanana kadar yeni hamle gönderilemez.',
        });
        try {
          const statusReadUpdateCount = queryClient.getQueryState(stateKey)?.dataUpdateCount ?? 0;
          const readRevision = nextRevision();
          const canonicalState = await getGameSessionState(sessionId, { signal: operation.signal });
          if (!isCurrent()) return;
          if ((queryClient.getQueryState(stateKey)?.dataUpdateCount ?? 0) !== statusReadUpdateCount) {
            void queryClient.invalidateQueries({ queryKey: stateKey });
            setNotice({
              tone: 'warning',
              title: 'Geri alma sonucu doğrulanamadı',
              detail: 'Durum sorgusu sırasında daha yeni bilgi geldi. Aynı geri alma isteğini yeniden deneyin.',
            });
            return;
          }
          applyGameState(queryClient, sessionId, canonicalState, { revision: readRevision, isCurrent });
        } catch {
          if (!isCurrent()) return;
          void queryClient.invalidateQueries({ queryKey: stateKey });
          setNotice({
            tone: 'warning',
            title: 'Geri alma sonucu doğrulanamadı',
            detail: 'Aynı geri alma isteğini yeniden deneyin; yeni hamle gönderilemez.',
          });
        }
      })
      .finally(() => {
        if (!retainRequest && undoRequestsRef.current.get(sessionId) === request) {
          undoRequestsRef.current.delete(sessionId);
        }
        undoPendingRef.current.delete(sessionId);
        setUndoPendingSessions(new Set(undoPendingRef.current));
        operation.close();
      });
  };
  return { undoLastTurn, undoBusy, undoPendingRef, undoRequestsRef, visibleLastTurn };
}
