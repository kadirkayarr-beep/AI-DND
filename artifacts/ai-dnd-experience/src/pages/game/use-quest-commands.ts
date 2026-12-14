import { useEffect, useRef, useState } from 'react';
import { useIsMutating, useQueryClient } from '@tanstack/react-query';
import { getGetCampaignsQueryKey, useAcceptGameQuest, useCancelGameQuest } from '@workspace/api-client-react';
import { currentAccountOwner } from '@/lib/account-session';
import { unresolvedActionMessage } from '@/lib/action-recovery';
import { applyGameState, nextRevision } from '@/lib/game-state-gate';
import { unresolvedElsewhere } from '@/lib/pending-action';
import { LOCAL_OWNER } from '@/pages/game/shell-parts';

export const QUEST_COMMAND_FAILED = 'Görev işlemi kaydedilemedi. Lütfen yeniden dene.';

/**
 * The two quest commands: the Karakter page accepts an offer, the Günlük page declines or cancels. Each page has its own
 * hook, so the commands share one lock per session (the mutation key), and a command that fails after its page was
 * left hands its message to `onLateFailure` (null: a new command was given, the old message is done).
 */
export function useQuestCommands(sessionId: string, campaignId?: string, onLateFailure?: (message: string | null) => void) {
  const queryClient = useQueryClient();
  const [notice, setNotice] = useState<string | null>(null);
  const mutationKey = ['quest-command', sessionId];
  const pending = useIsMutating({ mutationKey }) > 0;
  const onPage = useRef(false);
  useEffect(() => { onPage.current = true; return () => { onPage.current = false; }; }, []);
  const onError = (error: unknown) => {
    const blocked = unresolvedActionMessage(error);
    if (!onPage.current) onLateFailure?.(blocked ?? QUEST_COMMAND_FAILED);
    else if (blocked) setNotice(blocked);
  };
  // Quest commands change the world too: they wait behind an unresolved play move or species action of this campaign.
  const questBlocked = () => {
    // A second press in the same moment, before the buttons are redrawn closed.
    if (queryClient.isMutating({ mutationKey })) return true;
    onLateFailure?.(null);
    const reason = unresolvedElsewhere(currentAccountOwner() ?? LOCAL_OWNER, campaignId || sessionId);
    setNotice(reason ? 'Önceki işlem henüz doğrulanamadı. Önce onun sonucunu doğrula; görev komutu bundan sonra gönderilir.' : null);
    return Boolean(reason);
  };
  const acceptQuest = useAcceptGameQuest({
    mutation: {
      mutationKey,
      // A reply is only as new as the moment its command was issued: a later turn or read must not be overwritten by it.
      onMutate: () => ({ issued: nextRevision() }),
      onSuccess: (result, _variables, context) => {
        applyGameState(queryClient, sessionId, result.state, { revision: context?.issued });
        setNotice(result.outcome ? 'Görev kabul edildi.' : 'Görev durumu değişmedi.');
        void queryClient.invalidateQueries({ queryKey: getGetCampaignsQueryKey() });
      },
      onError,
    },
  });
  const cancelQuest = useCancelGameQuest({
    mutation: {
      mutationKey,
      // A reply is only as new as the moment its command was issued: a later turn or read must not be overwritten by it.
      onMutate: () => ({ issued: nextRevision() }),
      onSuccess: (result, _variables, context) => {
        applyGameState(queryClient, sessionId, result.state, { revision: context?.issued });
        setNotice(result.outcome ? 'Görev iptal edildi.' : 'Görev durumu değişmedi.');
        void queryClient.invalidateQueries({ queryKey: getGetCampaignsQueryKey() });
      },
      onError,
    },
  });
  return {
    accept: (questId: string) => { if (!questBlocked()) acceptQuest.mutate({ sessionId, questId }); },
    cancel: (questId: string) => { if (!questBlocked()) cancelQuest.mutate({ sessionId, questId }); },
    pending,
    hasError: (acceptQuest.isError && !unresolvedActionMessage(acceptQuest.error)) || (cancelQuest.isError && !unresolvedActionMessage(cancelQuest.error)),
    notice,
  };
}
