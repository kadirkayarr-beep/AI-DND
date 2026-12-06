// A2.6, A2.8: the play screen as the open book (target images 01, 03, 08, 11). The bookmarks house the existing
// panels; the story's parts (action area, transcript, writing field) come from StoryColumn through `hikaye`, which
// hands them back to `sayfala` so they land on the pages of this book.
import { useEffect, useRef, useState, type ReactNode } from 'react';
import { createPortal } from 'react-dom';
import { Clock, House, Moon, RefreshCw, Save, Sun } from 'lucide-react';
import type { GameState } from '@workspace/api-client-react';
import { TabsContent } from '@/components/ui/tabs';
import { Ayraclar, KitapKabugu } from '@/components/kitap/kitap-kabugu';
import { AyarCarki, type ArayuzDegeri } from '@/components/kitap/arayuz-ayarlari';
import { BolumBasligi, KitapDugme } from '@/components/kitap/kontroller';
import { DurumSeridi, KayitBildirimi, type KayitDurumu } from '@/components/kitap/gostergeler';
import { OkumaAyarlari } from '@/components/appearance-settings-panel';
import { useAppearance } from '@/components/appearance-provider';
import { CampaignDate } from '@/components/campaign-context-panel';
import { useIsMobile } from '@/hooks/use-mobile';
import { hikayeSaati, kokNitelikleri, useKitapAyar, useKitapKok } from '@/lib/kitap-ayar';
import { hikayeTekAkista, kitapTemasi } from '@/lib/kitap-tema';
import './kitap-oyun.css';

const AYRACLAR = [
  { deger: 'hikaye', etiket: 'Hikâye' }, { deger: 'karakter', etiket: 'Karakter' }, { deger: 'canta', etiket: 'Çanta' },
  { deger: 'dunya', etiket: 'Dünya' }, { deger: 'gunluk', etiket: 'Günlük' },
];

/** What StoryColumn hands to the book: the action area (cards, notices), the transcript and the writing field. */
export interface HikayeParcalari { islem: ReactNode; akis: ReactNode; yazma: ReactNode }

export function KitapOyun({ state, hikaye, karakter, canta, dunya, gunluk, sonHamle, kaydet, kaydediliyor, kayit, kayitKapat, anaEkran }: {
  state: GameState;
  hikaye: (sayfala: (parcalar: HikayeParcalari) => ReactNode) => ReactNode;
  karakter: ReactNode;
  canta: ReactNode;
  /** hikayeyeDon: back to the story with the writing field focused (a drafted move from the Dünya page). */
  dunya: (hikayeyeDon: () => void) => ReactNode;
  gunluk: ReactNode;
  /** The last turn's receipt and undo row, at the end of the action area. */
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
  // The action area and the writing field keep one tree position on every bookmark and layout: they render through a
  // portal into one box, and the box moves to the page the layout needs. Moving the box moves the DOM only, so the
  // cards keep their picks (level up, shop, spell preparation) and the composer keeps its draft. On the server there is
  // no box: the parts render in place.
  const [kutu] = useState(() => (typeof document === 'undefined' ? null : document.createElement('div')));
  if (kutu) kutu.className = 'kitap-hikaye-parcalari';
  const yuva = (yer: 'sol' | 'sag', yerinde: ReactNode) => (
    <div className="kitap-hikaye-yuva" data-yer={yer} ref={(el) => { if (el && kutu && kutu.parentNode !== el) el.appendChild(kutu); }}>
      {kutu ? null : yerinde}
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
  // result shows there beside them, not on the desk behind the sheet.
  const kayitBildirimi = <KayitBildirimi durum={kayit.durum} kimlik={kayit.kimlik} kapat={kayitKapat} tekrar={kaydet} />;
  const masa = (
    <>
      {saatDugmesi}
      <AyarCarki deger={ayar} degisince={ayarDegis} dokuAnahtari={false} alttan={darEkran}>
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
      {/* Slot candles need the slot maximum, which the engine does not send (only the slots left): none are drawn. */}
      <DurumSeridi seviyeler={[]} can={character.current_hp} enCok={character.max_hp} basHarf={character.name.charAt(0)} />
    </span>
  );
  const tarih = <span data-testid="text-neutral-atmosphere"><CampaignDate state={state} /></span>;
  const solBaslik = (
    <BolumBasligi yan={tekAkis ? <span className="kitap-bolum-yan-sira">{tarih}{durumSeridi}</span> : tarih}>
      <span data-testid="header-location">{state.locations[state.location]?.name ?? 'Konum ayrıntıları henüz görünmüyor.'}</span>
    </BolumBasligi>
  );
  const sagBaslik = <BolumBasligi yan={durumSeridi}><span className="kitap-kucuk-bas">{`${character.name}, ${character.level}. seviye`}</span></BolumBasligi>;
  // The page number is the turn count, once: on the right page, or on the one page the phone shows.
  const sayfaNo = <p className="kitap-sayfa-no">{state.turn_index}</p>;
  const noSolda = darEkran && ayrac === 'hikaye';
  const paneller: ReadonlyArray<[string, ReactNode]> = [['karakter', karakter], ['canta', canta], ['dunya', dunya(hikayeyeDon)], ['gunluk', gunluk]];

  const sayfala = ({ islem, akis, yazma }: HikayeParcalari) => {
    const parcalar = <><div className="kitap-islem-alani" data-testid="kitap-islem-alani">{islem}{sonHamle}</div>{yazma}</>;
    // The transcript keeps its place on the left page in both layouts, so a bookmark change never rebuilds it (T5).
    const sol = (
      <div className="kitap-oyun-sayfa" data-testid="kitap-sol-sayfa">
        {solBaslik}
        <div className="kitap-oyun-akis">{akis}</div>
        {tekAkis ? yuva('sol', parcalar) : null}
        {noSolda ? sayfaNo : null}
      </div>
    );
    const sag = (
      <div className="kitap-oyun-sayfa" data-testid="kitap-sag-sayfa">
        <TabsContent value="hikaye" className="kitap-ayrac-icerik" data-testid="kitap-ayrac-hikaye">
          {tekAkis ? null : <>{sagBaslik}{yuva('sag', parcalar)}</>}
        </TabsContent>
        {paneller.map(([deger, icerik]) => (
          <TabsContent key={deger} value={deger} className="kitap-ayrac-icerik" data-testid={`kitap-ayrac-${deger}`}>
            <div className="kitap-oyun-panel">{icerik}</div>
          </TabsContent>
        ))}
        {noSolda ? null : sayfaNo}
      </div>
    );
    return (
      <>
      <Ayraclar deger={ayrac} degisince={setAyrac} ayraclar={AYRACLAR} masa={masa} masaSonra={darEkran}>
        <KitapKabugu tema={tema} el={ayar.el} boy={ayar.boy} efektKapali={ayar.efektKapali} sol={sol} sag={sag}
          darEkranSayfasi={ayrac === 'hikaye' ? 'sol' : 'sag'} lambaKaranlikta={ayar.lambaKaranlikta} />
      </Ayraclar>
      {kutu ? createPortal(parcalar, kutu) : null}
      </>
    );
  };

  return (
    <div className="kitap-oyun" data-testid="app-session" data-kitap-telefon="a" {...kokNitelikleri(tema, ayar)}>
      {hikaye(sayfala)}
    </div>
  );
}
