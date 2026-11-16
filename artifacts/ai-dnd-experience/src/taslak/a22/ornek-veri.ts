// A2.2 draft A: mock data only. Nothing here comes from the engine; the real catalog replaces it when the chosen draft
// is wired up. Spell descriptions are written for the draft (V0_ISTEMI "MOCK DATA").

export type SenaryoKimligi = 'sovalye-1' | 'sovalye-5' | 'buyucu-1' | 'hirsiz-1' | 'barbar-1';
export type YetenekKodu = 'KUV' | 'ÇEV' | 'DAY' | 'ZEK' | 'BİL' | 'KAR';
export type Secimler = Record<string, string[]>;
export type OnSecim = 'bos' | 'dolu' | 'tamam';

export const YETENEKLER: ReadonlyArray<{ kod: YetenekKodu; ad: string }> = [
  { kod: 'KUV', ad: 'Kuvvet' },
  { kod: 'ÇEV', ad: 'Çeviklik' },
  { kod: 'DAY', ad: 'Dayanıklılık' },
  { kod: 'ZEK', ad: 'Zekâ' },
  { kod: 'BİL', ad: 'Bilgelik' },
  { kod: 'KAR', ad: 'Karizma' },
];

export const BECERILER = [
  'Akrobasi', 'Hayvan Terbiyesi', 'Arkana', 'Atletizm', 'Kandırma', 'Tarih', 'İçgörü', 'Gözdağı', 'Soruşturma',
  'Tıp', 'Doğa', 'Algı', 'Gösteri', 'İkna', 'Din', 'El Çabukluğu', 'Gizlilik', 'Hayatta Kalma',
] as const;

export interface Buyu { ad: string; aciklama?: string; islemiyor?: boolean }

const SOVALYE_ISLEYEN: Record<string, string> = {
  Kutsama: 'Üç yoldaşının saldırı ve kurtulma zarlarına küçük bir zar ekler.',
  'Yara İyileştirme': 'Dokunduğun canlının yaralarını kapatır.',
  'İlahi Lütuf': 'Silahının her darbesine ışıltılı bir yakıcılık katar.',
  'İnanç Kalkanı': 'Bir yoldaşının çevresine görünmez bir kalkan örer.',
};

export const SOVALYE_BUYULERI: ReadonlyArray<Buyu> = [
  'Kutsama', 'Yara İyileştirme', 'Emir', 'Zorunlu Düello', 'İyi ve Kötüyü Sezme', 'Büyü Sezme', 'Zehir ve Hastalık Sezme',
  'İlahi Lütuf', 'İlahi Darbe', 'Kahramanlık', 'İyilik ve Kötülüğe Karşı Koruma', 'Yiyecek ve İçecek Arındırma',
  'Dağlayan Darbe', 'İnanç Kalkanı', 'Gürleyen Darbe', 'Gazaplı Darbe', 'Yardım', 'At Çağırma', 'Huzurlu Dinlenme',
  'Küçük Onarım', 'Nesne Bulma', 'Büyülü Silah', 'Şifa Duası', 'Zehirden Korunma', 'Parlayan Darbe', 'Koruyucu Bağ',
  'Doğruluk Alanı',
].map((ad) => (SOVALYE_ISLEYEN[ad] ? { ad, aciklama: SOVALYE_ISLEYEN[ad] } : { ad, islemiyor: true }));

export const BUYUCU_SOZLERI: ReadonlyArray<Buyu> = [
  { ad: 'Ateş Oku', aciklama: 'Parmağından fırlayan bir kıvılcım hedefi tutuşturur.' },
  { ad: 'Buz Işını', aciklama: 'Soğuk bir ışın hedefi dondurur ve yavaşlatır.' },
  { ad: 'Büyü Eli', aciklama: 'Havada süzülen hayalet bir el küçük işleri görür.' },
  { ad: 'Işık', aciklama: 'Dokunduğun nesne bir meşale gibi parlar.' },
  { ad: 'Küçük Marifet', aciklama: 'Ufak hünerler: bir mumu yakmak, bir lekeyi silmek.' },
  { ad: 'Zehir Püskürtme', aciklama: 'Avucundan zehirli bir buhar savrulur.' },
  { ad: 'Şok Dokunuşu', aciklama: 'Dokunduğun düşmanı şimşek çarpar.' },
];

export const BUYUCU_BUYULERI: ReadonlyArray<Buyu> = [
  { ad: 'Sihirli Füze', aciklama: 'Şaşmayan üç ışık oku hedefini bulur.' },
  { ad: 'Kalkan', aciklama: 'Bir anlığına zırhın kalınlaşır; gelen darbe sekebilir.' },
  { ad: 'Uyku', aciklama: 'Zayıf düşmanları derin bir uykuya gömer.' },
  { ad: 'Büyü Sezme', aciklama: 'Yakındaki büyünün izini duyarsın.' },
  { ad: 'Yanan Eller', aciklama: 'Avuçlarından yelpaze gibi alev saçılır.' },
  { ad: 'Sis Bulutu', aciklama: 'Görüşü kapatan yoğun bir sis yayılır.' },
  { ad: 'Kılık Değiştirme', aciklama: 'Görünüşün bir süreliğine başka birine döner.' },
  { ad: 'Tüy Düşüşü', aciklama: 'Düşenler tüy gibi yavaşça yere iner.' },
  { ad: 'Dilleri Anlama', aciklama: 'Duyduğun her dili bir süre anlarsın.' },
  { ad: 'Gürleyen Dalga', aciklama: 'Gök gürültüsü gibi bir dalga çevreni savurur.' },
];

export const DOVUS_TARZLARI: ReadonlyArray<{ id: string; ad: string; aciklama: string }> = [
  { id: 'okculuk', ad: 'Okçuluk', aciklama: 'Menzilli saldırılarına +2.' },
  { id: 'savunma', ad: 'Savunma', aciklama: 'Zırh giyerken Zırh Sınıfına +1.' },
  { id: 'duello', ad: 'Düello', aciklama: 'Tek elle silah kullanırken hasara +2.' },
  { id: 'buyuk-silah', ad: 'Büyük Silah Dövüşü', aciklama: 'İki elli silahta 1 ya da 2 gelen hasar zarı 3 sayılır.' },
  { id: 'cift-silah', ad: 'Çift Silah Dövüşü', aciklama: 'İkinci silahının darbesine yetenek değiştiricini eklersin.' },
  { id: 'kutsanmis', ad: 'Kutsanmış Savaşçı', aciklama: 'Ruhban büyülerinden iki büyü sözü öğrenirsin.' },
];

export const RUHBAN_SOZLERI: ReadonlyArray<Buyu> = [
  { ad: 'Rehberlik', aciklama: 'Bir yoldaşının yetenek denemesine küçük bir zar ekler.' },
  { ad: 'Kutsal Alev', aciklama: 'Gökten inen ışıltılı bir alev hedefi yakar.' },
  { ad: 'Işık', aciklama: 'Dokunduğun nesne bir meşale gibi parlar.' },
  { ad: 'Ölümü Ertele', aciklama: 'Ölmek üzere olan bir canlıyı dengede tutar.' },
  { ad: 'Mucize', aciklama: 'Sesini gürletir, alevleri titretir, kapıları çarpar.' },
];

export interface Senaryo {
  kimlik: SenaryoKimligi;
  etiket: string;
  sinif: string;
  seviye: number;
  tur: string;
  gecmis: string;
  canZari: number;
  yetenekler: Record<YetenekKodu, number>;
  /** null: computed only on final creation. */
  can: number | null;
  zirh: number | null;
  inisiyatif: string;
  hiz: number;
  gecmisBecerileri: string[];
  sinifBecerileri: { sayi: number; liste: string[] };
  turBeceriSayisi: number;
  uzmanlikSayisi: number;
  buyuSozleri?: { sayi: number; liste: ReadonlyArray<Buyu> };
  buyuler?: { baslik: string; not: string; sayi: number; liste: ReadonlyArray<Buyu> };
  buyusuzSatir?: string;
  /** Paladin higher start (levels 2-5). */
  ustSeviye?: boolean;
  kapsamNotu?: string;
  onSecimler: Record<OnSecim, Secimler>;
}

const SOVALYE_YETENEK: Record<YetenekKodu, number> = { KUV: 15, ÇEV: 10, DAY: 14, ZEK: 8, BİL: 12, KAR: 16 };
const SOVALYE_BUYU = {
  baslik: '1. Seviye Hazırlanan Büyüler',
  not: 'Büyü yuvası harcayarak yapılan güçlü büyüler.',
  sayi: 2,
  liste: SOVALYE_BUYULERI,
};
const SOVALYE_ORTAK = {
  sinif: 'Şövalye', tur: 'İnsan', gecmis: 'Asker', canZari: 10, yetenekler: SOVALYE_YETENEK, inisiyatif: '+0', hiz: 30,
  gecmisBecerileri: ['Atletizm', 'Gözdağı'],
  sinifBecerileri: { sayi: 2, liste: ['Atletizm', 'İçgörü', 'Gözdağı', 'Tıp', 'İkna', 'Din'] },
  turBeceriSayisi: 1, uzmanlikSayisi: 0, buyuler: SOVALYE_BUYU,
};

export const SENARYOLAR: Record<SenaryoKimligi, Senaryo> = {
  'sovalye-1': {
    ...SOVALYE_ORTAK, kimlik: 'sovalye-1', etiket: 'Şövalye 1. seviye', seviye: 1, can: 12, zirh: 16,
    onSecimler: {
      bos: {},
      dolu: { sinif: ['İçgörü', 'İkna'], 'buyu-1': ['Kutsama', 'Yara İyileştirme'] },
      tamam: { sinif: ['İçgörü', 'İkna'], tur: ['Algı'], 'buyu-1': ['Kutsama', 'İnanç Kalkanı'] },
    },
  },
  'sovalye-5': {
    ...SOVALYE_ORTAK, kimlik: 'sovalye-5', etiket: 'Şövalye 5. seviye', seviye: 5, can: null, zirh: null, ustSeviye: true,
    kapsamNotu: 'Bu seviyede 6 özellik oyunda işliyor, 3 özellik henüz tam işlemiyor. Can ve deneyim puanı oluşturunca hesaplanır.',
    onSecimler: {
      bos: { 'buyu-1': ['Yara İyileştirme'] },
      dolu: { sinif: ['İçgörü', 'İkna'], 'buyu-1': ['Yara İyileştirme', 'Kutsama'] },
      tamam: {
        sinif: ['İçgörü', 'İkna'], tur: ['Algı'], 'buyu-1': ['Yara İyileştirme', 'Kutsama'], 'buyu-2': ['İnanç Kalkanı'],
        stil: ['kutsanmis'], ruhban: ['Rehberlik', 'Kutsal Alev'], 'buyu-3': ['İlahi Lütuf'], altsinif: ['adanmislik'],
        'buyu-4': ['Kahramanlık'], 'asi-kip': ['bir'], asi: ['KAR'], 'asi-onay': ['evet'], 'buyu-5': ['Yardım'],
      },
    },
  },
  'buyucu-1': {
    kimlik: 'buyucu-1', etiket: 'Büyücü 1. seviye', sinif: 'Büyücü', seviye: 1, tur: 'Elf', gecmis: 'Bilge', canZari: 6,
    yetenekler: { KUV: 8, ÇEV: 14, DAY: 13, ZEK: 15, BİL: 12, KAR: 10 }, can: 7, zirh: 12, inisiyatif: '+2', hiz: 30,
    gecmisBecerileri: ['Arkana', 'Tarih'],
    sinifBecerileri: { sayi: 2, liste: ['Arkana', 'Tarih', 'İçgörü', 'Soruşturma', 'Tıp', 'Din', 'Doğa'] },
    turBeceriSayisi: 0, uzmanlikSayisi: 0,
    buyuSozleri: { sayi: 3, liste: BUYUCU_SOZLERI },
    buyuler: {
      baslik: 'Büyü Kitabına Eklenen 1. Seviye Büyüler',
      not: 'Bu seçimler büyü kitabına eklenir. Bu sürümde büyü hazırlama ve 1. seviye büyü yapma henüz açık değil.',
      sayi: 6,
      liste: BUYUCU_BUYULERI,
    },
    onSecimler: {
      bos: {},
      dolu: { sozler: ['Ateş Oku', 'Işık', 'Büyü Eli'] },
      tamam: {
        sinif: ['Soruşturma', 'İçgörü'], sozler: ['Ateş Oku', 'Işık', 'Büyü Eli'],
        'buyu-1': ['Sihirli Füze', 'Kalkan', 'Uyku', 'Büyü Sezme', 'Sis Bulutu', 'Tüy Düşüşü'],
      },
    },
  },
  'hirsiz-1': {
    kimlik: 'hirsiz-1', etiket: 'Hırsız 1. seviye', sinif: 'Hırsız', seviye: 1, tur: 'Buçukluk', gecmis: 'Suçlu', canZari: 8,
    yetenekler: { KUV: 10, ÇEV: 15, DAY: 13, ZEK: 12, BİL: 14, KAR: 8 }, can: 9, zirh: 13, inisiyatif: '+2', hiz: 30,
    gecmisBecerileri: ['El Çabukluğu', 'Gizlilik'],
    sinifBecerileri: {
      sayi: 4,
      liste: ['Akrobasi', 'Atletizm', 'Kandırma', 'İçgörü', 'Gözdağı', 'Soruşturma', 'Algı', 'İkna', 'El Çabukluğu', 'Gizlilik'],
    },
    turBeceriSayisi: 0, uzmanlikSayisi: 2,
    buyusuzSatir: 'Hırsızın 1. seviyede büyüsü yok; bu adımda becerilerini ve uzmanlıklarını seçersin.',
    onSecimler: {
      bos: {},
      dolu: { sinif: ['Akrobasi', 'Algı', 'Kandırma', 'Soruşturma'], uzmanlik: ['Gizlilik'] },
      tamam: { sinif: ['Akrobasi', 'Algı', 'Kandırma', 'Soruşturma'], uzmanlik: ['Gizlilik', 'Akrobasi'] },
    },
  },
  'barbar-1': {
    kimlik: 'barbar-1', etiket: 'Barbar 1. seviye', sinif: 'Barbar', seviye: 1, tur: 'Ork', gecmis: 'Asker', canZari: 12,
    yetenekler: { KUV: 15, ÇEV: 13, DAY: 14, ZEK: 8, BİL: 12, KAR: 10 }, can: 14, zirh: 13, inisiyatif: '+1', hiz: 30,
    gecmisBecerileri: ['Atletizm', 'Gözdağı'],
    sinifBecerileri: { sayi: 2, liste: ['Hayvan Terbiyesi', 'Atletizm', 'Gözdağı', 'Doğa', 'Algı', 'Hayatta Kalma'] },
    turBeceriSayisi: 0, uzmanlikSayisi: 0,
    buyusuzSatir: 'Barbarın büyüsü yok; bu adımda yalnız becerilerini seçersin.',
    onSecimler: {
      bos: {},
      dolu: { sinif: ['Algı', 'Hayatta Kalma'] },
      tamam: { sinif: ['Algı', 'Hayatta Kalma'] },
    },
  },
};

export const SENARYO_SIRASI: ReadonlyArray<SenaryoKimligi> = ['sovalye-1', 'sovalye-5', 'buyucu-1', 'hirsiz-1', 'barbar-1'];

export const ADIMLAR: ReadonlyArray<{ no: number; ad: string }> = [
  { no: 1, ad: 'Tür' }, { no: 2, ad: 'Sınıf' }, { no: 3, ad: 'Geçmiş' }, { no: 4, ad: 'Yetenekler' },
  { no: 5, ad: 'Beceriler & Büyü' }, { no: 6, ad: 'Ekipman' }, { no: 7, ad: 'Kimlik' }, { no: 8, ad: 'Onay' },
];

export const degistirici = (puan: number) => {
  const d = Math.floor((puan - 10) / 2);
  return d >= 0 ? `+${d}` : `${d}`;
};
