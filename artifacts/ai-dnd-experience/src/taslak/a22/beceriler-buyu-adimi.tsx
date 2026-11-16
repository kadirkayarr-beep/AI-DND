// A2.2 draft A (Opus): character creation step 5, "Beceriler & Büyü", on the A1 book. Mock data only; the real
// creation screen is untouched. Opened only through ?taslak=a22 in development.
import { useEffect, useId, useRef, useState, type ReactNode } from 'react';
import { ArrowLeft, ArrowRight, Check, ChevronDown, CircleAlert, Hourglass, Lock, Search } from 'lucide-react';
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from '@/components/ui/collapsible';
import { Input } from '@/components/ui/input';
import { RadioGroup, RadioGroupItem } from '@/components/ui/radio-group';
import { Skeleton } from '@/components/ui/skeleton';
import { Tabs, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Toggle } from '@/components/ui/toggle';
import { SecimDamgasi } from '@/components/kitap/cizimler/secim-damgasi';
import { CanMuhru } from '@/components/kitap/gostergeler';
import { BolumBasligi, KitapDugme, Rozet, SeciciGrup, Yukleniyor } from '@/components/kitap/kontroller';
import { ADIMLAR, DOVUS_TARZLARI, YETENEKLER, degistirici, type Secimler, type Senaryo, type YetenekKodu } from './ornek-veri';
import { asiDurumu, bolumleriKur, eksikler, sahipOlunanlar, temizle, type Blok, type Bolum, type Secenek } from './adim-mantigi';

export type ListeDurumu = 'normal' | 'yukleniyor' | 'hata';

interface AdimProps {
  senaryo: Senaryo;
  secimler: Secimler;
  degisince: (s: Secimler) => void;
  durum: ListeDurumu;
  yenidenDene: () => void;
}

/** The catalog a block waits on: spell lists for casters, the skill list for the rest. */
function etkilenir(senaryo: Senaryo, blok: Blok): boolean {
  const buyucu = Boolean(senaryo.buyuler || senaryo.buyuSozleri);
  return buyucu ? blok.liste === 'buyu' : blok.id === 'sinif';
}

export function AdimSeridi() {
  const ref = useRef<HTMLDivElement>(null);
  // Phone: the strip is one scrolling row; the open step is brought into view.
  useEffect(() => {
    const aktif = ref.current?.querySelector<HTMLElement>('[data-state="active"]');
    const serit = ref.current?.querySelector<HTMLElement>('.kitap-ayraclar');
    if (aktif && serit && serit.scrollWidth > serit.clientWidth) serit.scrollLeft = aktif.offsetLeft - 16;
  }, []);
  return (
    <div ref={ref}>
      <Tabs value="5" onValueChange={() => {}} activationMode="manual">
        <TabsList className="kitap-ayraclar a22-serit" aria-label="Karakter yaratım adımları">
          {ADIMLAR.map((a) => (
            <TabsTrigger key={a.no} value={String(a.no)} disabled={a.no > 5} className={`kitap-ayrac a22-ayrac a22-ayrac-${a.no < 5 ? 'bitti' : a.no > 5 ? 'kilitli' : 'acik'}`}>
              {a.no < 5 ? <Check className="a22-ayrac-simge" aria-hidden="true" /> : null}
              {a.no > 5 ? <Lock className="a22-ayrac-simge" aria-hidden="true" /> : null}
              <span>{a.no}. {a.ad}</span>
              <span className="a22-gizli">{a.no < 5 ? ', tamamlandı' : a.no > 5 ? ', henüz açılmadı' : ''}</span>
            </TabsTrigger>
          ))}
        </TabsList>
      </Tabs>
    </div>
  );
}

/* ---------- Left page: the character summary ---------- */

function Alan({ etiket, children, genis }: { etiket: string; children: ReactNode; genis?: boolean }) {
  return (
    <div className={`a22-alan${genis ? ' a22-alan-genis' : ''}`}>
      <div className="a22-alan-deger">{children}</div>
      <div className="kitap-etiket">{etiket}</div>
    </div>
  );
}

const SONRA = <span className="a22-sonra">Oluşturunca hesaplanır</span>;

export function KarakterOzeti({ senaryo, secimler }: { senaryo: Senaryo; secimler: Secimler }) {
  const beceriler = sahipOlunanlar(senaryo, secimler);
  const uzmanlik = secimler.uzmanlik ?? [];
  const asi = senaryo.ustSeviye ? asiDurumu(senaryo, secimler) : null;
  const buyuSatirlari: Array<{ seviye: string; ad: string }> = [];
  for (const ad of secimler.sozler ?? []) buyuSatirlari.push({ seviye: 'söz', ad });
  for (let l = 1; l <= senaryo.seviye; l += 1) for (const ad of secimler[`buyu-${l}`] ?? []) buyuSatirlari.push({ seviye: `${l}.`, ad });
  for (const ad of secimler.ruhban ?? []) buyuSatirlari.push({ seviye: 'söz', ad });
  const buyuVar = Boolean(senaryo.buyuler || senaryo.buyuSozleri);
  return (
    <div className="a22-ozet">
      <BolumBasligi yan={`${senaryo.seviye}. seviye`}>Karakter özeti</BolumBasligi>
      <div className="a22-ozet-izgara">
        <Alan etiket="Sınıf"><span className="kitap-el">{senaryo.sinif}</span></Alan>
        <Alan etiket="Geçmiş"><span className="kitap-el">{senaryo.gecmis}</span></Alan>
        <Alan etiket="Tür"><span className="kitap-el">{senaryo.tur}</span></Alan>
        <Alan etiket="Can zarı"><span className="kitap-el">d{senaryo.canZari}</span></Alan>
      </div>
      <div className="a22-yetenekler" role="list" aria-label="Yetenek puanları">
        {YETENEKLER.map((y) => {
          const artis = asi && asi.secili.includes(y.kod) ? asi.artis : 0;
          return (
            <div key={y.kod} className="a22-yetenek" role="listitem">
              <span className="kitap-el a22-yetenek-puan">
                {senaryo.yetenekler[y.kod]}{artis ? <span className="a22-yetenek-artis"> → {senaryo.yetenekler[y.kod] + artis}</span> : null}
              </span>
              <span className="a22-yetenek-deg">{degistirici(senaryo.yetenekler[y.kod] + artis)}</span>
              <span className="kitap-etiket">{y.ad}</span>
            </div>
          );
        })}
      </div>
      <div className="a22-ozet-izgara a22-ozet-dort">
        <Alan etiket="Can">
          <span className="a22-can"><CanMuhru basHarf={senaryo.sinif[0]} boy="kucuk" />{senaryo.can === null ? SONRA : <span className="kitap-el">{senaryo.can}</span>}</span>
        </Alan>
        <Alan etiket="Zırh">{senaryo.zirh === null ? SONRA : <span className="kitap-el">{senaryo.zirh}</span>}</Alan>
        <Alan etiket="İnisiyatif"><span className="kitap-el">{senaryo.inisiyatif}</span></Alan>
        <Alan etiket="Hız"><span className="kitap-el">{senaryo.hiz} fit</span></Alan>
      </div>
      <div className="a22-ozet-liste">
        <p className="kitap-etiket">Beceriler</p>
        <p className="kitap-el">{beceriler.join(', ')}</p>
        {senaryo.uzmanlikSayisi > 0 ? (
          <p className="a22-ozet-alt">Uzmanlık: <span className="kitap-el">{uzmanlik.length ? uzmanlik.join(', ') : '—'}</span></p>
        ) : null}
      </div>
      <div className="a22-ozet-liste">
        <p className="kitap-etiket">Büyüler</p>
        {!buyuVar ? <p className="a22-ozet-alt">Bu sınıfın bu seviyede büyüsü yok.</p>
          : buyuSatirlari.length === 0 ? <p className="a22-ozet-alt">Henüz büyü seçmedin.</p>
          : (
            <ul className="a22-ozet-buyuler">
              {buyuSatirlari.map((b) => (
                <li key={`${b.seviye}-${b.ad}`}><span className="a22-ozet-sv">{b.seviye}</span><span className="kitap-el">{b.ad}</span></li>
              ))}
            </ul>
          )}
      </div>
      {senaryo.ustSeviye ? (
        <div className="a22-ozet-liste">
          <p className="kitap-etiket">Sınıf seçimleri</p>
          <p className="a22-ozet-alt">Dövüş tarzı: <span className="kitap-el">{DOVUS_TARZLARI.find((d) => d.id === secimler.stil?.[0])?.ad ?? '—'}</span></p>
          <p className="a22-ozet-alt">Alt sınıf: <span className="kitap-el">{secimler.altsinif?.[0] ? 'Adanmışlık Yemini' : '—'}</span></p>
        </div>
      ) : null}
    </div>
  );
}

/* ---------- Cards ---------- */

function KartIcerik({ s, secili, doldu }: { s: Secenek; secili: boolean; doldu: boolean }) {
  return (
    <>
      <span className="a22-kart-ad">{s.ad}</span>
      {s.aciklama ? <span className="a22-kart-aciklama">{s.aciklama}</span> : null}
      {s.islemiyor || s.kilit || s.cakisma ? (
        <span className="a22-kart-alt">
          {s.kilit ? <span className="a22-kart-kilit"><Lock aria-hidden="true" />{s.kilit}<span className="a22-gizli">, zaten sende</span></span> : null}
          {s.cakisma ? <span className="a22-kart-neden">{s.cakisma}</span> : null}
          {s.islemiyor && !s.cakisma ? <Rozet><Hourglass aria-hidden="true" />Henüz oyunda işlemiyor</Rozet> : null}
        </span>
      ) : null}
      {doldu ? <span className="a22-gizli">, sınır doldu</span> : null}
      <span className="a22-kart-damga">{secili ? <SecimDamgasi boy={34} /> : null}</span>
    </>
  );
}

const kartSinifi = (secili: boolean, s: Secenek, doldu: boolean, uyari: boolean) =>
  ['a22-kart', secili && 'a22-kart-secili', s.kilit && 'a22-kart-kilitli', s.cakisma && 'a22-kart-cakisma',
    doldu && 'a22-kart-soluk', uyari && 'a22-kart-uyari'].filter(Boolean).join(' ');

/* ---------- A block ---------- */

type Suzgec = 'hepsi' | 'isleyen' | 'secilen';

function SecimBlogu({ blok, secili, sec, durum, yenidenDene, vurgu, uyari, uyar, altBaslik }: {
  blok: Blok; secili: string[]; sec: (id: string) => void; durum: ListeDurumu; yenidenDene: () => void;
  vurgu: boolean; uyari: string | null; uyar: (anahtar: string, metin: string) => void; altBaslik: boolean;
}) {
  const baslikId = useId();
  const [arama, setArama] = useState('');
  const [suzgec, setSuzgec] = useState<Suzgec>('hepsi');
  // A one-spell pick per level folds to the chosen card, so four 27-card lists do not stack up the page.
  const [listeAcik, setListeAcik] = useState(false);
  const katlanir = blok.tur === 'tek' && blok.liste === 'buyu' && secili.length === 1 && !listeAcik;
  const uzun = blok.liste === 'buyu' && blok.secenekler.length >= 16 && !katlanir;
  // The picked radio unmounts when the list folds; keyboard focus moves to the button that reopens it.
  const katlaninca = useRef(false);
  const katliRef = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (katlanir && katlaninca.current) katliRef.current?.querySelector('button')?.focus();
    katlaninca.current = false;
  }, [katlanir]);
  const n = secili.length;
  const tam = n === blok.sayi;
  const doldu = blok.tur === 'coklu' && tam && blok.sayi > 1;
  const islemiyorVar = blok.secenekler.some((s) => s.islemiyor);
  const H = altBaslik ? 'h4' : 'h3';

  const gorunen = blok.secenekler.filter((s) => {
    if (uzun && arama.trim() && !s.ad.toLocaleLowerCase('tr').includes(arama.trim().toLocaleLowerCase('tr'))) return false;
    if (suzgec === 'isleyen' && s.islemiyor) return false;
    if (suzgec === 'secilen' && !secili.includes(s.id)) return false;
    return true;
  });

  const tikla = (s: Secenek) => {
    if (secili.includes(s.id)) return sec(s.id);
    if (s.kilit) return uyar(`${blok.id}:${s.id}`, `${s.ad} zaten sende (${s.kilit}).`);
    if (s.cakisma) return uyar(`${blok.id}:${s.id}`, `${s.ad}: ${s.cakisma}.`);
    if (tam && blok.sayi > 1) return uyar(blok.id, 'Sınır doldu. Değiştirmek için seçtiğin birini kaldır.');
    sec(s.id);
  };

  let govde: ReactNode;
  if (durum === 'yukleniyor') {
    govde = (
      <div className="a22-iskelet" aria-busy="true">
        <Yukleniyor etiket="Seçenekler sayfaya yazılıyor…" />
        <div className="a22-kartlar" aria-hidden="true">
          {Array.from({ length: Math.min(6, blok.secenekler.length) }, (_, i) => (
            <div key={i} className="a22-kart a22-kart-iskelet"><Skeleton className="a22-iskelet-cizgi" /><Skeleton className="a22-iskelet-cizgi a22-iskelet-kisa" /></div>
          ))}
        </div>
      </div>
    );
  } else if (durum === 'hata') {
    govde = (
      <div className="a22-hata" role="status">
        <p className="kitap-p"><CircleAlert className="a22-hata-simge" aria-hidden="true" />{blok.liste === 'buyu' ? 'Büyü listesi yüklenemedi.' : 'Beceri listesi yüklenemedi.'}</p>
        <p className="a22-ozet-alt">Diğer seçimlerin yerinde duruyor.</p>
        <KitapDugme onClick={yenidenDene}>Yeniden dene</KitapDugme>
      </div>
    );
  } else if (katlanir) {
    const s = blok.secenekler.find((x) => x.id === secili[0]) ?? { id: secili[0], ad: secili[0] };
    govde = (
      <div className="a22-katli" ref={katliRef}>
        <div className={`${kartSinifi(true, s, false, false)} a22-kart-sabit`}>
          <KartIcerik s={s} secili doldu={false} />
          <span className="a22-gizli">, seçildi</span>
        </div>
        <KitapDugme onClick={() => setListeAcik(true)}>Başka büyü seç</KitapDugme>
      </div>
    );
  } else if (gorunen.length === 0) {
    govde = <p className="a22-bos">Bu aramayla eşleşen büyü yok.</p>;
  } else if (blok.tur === 'tek') {
    govde = (
      <RadioGroup value={secili[0] ?? ''} onValueChange={(v) => { if (!listeAcik) katlaninca.current = true; sec(v); }} aria-labelledby={baslikId} className="a22-kartlar">
        {gorunen.map((s) => {
          const on = secili.includes(s.id);
          return (
            <label key={s.id} className={kartSinifi(on, s, false, uyari === `${blok.id}:${s.id}`)}>
              <RadioGroupItem value={s.id} disabled={Boolean(s.kilit || s.cakisma)} className="a22-kart-radyo" />
              <KartIcerik s={s} secili={on} doldu={false} />
            </label>
          );
        })}
      </RadioGroup>
    );
  } else {
    govde = (
      <div className="a22-kartlar" role="group" aria-labelledby={baslikId}>
        {gorunen.map((s) => {
          const on = secili.includes(s.id);
          const soluk = !on && doldu && !s.kilit && !s.cakisma;
          return (
            <Toggle key={s.id} pressed={on} onPressedChange={() => tikla(s)}
              aria-disabled={!on && (soluk || Boolean(s.kilit || s.cakisma)) ? true : undefined}
              className={kartSinifi(on, s, soluk, uyari === `${blok.id}:${s.id}`)}>
              <KartIcerik s={s} secili={on} doldu={soluk} />
            </Toggle>
          );
        })}
      </div>
    );
  }

  return (
    <section id={`a22-blok-${blok.id}`} tabIndex={-1} className={`a22-blok${vurgu ? ' a22-blok-vurgu' : ''}`} aria-labelledby={baslikId}>
      <div className="a22-blok-bas">
        <H id={baslikId} className="a22-blok-baslik">{blok.baslik}</H>
        <span className={`a22-sayac${tam ? ' a22-sayac-tam' : ''}`}>
          {tam ? <Check aria-hidden="true" /> : null}{n} / {blok.sayi} seçildi
        </span>
      </div>
      {blok.not ? <p className="a22-not">{blok.not}</p> : null}
      {islemiyorVar && durum === 'normal' && !katlanir ? (
        <p className="a22-kenar"><Rozet><Hourglass aria-hidden="true" />Henüz oyunda işlemiyor</Rozet> yazan büyüleri seçebilirsin; kaydına yazılır, ama etkisi oyunda henüz çalışmaz.</p>
      ) : null}
      {doldu && durum === 'normal' ? (
        <p className={`a22-sinir${uyari === blok.id ? ' a22-sinir-uyari' : ''}`}>Sınır doldu. Değiştirmek için seçtiğin birini kaldır.</p>
      ) : null}
      {!tam && durum === 'normal' ? (
        <p className="a22-eksik"><CircleAlert aria-hidden="true" />{blok.eksikMetni.replace('{n}', String(n))}</p>
      ) : null}
      {uzun && durum === 'normal' ? (
        <div className="a22-araclar">
          <label className="a22-arama">
            <Search aria-hidden="true" />
            <span className="a22-gizli">Büyü ara</span>
            <Input value={arama} onChange={(e) => setArama(e.target.value)} placeholder="Büyü ara" className="a22-arama-girdi" />
          </label>
          <SeciciGrup<Suzgec> etiket="Büyüleri süz" tur="cizgi" deger={suzgec} degisince={setSuzgec} className="a22-suzgec"
            secenekler={[{ deger: 'hepsi', etiket: 'Hepsi' }, { deger: 'isleyen', etiket: 'Oyunda işleyenler' }, { deger: 'secilen', etiket: 'Seçtiklerin' }]} />
        </div>
      ) : null}
      {govde}
      {listeAcik && secili.length === 1 && durum === 'normal' ? (
        <div><KitapDugme onClick={() => { katlaninca.current = true; setListeAcik(false); }}>Listeyi katla</KitapDugme></div>
      ) : null}
    </section>
  );
}

/* ---------- Ability Score Improvement ---------- */

function AsiBlogu({ senaryo, secimler, degisince, vurgu, altBaslik }: { senaryo: Senaryo; secimler: Secimler; degisince: (s: Secimler) => void; vurgu: boolean; altBaslik: boolean }) {
  const baslikId = useId();
  const a = asiDurumu(senaryo, secimler);
  const H = altBaslik ? 'h4' : 'h3';
  const tam = a.secili.length === a.gereken;
  const yetenekKarti = (kod: YetenekKodu, ad: string): Secenek => {
    const puan = a.puan(kod);
    return { id: kod, ad, aciklama: `${kod} ${puan} → ${puan + a.artis}`, cakisma: puan + a.artis > 20 ? 'En çok 20 olabilir' : undefined };
  };
  const secenekler = YETENEKLER.map((y) => yetenekKarti(y.kod, y.ad));
  const yaz = (secili: string[]) => degisince({ ...secimler, asi: secili, 'asi-onay': [] });
  return (
    <section id="a22-blok-asi" tabIndex={-1} className={`a22-blok${vurgu ? ' a22-blok-vurgu' : ''}`} aria-labelledby={baslikId}>
      <div className="a22-blok-bas">
        <H id={baslikId} className="a22-blok-baslik">Yetenek Puanı Artışı</H>
        <span className={`a22-sayac${a.bitti ? ' a22-sayac-tam' : ''}`}>{a.bitti ? <><Check aria-hidden="true" />onaylandı</> : 'onay bekliyor'}</span>
      </div>
      <p className="a22-not">Bir yeteneğe +2 ya da iki farklı yeteneğe +1. Hiçbir puan 20'yi geçemez.</p>
      <SeciciGrup<'bir' | 'iki'> etiket="Artış biçimi" deger={a.kip} className="a22-asi-kip"
        degisince={(v) => degisince({ ...secimler, 'asi-kip': [v], asi: [], 'asi-onay': [] })}
        secenekler={[{ deger: 'bir', etiket: 'Bir yeteneğe +2' }, { deger: 'iki', etiket: 'İki farklı yeteneğe +1' }]} />
      {a.kip === 'bir' ? (
        <RadioGroup value={a.secili[0] ?? ''} onValueChange={(v) => yaz([v])} aria-label="+2 alacak yetenek" className="a22-kartlar">
          {secenekler.map((s) => {
            const on = a.secili.includes(s.id as YetenekKodu);
            return (
              <label key={s.id} className={kartSinifi(on, s, false, false)}>
                <RadioGroupItem value={s.id} disabled={Boolean(s.cakisma)} className="a22-kart-radyo" />
                <KartIcerik s={s} secili={on} doldu={false} />
              </label>
            );
          })}
        </RadioGroup>
      ) : (
        <div className="a22-kartlar" role="group" aria-label="+1 alacak iki yetenek">
          {secenekler.map((s) => {
            const on = a.secili.includes(s.id as YetenekKodu);
            const soluk = !on && tam;
            return (
              <Toggle key={s.id} pressed={on} aria-disabled={!on && (soluk || Boolean(s.cakisma)) ? true : undefined}
                onPressedChange={() => { if (on) yaz(a.secili.filter((k) => k !== s.id)); else if (!soluk && !s.cakisma) yaz([...a.secili, s.id]); }}
                className={kartSinifi(on, s, soluk, false)}>
                <KartIcerik s={s} secili={on} doldu={soluk} />
              </Toggle>
            );
          })}
        </div>
      )}
      <div className="a22-onay-sira">
        <Toggle pressed={a.onay} aria-disabled={!tam ? true : undefined}
          onPressedChange={() => { if (tam) degisince({ ...secimler, 'asi-onay': a.onay ? [] : ['evet'] }); }}
          className={kartSinifi(a.onay, { id: 'onay', ad: '' }, !tam, false) + ' a22-onay-karti'}>
          <span className="a22-kart-ad">{a.cumle ?? 'Önce bir artış seç.'}</span>
          {tam && !a.onay ? <span className="a22-kart-aciklama">Onaylamak için dokun.</span> : null}
          <span className="a22-kart-damga">{a.onay ? <SecimDamgasi boy={34} /> : null}</span>
        </Toggle>
      </div>
    </section>
  );
}

/* ---------- The step ---------- */

function SeviyeBasligi({ seviye }: { seviye: number }) {
  return <h3 className="a22-seviye"><span className="a22-seviye-el">{seviye}. seviye</span></h3>;
}

export function BecerilerBuyuAdimi({ senaryo, secimler, degisince, durum, yenidenDene }: AdimProps) {
  const bolumler: Bolum[] = bolumleriKur(senaryo, secimler);
  const [vurgu, setVurgu] = useState<string | null>(null);
  const [uyari, setUyari] = useState<string | null>(null);
  const [duyuru, setDuyuru] = useState('');
  // Seals already on the page when it opens are simply there; only a seal pressed by the player animates.
  const [dokunuldu, setDokunuldu] = useState(false);
  const sayac = useRef<number | undefined>(undefined);
  useEffect(() => () => window.clearTimeout(sayac.current), []);

  const yuklenemedi = (b: Blok) => durum === 'hata' && etkilenir(senaryo, b);
  const eksik = eksikler(bolumler, senaryo, secimler, yuklenemedi);
  const sec = (blokId: string, tur: 'coklu' | 'tek') => (id: string) => {
    const simdi = secimler[blokId] ?? [];
    const yeni = tur === 'tek' ? [id] : simdi.includes(id) ? simdi.filter((x) => x !== id) : [...simdi, id];
    degisince(temizle(senaryo, { ...secimler, [blokId]: yeni }));
  };
  const uyar = (anahtar: string, metin: string) => {
    setUyari(anahtar);
    setDuyuru(metin);
    window.clearTimeout(sayac.current);
    sayac.current = window.setTimeout(() => setUyari(null), 1400);
  };
  const git = (id: string) => {
    const el = document.getElementById(`a22-blok-${id}`);
    if (!el) return;
    const az = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    el.scrollIntoView({ behavior: az ? 'auto' : 'smooth', block: 'start' });
    el.focus({ preventScroll: true });
    setVurgu(id);
    window.setTimeout(() => setVurgu((v) => (v === id ? null : v)), 1800);
  };

  const ustSeviye = bolumler.length > 1;
  const parcaCiz = (p: Bolum['parcalar'][number], i: number) => {
    if (p.tur === 'satir') return <p key={`satir-${i}`} className="a22-sessiz">{p.metin}</p>;
    if (p.tur === 'asi') return <AsiBlogu key="asi" senaryo={senaryo} secimler={secimler} degisince={degisince} vurgu={vurgu === 'asi'} altBaslik={ustSeviye} />;
    const b = p.blok;
    return (
      <SecimBlogu key={b.id} blok={b} secili={secimler[b.id] ?? []} sec={sec(b.id, b.tur)}
        durum={etkilenir(senaryo, b) ? durum : 'normal'} yenidenDene={yenidenDene}
        vurgu={vurgu === b.id} uyari={uyari} uyar={uyar} altBaslik={ustSeviye} />
    );
  };

  return (
    <div className={`a22-adim${dokunuldu ? ' a22-dokunuldu' : ''}`} onPointerDownCapture={() => setDokunuldu(true)} onKeyDownCapture={() => setDokunuldu(true)}>
      <Collapsible className="a22-dar-ozet">
        <CollapsibleTrigger className="a22-dar-ozet-dugme">
          <span>Karakter özeti</span><ChevronDown aria-hidden="true" />
        </CollapsibleTrigger>
        <CollapsibleContent className="a22-dar-ozet-icerik">
          <KarakterOzeti senaryo={senaryo} secimler={secimler} />
        </CollapsibleContent>
      </Collapsible>

      <BolumBasligi yan="Adım 5">Beceriler, Büyüler ve Sınıf Seçimleri</BolumBasligi>
      <p className="kitap-p a22-giris">Sınıfına tanınan becerileri ve varsa büyülerini seç.</p>

      {bolumler.map((bolum) => (
        <div key={bolum.seviye ?? 0} className={ustSeviye ? 'a22-seviye-bolumu' : 'a22-bolum'}>
          {ustSeviye && bolum.seviye ? <SeviyeBasligi seviye={bolum.seviye} /> : null}
          {bolum.parcalar.map(parcaCiz)}
        </div>
      ))}

      {senaryo.kapsamNotu ? (
        <aside className="a22-kapsam" aria-label="Bu seviyenin kapsamı">
          <p className="kitap-kenar-metin">{senaryo.kapsamNotu}</p>
        </aside>
      ) : null}

      <div className="a22-alt">
        <div className="a22-alt-durum">
          {eksik.length ? (
            <button type="button" className="a22-eksik-bag" onClick={() => git(eksik[0].id)}>
              Eksik: {eksik[0].metin}{eksik.length > 1 ? <span className="a22-eksik-daha"> ve {eksik.length - 1} bölüm daha</span> : null}
            </button>
          ) : <p className="a22-tamam"><Check aria-hidden="true" />Bu adım tamam.</p>}
        </div>
        <div className="a22-alt-dugmeler">
          <KitapDugme><ArrowLeft aria-hidden="true" />Önceki Adım</KitapDugme>
          <KitapDugme tur="ana" disabled={eksik.length > 0}>Sonraki Adım<ArrowRight aria-hidden="true" /></KitapDugme>
        </div>
      </div>
      <p className="a22-gizli" aria-live="polite">{duyuru}</p>
    </div>
  );
}
