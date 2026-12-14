import { useRef } from 'react';
import { KitapDugme } from '@/components/kitap/kontroller';
import type { SpeciesAction } from '@/lib/use-species-action';

/**
 * A species action that has no result to show: on its way, refused, or stuck with its three ways out. The species card and
 * the Hit Dice on Karakter draw the same lines.
 */
export function SpeciesActionStatus({ action, sendingText, showFailure = true }: {
  action: SpeciesAction;
  /** The line while the server works; absent when the page already says it. */
  sendingText?: string;
  /** False when the failure belongs to a moment that has passed. */
  showFailure?: boolean;
}) {
  const { sending, retryInput, failure, storageUnavailable, send, settleWithServer } = action;
  const actionId = retryInput?.action_id;
  // A first send is stored too, but it is not stuck: its ways out come when it ended without an answer, and then they stay.
  const stuck = useRef(false);
  if (!retryInput) stuck.current = false;
  else if (!sending) stuck.current = true;
  return (
    <>
      {sending && sendingText && <p className="species-trait-feedback" role="status">{sendingText}</p>}
      {failure && showFailure && <p className="species-trait-feedback species-trait-feedback-error" data-testid="species-action-failure" role="alert">{failure}</p>}
      {storageUnavailable && <p role="status">Tarayıcı kaydı kullanılamıyor. Aynı işlem kimliği yalnız bu ekran açıkken korunur. Sonuç doğrulanana kadar sayfayı yenileme veya paneli kapatma; yeniden açılışta güvenli tekrar garanti edilemez.</p>}
      {retryInput && stuck.current && (
        <div className="species-action-recovery">
          <KitapDugme disabled={sending} onClick={() => send(retryInput)} data-testid="species-action-retry">Kaydedilen işlemi yeniden dene</KitapDugme>
          {actionId && <KitapDugme disabled={sending} onClick={() => void settleWithServer('check', actionId)} data-testid="species-action-check">Durumu sunucudan kontrol et</KitapDugme>}
          {actionId && <KitapDugme disabled={sending} onClick={() => void settleWithServer('abandon', actionId)} data-testid="species-action-abandon">Bu işlemden vazgeç (sunucu doğrular)</KitapDugme>}
        </div>
      )}
    </>
  );
}
