// A2.6, A2.7, A2.8: the play screen as the open book (target images 01, 03, 08, 11). The bookmarks house the existing
// panels; the story's parts (action area, transcript, writing field) come from StoryColumn through `hikaye`, which
// hands them back to `sayfala` so they land on the pages of this book.
import { useEffect, useRef, useState, type ReactNode } from 'react';
import { createPortal, flushSync } from 'react-dom';
import { Clock, House, Moon, RefreshCw, Save, Sun } from 'lucide-react';
import type { GameState } from '@workspace/api-client-react';
import type { AkisBolumu } from '@/components/campaign-transcript';
import { TabsContent } from '@/components/ui/tabs';
import { Ayraclar, KitapKabugu } from '@/components/kitap/kitap-kabugu';
import { AyarCarki, type ArayuzDegeri } from '@/components/kitap/arayuz-ayarlari';
import { BolumBasligi, KitapDugme } from '@/components/kitap/kontroller';
import { DurumSeridi, KayitBildirimi, type KayitDurumu } from '@/components/kitap/gostergeler';
import { OkumaAyarlari } from '@/components/appearance-settings-panel';
import { useAppearance } from '@/components/appearance-provider';
import { CampaignDate } from '@/components/campaign-context-panel';
import { useIsMobile } from '@/hooks/use-mobile';
import { yuvaSeviyeleri } from '@/lib/spell-slots';
import { hikayeSaati, kokNitelikleri, useKitapAyar, useKitapKok } from '@/lib/kitap-ayar';
import { hikayeTekAkista, kitapTemasi } from '@/lib/kitap-tema';
import './kitap-oyun.css';

const AYRACLAR = [
  { deger: 'hikaye', etiket: 'Hikâye' }, { deger: 'karakter', etiket: 'Karakter' }, { deger: 'canta', etiket: 'Çanta' },
  { deger: 'dunya', etiket: 'Dünya' }, { deger: 'gunluk', etiket: 'Günlük' },
];

/**
 * What StoryColumn hands to the book: the action area (cards, notices), the transcript for a page (`sonra` follows its
 * last entry inside the page flow) and the writing field.
 */
export interface HikayeParcalari { islem: ReactNode; akis: (bolum: AkisBolumu, sonra?: ReactNode) => ReactNode; yazma: ReactNode }

export function KitapOyun({ state, hikaye, karakter, canta, dunya, gunluk, sonHamle, kaydet, kaydediliyor, kayit, kayitKapat, anaEkran }: {
  state: GameState;
  hikaye: (sayfala: (parcalar: HikayeParcalari) => ReactNode) => ReactNode;
  /** hikayeyeGec: after a command from the Karakter page the phone shows the story (the writing field stays unfocused);
      with two pages the story is on the left, so nothing moves. gecUyari: see `gecUyari` below. */
  karakter: (hikayeyeGec: () => void, gecUyari: (metin: string | null) => void) => ReactNode;
  canta: ReactNode;
  /** hikayeyeDon: back to the story with the writing field focused (a drafted move from the Dünya page); hikayeyeGec: as
      on Karakter, after a command that is sent at once. */
  dunya: (hikayeyeDon: () => void, hikayeyeGec: () => void) => ReactNode;
  /** kabuleGit: opens the Karakter page on this offer's accept button. */
  gunluk: (kabuleGit: (questId: string) => void, gecUyari: (metin: string | null) => void) => ReactNode;
  /** The last turn's receipt and undo row, a quiet row under the writing field. */
  sonHamle?: ReactNode;
  kaydet: () => void;
  kaydediliyor: boolean;
  kayit: { durum?: KayitDurumu; kimlik: number };
  kayitKapat: () => void;
  anaEkran: () => void;
}) {
  const [kitapAyari, ayarla] = useKitapAyar();
  const { effectsLevel } = useAppearance();
  // One stored value: the book's texture follows the effects level of the Okuma settings.
  const ayar: ArayuzDegeri = { ...kitapAyari, efektKapali: effectsLevel === 'off' };
  const ayarDegis = (yeni: ArayuzDegeri) => ayarla({ ...yeni, efektKapali: kitapAyari.efektKapali });
  const tema = kitapTemasi(ayar.gorunum, hikayeSaati(state.world?.time_of_day));
  useKitapKok(tema, ayar);
  const darEkran = useIsMobile();
  const [ayrac, setAyrac] = useState(() => (kitapAyari.duzen === 'karakter-acik' ? 'karakter' : 'hikaye'));
  const tekAkis = hikayeTekAkista(ayrac, darEkran);
  const yazmayaOdak = useRef(false);
  useEffect(() => {
    if (!yazmayaOdak.current || ayrac !== 'hikaye') return;
    yazmayaOdak.current = false;
    document.getElementById('player-message')?.focus({ preventScroll: true });
  }, [ayrac]);
  const hikayeyeDon = () => { yazmayaOdak.current = true; setAyrac('hikaye'); };
  const hikayeyeGec = () => { if (darEkran) setAyrac('hikaye'); };
  const kabuleGit = (questId: string) => {
    flushSync(() => setAyrac('karakter')); // the button must be on the page before it can take the focus
    document.querySelector<HTMLElement>(`[data-testid="button-accept-quest-${questId}"]`)?.focus();
  };
  // A quest command that fails after its page was left: the line stands at the foot of whatever page is open.
  const [gecUyari, setGecUyari] = useState<string | null>(null);
  // The action area and the writing field keep one tree position each on every bookmark and layout: they render through
  // a portal into a box of their own, and each box moves to the slot the layout needs (the action area after the last
  // entry in the page flow, the writing field at the page foot). Moving a box moves the DOM only, so the cards keep
  // their picks (level up, shop, spell preparation) and the writing field keeps its draft. On the server there are no
  // boxes: the parts render in place.
  const [kutular] = useState(() => (typeof document === 'undefined' ? null : { islem: document.createElement('div'), yazma: document.createElement('div') }));
  if (kutular) { kutular.islem.className = 'kitap-hikaye-parcalari'; kutular.yazma.className = 'kitap-hikaye-parcalari'; }
  const yuva = (ad: 'islem' | 'yazma', yerinde: ReactNode) => (
    <div className="kitap-hikaye-yuva" data-yuva={ad} ref={(el) => { const kutu = kutular?.[ad]; if (el && kutu && kutu.parentNode !== el) el.appendChild(kutu); }}>
      {kutular ? null : yerinde}
    </div>
  );

  // Story clock: the button offers the other fixed look; a fixed look offers the way back to the clock (Karanlık is
  // chosen only in Ayarlar).
  const hedef = tema === 'gece' ? 'gunduz' : 'gece';
  const saatEtiketi = ayar.gorunum !== 'saat' ? 'Hikâyenin saatine dön' : hedef === 'gunduz' ? 'Gündüze çevir' : 'Geceye çevir';
  const saatDugmesi = (
    <KitapDugme tur="masa" className="kitap-saat-dugmesi" aria-label={saatEtiketi}
      onClick={() => ayarDegis({ ...ayar, gorunum: ayar.gorunum === 'saat' ? hedef : 'saat' })}>
      {ayar.gorunum !== 'saat' ? <Clock aria-hidden="true" /> : hedef === 'gunduz' ? <Sun aria-hidden="true" /> : <Moon aria-hidden="true" />}
      <span className="kitap-dar-gizli">{saatEtiketi}</span>
    </KitapDugme>
  );
  const kayitDugmeleri = (tur: 'masa' | 'ikinci') => (
    <>
      <KitapDugme tur={tur} onClick={kaydet} disabled={kaydediliyor} data-testid="button-save-campaign">
        {kaydediliyor ? <RefreshCw className="animate-spin" aria-hidden="true" /> : <Save aria-hidden="true" />}<span className="kitap-dar-gizli">Kaydet</span>
      </KitapDugme>
      <KitapDugme tur={tur} onClick={anaEkran} data-testid="button-new-session">
        <House aria-hidden="true" /><span className="kitap-dar-gizli">Ana ekrana dön</span>
      </KitapDugme>
    </>
  );
  // On the phone the tabs fill the desk row: Kaydet and Ana ekrana dön move into the settings sheet, and the save
  // result shows there beside them, not on the desk behind the sheet. A good save told there is over when the sheet
  // closes; an error waits in the sheet until the player closes it or tries again.
  const kayitBildirimi = <KayitBildirimi durum={kayit.durum} kimlik={kayit.kimlik} kapat={kayitKapat} tekrar={kaydet} />;
  const ayarKapaninca = () => { if (kayit.durum === 'kaydedildi') kayitKapat(); };
  const masa = (
    <>
      {saatDugmesi}
      <AyarCarki deger={ayar} degisince={ayarDegis} dokuAnahtari={false} alttan={darEkran} kapaninca={ayarKapaninca}>
        <OkumaAyarlari />
        {darEkran ? <div className="kitap-oyun-sayfa-dugmeleri">{kayitDugmeleri('ikinci')}{kayitBildirimi}</div> : null}
      </AyarCarki>
      {darEkran ? null : kayitDugmeleri('masa')}
      {darEkran ? null : kayitBildirimi}
    </>
  );

  const { character } = state;
  const durumSeridi = (
    <span className="kitap-oyun-durum" data-testid="header-character-hp">
      {/* In one flow the strip shares the line with the date: the seal alone; the candles are on the Karakter page. With
          that page open the strip is gone too: its head carries the seal. */}
      <DurumSeridi seviyeler={tekAkis ? [] : yuvaSeviyeleri(state.spellcasting).mumlar} can={character.current_hp} enCok={character.max_hp} basHarf={character.name.charAt(0)} />
    </span>
  );
  const tarih = <span data-testid="text-neutral-atmosphere"><CampaignDate state={state} /></span>;
  const solBaslik = (
    <BolumBasligi yan={tekAkis && ayrac !== 'karakter' ? <span className="kitap-bolum-yan-sira">{tarih}{durumSeridi}</span> : tarih}>
      <span data-testid="header-location">{state.locations[state.location]?.name ?? 'Konum ayrıntıları henüz görünmüyor.'}</span>
    </BolumBasligi>
  );
  const sagBaslik = <BolumBasligi yan={durumSeridi}><span className="kitap-kucuk-bas">{`${character.name}, ${character.level}. seviye`}</span></BolumBasligi>;
  // The page number is the turn count, once: on the right page, or on the one page the phone shows. It stands in the
  // page's bottom margin, beside the slot that clips the content, so nothing scrolls under it.
  const sayfaNo = <p className="kitap-sayfa-no">{state.turn_index}</p>;
  const noSolda = darEkran && ayrac === 'hikaye';
  const paneller: ReadonlyArray<[string, ReactNode]> = [['karakter', karakter(hikayeyeGec, setGecUyari)], ['canta', canta], ['dunya', dunya(hikayeyeDon, hikayeyeGec)], ['gunluk', gunluk(kabuleGit, setGecUyari)]];
  const uyari = gecUyari ? (
    <div className="kitap-gec-uyari">
      <p role="alert" data-testid="late-quest-message">{gecUyari}</p>
      <KitapDugme onClick={() => setGecUyari(null)} data-testid="button-close-late-quest-message">Kapat</KitapDugme>
    </div>
  ) : null;

  const sayfala = ({ islem, akis, yazma }: HikayeParcalari) => {
    const islemParcasi = <div className="kitap-islem-alani" data-testid="kitap-islem-alani">{islem}</div>;
    const yazmaParcasi = <div className="kitap-yazma-alani" data-testid="kitap-yazma-alani">{yazma}{sonHamle}</div>;
    // The left page keeps its transcript in both layouts (one flow: all of it; two pages: the lines before the right page),
    // so a bookmark change never rebuilds it (T5).
    const sol = (
      <>
      <div className="kitap-oyun-sayfa" data-testid="kitap-sol-sayfa">
        {solBaslik}
        <div className="kitap-oyun-akis">{akis(tekAkis ? 'hepsi' : 'sol', tekAkis ? yuva('islem', islemParcasi) : null)}</div>
        {tekAkis ? yuva('yazma', yazmaParcasi) : null}
        {noSolda ? uyari : null}
      </div>
      {noSolda ? sayfaNo : null}
      </>
    );
    const sag = (
      <>
      <div className="kitap-oyun-sayfa" data-testid="kitap-sag-sayfa">
        <TabsContent value="hikaye" className="kitap-ayrac-icerik" data-testid="kitap-ayrac-hikaye">
          {tekAkis ? null : <>{sagBaslik}<div className="kitap-oyun-akis">{akis('sag', yuva('islem', islemParcasi))}</div>{yuva('yazma', yazmaParcasi)}</>}
        </TabsContent>
        {paneller.map(([deger, icerik]) => (
          <TabsContent key={deger} value={deger} className="kitap-ayrac-icerik" data-testid={`kitap-ayrac-${deger}`}>
            <div className="kitap-oyun-panel">{icerik}</div>
          </TabsContent>
        ))}
        {noSolda ? null : uyari}
      </div>
      {noSolda ? null : sayfaNo}
      </>
    );
    return (
      <>
      <Ayraclar deger={ayrac} degisince={setAyrac} ayraclar={AYRACLAR} masa={masa} masaSonra={darEkran}>
        <KitapKabugu tema={tema} el={ayar.el} boy={ayar.boy} efektKapali={ayar.efektKapali} sol={sol} sag={sag}
          darEkranSayfasi={ayrac === 'hikaye' ? 'sol' : 'sag'} lambaKaranlikta={ayar.lambaKaranlikta} />
      </Ayraclar>
      {kutular ? <>{createPortal(islemParcasi, kutular.islem)}{createPortal(yazmaParcasi, kutular.yazma)}</> : null}
      </>
    );
  };

  return (
    <div className="kitap-oyun" data-testid="app-session" data-kitap-telefon="a" {...kokNitelikleri(tema, ayar)}>
      {hikaye(sayfala)}
    </div>
  );
}
