/*
 * Book UI: the reader's book settings (kept in this browser only) and the story-hour theme mapping.
 * The two hooks are thin wrappers; the logic lives in the pure functions. Only what the book screen uses is exported;
 * tests reach the rest through a test-only re-export (tests/kitap-ayar.test.mjs), so knip sees no unused export.
 */
import { useEffect, useState } from 'react';
import type { ArayuzDegeri } from '@/components/kitap/arayuz-ayarlari';
import {
  EL_YAZISI_SECENEKLERI, GORUNUM_SECENEKLERI, SAYFA_DUZENI_SECENEKLERI, VARSAYILAN_EL, VARSAYILAN_GORUNUM, YAZI_BOYU_SECENEKLERI,
  type HikayeSaati, type KitapTemasi,
} from '@/lib/kitap-tema';

const KITAP_AYAR_ANAHTARI = 'unwritten-kitap-ayar-v1';

const VARSAYILAN_KITAP_AYARI: ArayuzDegeri = {
  gorunum: VARSAYILAN_GORUNUM, duzen: 'iki-sayfa', el: VARSAYILAN_EL, boy: 'normal', lambaKaranlikta: false, efektKapali: false,
};

function biri<T extends string>(v: unknown, secenekler: ReadonlyArray<{ deger: T }>, yedek: T): T {
  const bulunan = secenekler.find((s) => s.deger === v);
  return bulunan ? bulunan.deger : yedek;
}

const dogruYanlis = (v: unknown, yedek: boolean): boolean => (typeof v === 'boolean' ? v : yedek);

function tarayiciDeposu(): Storage | null {
  try {
    return typeof window === 'undefined' ? null : window.localStorage;
  } catch {
    return null;
  }
}

/** Each field falls back to its default on its own; bad JSON, a bad value or broken storage gives the default. */
function kitapAyariOku(depo: Pick<Storage, 'getItem'> | null = tarayiciDeposu()): ArayuzDegeri {
  const v = VARSAYILAN_KITAP_AYARI;
  try {
    const ham: unknown = JSON.parse(depo?.getItem(KITAP_AYAR_ANAHTARI) ?? 'null');
    if (ham === null || typeof ham !== 'object') return v;
    const o = ham as Record<string, unknown>;
    return {
      gorunum: biri(o.gorunum, GORUNUM_SECENEKLERI, v.gorunum),
      duzen: biri(o.duzen, SAYFA_DUZENI_SECENEKLERI, v.duzen),
      el: biri(o.el, EL_YAZISI_SECENEKLERI, v.el),
      boy: biri(o.boy, YAZI_BOYU_SECENEKLERI, v.boy),
      lambaKaranlikta: dogruYanlis(o.lambaKaranlikta, v.lambaKaranlikta),
      efektKapali: dogruYanlis(o.efektKapali, v.efektKapali),
    };
  } catch {
    return v;
  }
}

function kitapAyariYaz(deger: ArayuzDegeri, depo: Pick<Storage, 'setItem'> | null = tarayiciDeposu()): void {
  try {
    depo?.setItem(KITAP_AYAR_ANAHTARI, JSON.stringify(deger));
  } catch {
    /* private mode or full storage: the setting just does not persist */
  }
}

/**
 * Engine world.time_of_day -> book theme. Ruling: şafak = Gündüz (the plan left it open; cost of being wrong: one line).
 * Unknown or missing = gece.
 */
export function hikayeSaati(vakit: string | null | undefined): HikayeSaati {
  return vakit === 'dawn' || vakit === 'day' ? 'gunduz' : 'gece';
}

/** The old reading tokens (--unw) only know day and night; the book's night paper is light, so only karanlik is night. */
function unwTemasi(tema: KitapTemasi): 'day' | 'night' {
  return tema === 'karanlik' ? 'night' : 'day';
}

export function useKitapAyar(): [ArayuzDegeri, (d: ArayuzDegeri) => void] {
  const [ayar, ayarla] = useState<ArayuzDegeri>(() => kitapAyariOku());
  const yaz = (d: ArayuzDegeri) => { ayarla(d); kitapAyariYaz(d); };
  return [ayar, yaz];
}

export function kokNitelikleri(tema: KitapTemasi, ayar: ArayuzDegeri): Record<string, string> {
  return {
    'data-kitap-tema': tema,
    'data-kitap-el': ayar.el,
    'data-kitap-boy': ayar.boy,
    'data-kitap-efekt': ayar.efektKapali ? 'kapali' : 'acik',
    'data-unw-theme': unwTemasi(tema),
  };
}

/**
 * While the book is mounted the page root carries the book attributes; on unmount the old --unw theme returns.
 * The attributes are written after every render, not only when they change: the appearance provider writes its own
 * data-unw-theme on <html> whenever a reading setting (contrast, dyslexia font) changes, and the book must win again.
 */
export function useKitapKok(tema: KitapTemasi, ayar: ArayuzDegeri): void {
  useEffect(() => {
    const kok = document.documentElement;
    const onceki = kok.getAttribute('data-unw-theme');
    return () => {
      for (const ad of Object.keys(kokNitelikleri(tema, ayar))) if (ad !== 'data-unw-theme') kok.removeAttribute(ad);
      if (onceki === null) kok.removeAttribute('data-unw-theme');
      else kok.setAttribute('data-unw-theme', onceki);
    };
    // Mount and unmount only: the names never change, the values are written by the effect below.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  useEffect(() => {
    for (const [ad, deger] of Object.entries(kokNitelikleri(tema, ayar))) document.documentElement.setAttribute(ad, deger);
  });
}
