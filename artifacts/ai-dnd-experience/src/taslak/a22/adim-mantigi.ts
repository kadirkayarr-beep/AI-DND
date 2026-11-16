// A2.2 draft A: what the step shows for one scenario and the current picks. Pure functions, no engine rules beyond
// what the brief states; the real step keeps the engine as the judge.
import {
  BECERILER, DOVUS_TARZLARI, RUHBAN_SOZLERI, YETENEKLER,
  type Buyu, type Secimler, type Senaryo, type YetenekKodu,
} from './ornek-veri';

export interface Secenek {
  id: string;
  ad: string;
  aciklama?: string;
  islemiyor?: boolean;
  /** Owned already and locked: "Geçmişten", "Türden", "Sınıftan". */
  kilit?: string;
  /** Visible but not selectable, with the reason written on the card. */
  cakisma?: string;
}

export interface Blok {
  id: string;
  baslik: string;
  not?: string;
  tur: 'coklu' | 'tek';
  sayi: number;
  secenekler: Secenek[];
  /** Which catalog the list comes from (loading and error states). */
  liste: 'beceri' | 'buyu' | 'sinif';
  /** Short name for the footer line: "Eksik: Uzmanlık 1/2". */
  kisaAd: string;
  /** Inline message while incomplete; {n} is the current count. */
  eksikMetni: string;
}

export type Parca =
  | { tur: 'blok'; blok: Blok }
  | { tur: 'asi' }
  | { tur: 'satir'; metin: string };

export interface Bolum { seviye: number | null; parcalar: Parca[] }

const sec = (s: Secimler, id: string) => s[id] ?? [];

export function sahipOlunanlar(senaryo: Senaryo, s: Secimler): string[] {
  const hepsi = new Set([...senaryo.gecmisBecerileri, ...sec(s, 'sinif'), ...sec(s, 'tur')]);
  return BECERILER.filter((b) => hepsi.has(b));
}

const buyuSecenekleri = (liste: ReadonlyArray<Buyu>): Secenek[] =>
  liste.map((b) => ({ id: b.ad, ad: b.ad, aciklama: b.aciklama, islemiyor: b.islemiyor }));

/** Paladin prepared spells: a spell picked at another level is shown faded with that level named. */
function seviyeBuyuSecenekleri(liste: ReadonlyArray<Buyu>, seviye: number, enYuksek: number, s: Secimler): Secenek[] {
  return buyuSecenekleri(liste).map((b) => {
    for (let l = 1; l <= enYuksek; l += 1) {
      if (l !== seviye && sec(s, `buyu-${l}`).includes(b.id)) return { ...b, cakisma: `${l}. seviyede zaten seçtin` };
    }
    return b;
  });
}

export function bolumleriKur(senaryo: Senaryo, s: Secimler): Bolum[] {
  const ilk: Parca[] = [];
  const sinifSecimi = sec(s, 'sinif');
  const turSecimi = sec(s, 'tur');

  ilk.push({ tur: 'blok', blok: {
    id: 'sinif', baslik: 'Sınıf Becerileri', tur: 'coklu', sayi: senaryo.sinifBecerileri.sayi, liste: 'beceri',
    not: 'Geçmişinden gelen beceriler zaten sende; onlar kilitli görünür.',
    kisaAd: 'Sınıf Becerileri', eksikMetni: `Sınıfın için ${senaryo.sinifBecerileri.sayi} beceri seçmelisin ({n}/${senaryo.sinifBecerileri.sayi}).`,
    secenekler: senaryo.sinifBecerileri.liste.map((ad) => ({
      id: ad, ad,
      kilit: senaryo.gecmisBecerileri.includes(ad) ? 'Geçmişten' : turSecimi.includes(ad) ? 'Türden' : undefined,
    })),
  } });

  if (senaryo.turBeceriSayisi > 0) {
    const m = senaryo.turBeceriSayisi;
    ilk.push({ tur: 'blok', blok: {
      id: 'tur', baslik: 'Tür Becerileri', tur: 'coklu', sayi: m, liste: 'beceri',
      not: `${senaryo.tur} olarak bütün becerilerden ${m} tanesini ek olarak seçersin.`,
      kisaAd: 'Tür Becerileri', eksikMetni: `${senaryo.tur} için ${m} ek beceri seçmelisin ({n}/${m}).`,
      secenekler: BECERILER.map((ad) => ({
        id: ad, ad,
        kilit: senaryo.gecmisBecerileri.includes(ad) ? 'Geçmişten' : sinifSecimi.includes(ad) ? 'Sınıftan' : undefined,
      })),
    } });
  }

  if (senaryo.uzmanlikSayisi > 0) {
    const k = senaryo.uzmanlikSayisi;
    ilk.push({ tur: 'blok', blok: {
      id: 'uzmanlik', baslik: 'Uzmanlık', tur: 'coklu', sayi: k, liste: 'beceri',
      not: 'Yalnız usta olduğun becerilerden seç; bu becerilerde ustalık bonusun iki katına çıkar.',
      kisaAd: 'Uzmanlık', eksikMetni: `Uzmanlık için ${k} beceri seçmelisin ({n}/${k}).`,
      secenekler: sahipOlunanlar(senaryo, s).map((ad) => ({ id: ad, ad })),
    } });
  }

  if (senaryo.buyuSozleri) {
    const n = senaryo.buyuSozleri.sayi;
    ilk.push({ tur: 'blok', blok: {
      id: 'sozler', baslik: 'Büyü Sözleri', tur: 'coklu', sayi: n, liste: 'buyu',
      not: 'Yuva harcamadan, istediğin kadar söyleyebileceğin küçük büyüler.',
      kisaAd: 'Büyü Sözleri', eksikMetni: `${n} büyü sözü seçmelisin ({n}/${n}).`,
      secenekler: buyuSecenekleri(senaryo.buyuSozleri.liste),
    } });
  }

  if (senaryo.buyuler) {
    const b = senaryo.buyuler;
    ilk.push({ tur: 'blok', blok: {
      id: 'buyu-1', baslik: b.baslik, not: b.not, tur: 'coklu', sayi: b.sayi, liste: 'buyu',
      kisaAd: '1. seviye büyüler', eksikMetni: `${b.sayi} büyü seçmelisin ({n}/${b.sayi}).`,
      secenekler: senaryo.ustSeviye ? seviyeBuyuSecenekleri(b.liste, 1, senaryo.seviye, s) : buyuSecenekleri(b.liste),
    } });
  }

  if (senaryo.buyusuzSatir) ilk.push({ tur: 'satir', metin: senaryo.buyusuzSatir });

  if (!senaryo.ustSeviye || !senaryo.buyuler) return [{ seviye: null, parcalar: ilk }];

  const liste = senaryo.buyuler.liste;
  const seviyeBuyusu = (l: number): Parca => ({ tur: 'blok', blok: {
    id: `buyu-${l}`, baslik: 'Ek Hazırlanan Büyü', tur: 'tek', sayi: 1, liste: 'buyu',
    kisaAd: `${l}. seviye büyü`, eksikMetni: 'Bu seviye için bir büyü seçmelisin ({n}/1).',
    secenekler: seviyeBuyuSecenekleri(liste, l, senaryo.seviye, s),
  } });

  const bolumler: Bolum[] = [{ seviye: 1, parcalar: ilk }];
  const ikinci: Parca[] = [seviyeBuyusu(2), { tur: 'blok', blok: {
    id: 'stil', baslik: 'Dövüş Tarzı', tur: 'tek', sayi: 1, liste: 'sinif',
    not: 'Şövalyenin savaş alanındaki duruşu. Yalnız birini seçersin.',
    kisaAd: 'Dövüş Tarzı', eksikMetni: 'Bir dövüş tarzı seçmelisin ({n}/1).',
    secenekler: DOVUS_TARZLARI.map((d) => ({ id: d.id, ad: d.ad, aciklama: d.aciklama })),
  } }];
  if (sec(s, 'stil')[0] === 'kutsanmis') {
    ikinci.push({ tur: 'blok', blok: {
      id: 'ruhban', baslik: 'Ruhban Büyü Sözleri', tur: 'coklu', sayi: 2, liste: 'buyu',
      not: 'Kutsanmış Savaşçı olarak iki farklı Ruhban büyü sözü öğrenirsin.',
      kisaAd: 'Ruhban büyü sözleri', eksikMetni: 'İki farklı Ruhban büyü sözü seçmelisin ({n}/2).',
      secenekler: buyuSecenekleri(RUHBAN_SOZLERI),
    } });
  }
  bolumler.push({ seviye: 2, parcalar: ikinci });
  if (senaryo.seviye >= 3) bolumler.push({ seviye: 3, parcalar: [seviyeBuyusu(3), { tur: 'blok', blok: {
    id: 'altsinif', baslik: 'Alt Sınıf', tur: 'tek', sayi: 1, liste: 'sinif',
    not: 'Şövalyenin ettiği yemin. Bu sürümde tek yemin açık.',
    kisaAd: 'Alt Sınıf', eksikMetni: 'Bir alt sınıf seçmelisin ({n}/1).',
    secenekler: [{ id: 'adanmislik', ad: 'Adanmışlık Yemini', aciklama: 'Dürüstlüğe, cesarete ve merhamete ant içersin.' }],
  } }] });
  if (senaryo.seviye >= 4) bolumler.push({ seviye: 4, parcalar: [seviyeBuyusu(4), { tur: 'asi' }] });
  if (senaryo.seviye >= 5) bolumler.push({ seviye: 5, parcalar: [seviyeBuyusu(5), { tur: 'satir', metin: '5. seviye bundan başka bir seçim istemez.' }] });
  return bolumler;
}

/** Ability Score Improvement: +2 to one ability, or +1 to two different ones; nothing above 20. */
export function asiDurumu(senaryo: Senaryo, s: Secimler) {
  const kip = (sec(s, 'asi-kip')[0] ?? 'bir') as 'bir' | 'iki';
  const artis = kip === 'bir' ? 2 : 1;
  const gereken = kip === 'bir' ? 1 : 2;
  const secili = sec(s, 'asi') as YetenekKodu[];
  const ad = (k: YetenekKodu) => YETENEKLER.find((y) => y.kod === k)?.ad ?? k;
  const tam = secili.length === gereken;
  const cumle = !tam ? null : kip === 'bir'
    ? `${ad(secili[0])} +2 artışını onaylıyorum.`
    : `${ad(secili[0])} +1 ve ${ad(secili[1])} +1 artışlarını onaylıyorum.`;
  const onay = sec(s, 'asi-onay').includes('evet');
  return { kip, artis, gereken, secili, cumle, onay, bitti: tam && onay, puan: (k: YetenekKodu) => senaryo.yetenekler[k] };
}

/** Picks that no longer make sense are dropped (expertise without proficiency, prayers without Blessed Warrior). */
export function temizle(senaryo: Senaryo, s: Secimler): Secimler {
  const yeni = { ...s };
  const sahip = new Set(sahipOlunanlar(senaryo, yeni));
  if (yeni.uzmanlik) yeni.uzmanlik = yeni.uzmanlik.filter((b) => sahip.has(b));
  if (yeni.ruhban && sec(yeni, 'stil')[0] !== 'kutsanmis') delete yeni.ruhban;
  return yeni;
}

export interface Eksik { id: string; metin: string }

/** Every incomplete block, in page order; the footer names the first. */
export function eksikler(bolumler: Bolum[], senaryo: Senaryo, s: Secimler, yuklenemedi: (b: Blok) => boolean): Eksik[] {
  const sonuc: Eksik[] = [];
  for (const bolum of bolumler) {
    for (const p of bolum.parcalar) {
      if (p.tur === 'blok') {
        const n = sec(s, p.blok.id).length;
        if (yuklenemedi(p.blok)) sonuc.push({ id: p.blok.id, metin: `${p.blok.kisaAd} (liste yüklenemedi)` });
        else if (n !== p.blok.sayi) sonuc.push({ id: p.blok.id, metin: `${p.blok.kisaAd} ${n}/${p.blok.sayi}` });
      } else if (p.tur === 'asi') {
        const a = asiDurumu(senaryo, s);
        if (a.secili.length !== a.gereken) sonuc.push({ id: 'asi', metin: `Yetenek Puanı Artışı ${a.secili.length}/${a.gereken}` });
        else if (!a.onay) sonuc.push({ id: 'asi', metin: 'Yetenek Puanı Artışı onayı' });
      }
    }
  }
  return sonuc;
}
