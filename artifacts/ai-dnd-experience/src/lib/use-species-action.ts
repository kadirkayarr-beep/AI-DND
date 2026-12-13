import { useEffect, useRef, useState } from 'react';
import { useQueryClient } from '@tanstack/react-query';
import {
  getGetGameSessionStateQueryKey,
  resolveSpeciesTraitAction,
  getGameSessionState,
  getGameActionStatus,
  abandonGameAction,
  getUnresolvedGameAction,
} from '@workspace/api-client-react';
import type { SpeciesTraitActionInput, SpeciesTraitCommandResult } from '@workspace/api-client-react';
import { currentAccountOwner } from '@/lib/account-session';
import { askServer, unresolvedActionMessage } from '@/lib/action-recovery';
import { stableTurnActionId, clearPendingTurnAction, reconcileState, useActionLifetime, RETRY_MESSAGE } from '@/lib/action-reconciliation';
import { applyGameState, nextRevision } from '@/lib/game-state-gate';
import { readPending, speciesActionChanged } from '@/lib/pending-action';

/**
 * The one way a species action goes out: the species card (Dünya, Çatışma) and the Hit Dice on Karakter both use it. The
 * action is stored before it is sent, and only the server's answer takes it off; a page opened later finds it here again.
 */
export function useSpeciesAction(sessionId: string, campaignId?: string) {
  const queryClient = useQueryClient();
  const lifetime = useActionLifetime(sessionId);
  const busy = useRef(false);
  const pendingRequest = useRef<SpeciesTraitActionInput | null>(null);
  const [sending, setSending] = useState(false);
  const [feedback, setFeedback] = useState<SpeciesTraitCommandResult | null>(null);
  const [failure, setFailure] = useState<string | null>(null);
  const [storageUnavailable, setStorageUnavailable] = useState(false);
  const scope = `species:${campaignId || sessionId}`;
  const retryKey = `ai-dnd-turn-context:${scope}:retry`;
  const [retryInput, setRetryInput] = useState<SpeciesTraitActionInput | null>(() => {
    try { return JSON.parse(window.sessionStorage.getItem(retryKey) ?? 'null'); } catch { return null; }
  });
  // The stored action and this state always change together: say so to whoever the stored action blocks.
  useEffect(() => { speciesActionChanged(); }, [retryInput]);
  const send = (data: Omit<SpeciesTraitActionInput, 'action_id'> & { action_id?: string }) => {
    if (busy.current) return;
    // An unresolved play move in this campaign must be settled first; this path never overtakes it.
    if (readPending(currentAccountOwner() ?? 'local', campaignId || sessionId)) {
      setFailure('Önceki hamle henüz doğrulanamadı. Önce o hamleyi aynı kimlikle yeniden dene; tür yeteneği bundan sonra gönderilir.');
      return;
    }
    const operation = lifetime.begin();
    if (!operation) return;
    const request = pendingRequest.current ?? { ...data, action_id: data.action_id ?? stableTurnActionId(scope, JSON.stringify(data)) };
    pendingRequest.current = request;
    try { window.sessionStorage.setItem(retryKey, JSON.stringify(request)); }
    catch { setStorageUnavailable(true); }
    setRetryInput(request);
    busy.current = true;
    setSending(true);
    setFeedback(null);
    setFailure(null);
    let receiptReceived = false;
    void resolveSpeciesTraitAction(sessionId, request, { signal: operation.signal }).then(async result => {
      if (!operation.isCurrent()) return;
      receiptReceived = true;
      const stateKey = getGetGameSessionStateQueryKey(sessionId);
      const readRevision = nextRevision();
      const fresh = await reconcileState(queryClient, stateKey, operation, signal => getGameSessionState(sessionId, { signal }));
      if (!operation.isCurrent()) return;
      applyGameState(queryClient, sessionId, fresh, { revision: readRevision, isCurrent: operation.isCurrent });
      clearPendingTurnAction(scope, request.action_id!);
      try { window.sessionStorage.removeItem(retryKey); } catch { /* storage may be unavailable */ }
      pendingRequest.current = null;
      setRetryInput(null);
      setFeedback({ ...result, state: fresh });
    }).catch((error: unknown) => {
      if (!operation.isCurrent()) return;
      const status = error && typeof error === 'object' ? (error as { status?: number }).status : undefined;
      if (!receiptReceived && status !== undefined && [400, 409, 422].includes(status)) {
        clearPendingTurnAction(scope, request.action_id!);
        try { window.sessionStorage.removeItem(retryKey); } catch { /* no persisted retry */ }
        pendingRequest.current = null;
        setRetryInput(null);
        // Refused: the screen offered something the server does not (a state read before the window closed), so it is read again.
        void queryClient.invalidateQueries({ queryKey: getGetGameSessionStateQueryKey(sessionId) });
        setFailure(unresolvedActionMessage(error) ?? 'Bu seçim uygulanmadı. Durumunu kontrol edip başka bir seçim yapabilirsin.');
      } else {
        setFailure(RETRY_MESSAGE);
      }
    }).finally(() => {
      busy.current = false;
      if (operation.isCurrent()) setSending(false);
      operation.close();
    });
  };
  // A stuck stored action (404/500/network left the retry key behind) is settled by the server's stored receipt or durable
  // refusal only: applied -> reconcile state and clear; not_applied -> clear; anything else keeps the identity.
  const settleWithServer = async (mode: 'check' | 'abandon', actionId: string) => {
    if (busy.current) return;
    const operation = lifetime.begin();
    if (!operation) return;
    busy.current = true;
    setSending(true);
    setFailure(null);
    try {
      const verdict = await askServer(
        { status: getGameActionStatus, abandon: abandonGameAction, unresolved: getUnresolvedGameAction }, mode, sessionId, actionId,
      );
      if (!operation.isCurrent()) return;
      if (verdict.kind === 'unresolved') {
        setFailure(verdict.processing
          ? 'Sunucu bu işlemi hâlâ işliyor; biraz sonra yeniden kontrol et. İşlem kimliği korunuyor.'
          : 'Sunucuda bu işlem için henüz sonuç yok; bu, işlemin hiç uygulanmayacağı anlamına gelmez. Yeniden deneyebilir ya da vazgeçebilirsin.');
        return;
      }
      if (verdict.kind === 'applied') {
        const stateKey = getGetGameSessionStateQueryKey(sessionId);
        const readRevision = nextRevision();
        const fresh = await reconcileState(queryClient, stateKey, operation, signal => getGameSessionState(sessionId, { signal }));
        if (!operation.isCurrent()) return;
        applyGameState(queryClient, sessionId, fresh, { revision: readRevision, isCurrent: operation.isCurrent });
        setFailure('Sunucu bu işlemin uygulandığını doğruladı; durum güncellendi.');
      } else {
        setFailure('Sunucu bu işlemin hiç uygulanmadığını ve sonradan da uygulanamayacağını doğruladı. Başka bir seçim yapabilirsin.');
      }
      clearPendingTurnAction(scope, actionId);
      try { window.sessionStorage.removeItem(retryKey); } catch { /* no persisted retry */ }
      pendingRequest.current = null;
      setRetryInput(null);
    } catch (error) {
      if (operation.isCurrent()) setFailure(error instanceof Error && error.message === RETRY_MESSAGE ? RETRY_MESSAGE : 'Sunucudan yanıt alınamadı; bu bir iptal kanıtı değildir, işlem kimliği korunuyor.');
    } finally {
      busy.current = false;
      if (operation.isCurrent()) setSending(false);
      operation.close();
    }
  };

  return { sending, retryInput, feedback, failure, storageUnavailable, send, settleWithServer };
}

export type SpeciesAction = ReturnType<typeof useSpeciesAction>;
