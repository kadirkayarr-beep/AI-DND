import { useRef } from 'react';
import { useQueryClient } from '@tanstack/react-query';
import { getGetCampaignsQueryKey, useSaveCampaign } from '@workspace/api-client-react';
import type { Notice } from '@/components/notice-banner';
import { friendlyError } from '@/pages/game/shell-parts';

/**
 * The Save button: one save at a time, a notice for the result, and the campaign list refreshed after a good save. An
 * answer that comes after another campaign was opened (or none is open) does not read as that campaign's own: a success
 * is silent, a failure goes to `onLateFailure`, so it is never lost.
 */
export function useSaveCampaignAction({ campaignId, setNotice, onLateFailure }: {
  campaignId: string;
  setNotice: (notice: Notice) => void;
  onLateFailure: (notice: Notice) => void;
}) {
  const queryClient = useQueryClient();
  const saveCampaign = useSaveCampaign();
  const openCampaign = useRef(campaignId);
  openCampaign.current = campaignId;
  const handleSave = () => {
    if (!campaignId || saveCampaign.isPending) return;
    const stillOpen = () => openCampaign.current === campaignId;
    saveCampaign.mutate({ campaignId }, {
      onSuccess: () => {
        if (stillOpen()) setNotice({ tone: 'success', title: 'Macera kaydedildi', detail: 'Yolculuğunun izleri güvenle saklandı.' });
        void queryClient.invalidateQueries({ queryKey: getGetCampaignsQueryKey() });
      },
      onError: (error) => {
        const detail = friendlyError(error, 'Macera güvenli biçimde kaydedilemedi.');
        if (stillOpen()) setNotice({ tone: 'error', title: 'Kayıt tamamlanamadı', detail });
        else onLateFailure({ tone: 'error', title: 'Önceki maceranın kaydı tamamlanamadı', detail });
      },
    });
  };
  return { handleSave, saving: saveCampaign.isPending };
}
