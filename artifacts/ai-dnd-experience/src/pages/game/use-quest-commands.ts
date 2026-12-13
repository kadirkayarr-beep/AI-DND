import { useState } from 'react';
import { useQueryClient } from '@tanstack/react-query';
import { getGetCampaignsQueryKey, useAcceptGameQuest, useCancelGameQuest } from '@workspace/api-client-react';
import { currentAccountOwner } from '@/lib/account-session';
import { unresolvedActionMessage } from '@/lib/action-recovery';
import { applyGameState, nextRevision } from '@/lib/game-state-gate';
import { unresolvedElsewhere } from '@/lib/pending-action';
import { LOCAL_OWNER } from '@/pages/game/shell-parts';

/** The two quest commands: the Karakter page accepts an offer, the Günlük page declines or cancels. */
export function useQuestCommands(sessionId: string, campaignId?: string) {
  const queryClient = useQueryClient();
  const [notice, setNotice] = useState<string | null>(null);
  // Quest commands change the world too: they wait behind an unresolved play move or species action of this campaign.
  const questBlocked = () => {
    const reason = unresolvedElsewhere(currentAccountOwner() ?? LOCAL_OWNER, campaignId || sessionId);
    setNotice(reason ? 'Önceki işlem henüz doğrulanamadı. Önce onun sonucunu doğrula; görev komutu bundan sonra gönderilir.' : null);
    return Boolean(reason);
  };
  const acceptQuest = useAcceptGameQuest({
    mutation: {
      // A reply is only as new as the moment its command was issued: a later turn or read must not be overwritten by it.
      onMutate: () => ({ issued: nextRevision() }),
      onSuccess: (result, _variables, context) => {
        applyGameState(queryClient, sessionId, result.state, { revision: context?.issued });
        setNotice(result.outcome ? 'Görev kabul edildi.' : 'Görev durumu değişmedi.');
        void queryClient.invalidateQueries({ queryKey: getGetCampaignsQueryKey() });
      },
      onError: (error) => { const blocked = unresolvedActionMessage(error); if (blocked) setNotice(blocked); },
    },
  });
  const cancelQuest = useCancelGameQuest({
    mutation: {
      // A reply is only as new as the moment its command was issued: a later turn or read must not be overwritten by it.
      onMutate: () => ({ issued: nextRevision() }),
      onSuccess: (result, _variables, context) => {
        applyGameState(queryClient, sessionId, result.state, { revision: context?.issued });
        setNotice(result.outcome ? 'Görev iptal edildi.' : 'Görev durumu değişmedi.');
        void queryClient.invalidateQueries({ queryKey: getGetCampaignsQueryKey() });
      },
      onError: (error) => { const blocked = unresolvedActionMessage(error); if (blocked) setNotice(blocked); },
    },
  });
  return {
    accept: (questId: string) => { if (!questBlocked()) acceptQuest.mutate({ sessionId, questId }); },
    cancel: (questId: string) => { if (!questBlocked()) cancelQuest.mutate({ sessionId, questId }); },
    pending: acceptQuest.isPending || cancelQuest.isPending,
    hasError: (acceptQuest.isError && !unresolvedActionMessage(acceptQuest.error)) || (cancelQuest.isError && !unresolvedActionMessage(cancelQuest.error)),
    notice,
  };
}
