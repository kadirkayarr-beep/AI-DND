/*
 * A2.5: dictation with the browser's own Web Speech API. It starts only when the player presses the microphone, listens
 * in Turkish, and adds final results only. No other service, no extra package. Without the API there is no button.
 */
import { useEffect, useRef, useState } from 'react';

interface Tanima {
  lang: string;
  continuous: boolean;
  interimResults: boolean;
  onresult: ((olay: { resultIndex: number; results: ArrayLike<ArrayLike<{ transcript: string }> & { isFinal: boolean }> }) => void) | null;
  onerror: ((olay: { error: string }) => void) | null;
  onend: (() => void) | null;
  start(): void;
  stop(): void;
  abort(): void;
}
type TanimaSinifi = new () => Tanima;

function tanimaSinifi(pencere: unknown): TanimaSinifi | null {
  const w = pencere as { SpeechRecognition?: TanimaSinifi; webkitSpeechRecognition?: TanimaSinifi } | undefined;
  return w?.SpeechRecognition ?? w?.webkitSpeechRecognition ?? null;
}

function dikteBaslat(Sinif: TanimaSinifi, { ekle, hata, bitti }: { ekle: (metin: string) => void; hata: (metin: string) => void; bitti: () => void }): Tanima {
  const t = new Sinif();
  t.lang = 'tr-TR';
  t.continuous = true;
  t.interimResults = false;
  t.onresult = (olay) => {
    for (let i = olay.resultIndex; i < olay.results.length; i += 1) {
      const sonuc = olay.results[i];
      const metin = sonuc.isFinal ? sonuc[0]?.transcript.trim() : '';
      if (metin) ekle(metin);
    }
  };
  t.onerror = (olay) => hata(olay.error === 'not-allowed' || olay.error === 'service-not-allowed' ? 'Mikrofon izni verilmedi.' : 'Ses alınamadı.');
  t.onend = bitti;
  t.start();
  return t;
}

/** `kapali`: the writing field is unavailable (a turn is sending, or death closed it). Listening stops and cannot start. */
export function useDikte(ekle: (metin: string) => void, kapali = false): { destek: boolean; dinliyor: boolean; degistir: (acik: boolean) => void; hata: string | null } {
  const [destek] = useState(() => tanimaSinifi(typeof window === 'undefined' ? undefined : window) !== null);
  const [dinliyor, setDinliyor] = useState(false);
  const [hata, setHata] = useState<string | null>(null);
  const tanima = useRef<Tanima | null>(null);
  const ekleRef = useRef(ekle);
  ekleRef.current = ekle;
  // Leaving the page stops listening.
  useEffect(() => () => {
    const t = tanima.current;
    tanima.current = null;
    t?.abort();
  }, []);
  const degistir = (acik: boolean) => {
    if (!acik) {
      const t = tanima.current;
      tanima.current = null;
      t?.stop();
      setDinliyor(false);
      return;
    }
    const Sinif = tanimaSinifi(window);
    if (!Sinif || tanima.current || kapali) return;
    setHata(null);
    try {
      const t: Tanima = dikteBaslat(Sinif, {
        ekle: (metin) => { if (tanima.current === t) ekleRef.current(metin); },
        // An error after the player stopped (or left) is not theirs to read.
        hata: (metin) => { if (tanima.current === t) setHata(metin); },
        bitti: () => { if (tanima.current === t) { tanima.current = null; setDinliyor(false); } },
      });
      tanima.current = t;
      setDinliyor(true);
    } catch {
      setHata('Ses alınamadı.');
    }
  };
  // A send that starts, or death closing the field, switches the microphone off: no words go into a draft nobody sees.
  useEffect(() => { if (kapali && tanima.current) degistir(false); }, [kapali]);
  return { destek, dinliyor, degistir, hata };
}
