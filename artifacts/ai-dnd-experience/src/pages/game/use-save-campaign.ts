import { useRef } from 'react';
import { useQueryClient } from '@tanstack/react-query';
import { getGetCampaignsQueryKey, useSaveCampaign } from '@workspace/api-client-react';
import type { Notice } from '@/components/notice-banner';
import { friendlyError } from '@/pages/game/shell-parts';

/**
 * The Save button: one save at a time, a notice for the result, and the campaign list refreshed after a good save. An
 * answer that comes after another campaign was opened (or none is open) says nothing there.
 */
export function useSaveCampaignAction({ campaignId, setNotice }: {
  campaignId: string;
  setNotice: (notice: Notice) => void;
}) {
  const queryClient = useQueryClient();
  const saveCampaign = useSaveCampaign();
  const openCampaign = useRef(campaignId);
  openCampaign.current = campaignId;
  const handleSave = () => {
    if (!campaignId || saveCampaign.isPending) return;
    const say = (notice: Notice) => { if (openCampaign.current === campaignId) setNotice(notice); };
    saveCampaign.mutate({ campaignId }, {
      onSuccess: () => {
        say({ tone: 'success', title: 'Macera kaydedildi', detail: 'Yolculuğunun izleri güvenle saklandı.' });
        void queryClient.invalidateQueries({ queryKey: getGetCampaignsQueryKey() });
      },
      onError: (error) => say({ tone: 'error', title: 'Kayıt tamamlanamadı', detail: friendlyError(error, 'Macera güvenli biçimde kaydedilemedi.') }),
    });
  };
  return { handleSave, saving: saveCampaign.isPending };
}
