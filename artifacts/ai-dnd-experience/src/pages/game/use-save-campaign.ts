import { useQueryClient } from '@tanstack/react-query';
import { getGetCampaignsQueryKey, useSaveCampaign } from '@workspace/api-client-react';
import type { Notice } from '@/components/notice-banner';
import { friendlyError } from '@/pages/game/shell-parts';

/** The Save button: one save at a time, a notice for the result, and the campaign list refreshed after a good save. */
export function useSaveCampaignAction({ campaignId, setNotice }: {
  campaignId: string;
  setNotice: (notice: Notice | null) => void;
}) {
  const queryClient = useQueryClient();
  const saveCampaign = useSaveCampaign();
  const handleSave = () => {
    if (!campaignId || saveCampaign.isPending) return;
    saveCampaign.mutate({ campaignId }, {
      onSuccess: () => {
        setNotice({ tone: 'success', title: 'Macera kaydedildi', detail: 'Yolculuğunun izleri güvenle saklandı.' });
        void queryClient.invalidateQueries({ queryKey: getGetCampaignsQueryKey() });
      },
      onError: (error) => setNotice({ tone: 'error', title: 'Kayıt tamamlanamadı', detail: friendlyError(error, 'Macera güvenli biçimde kaydedilemedi.') }),
    });
  };
  return { handleSave, saving: saveCampaign.isPending };
}
