import { useRef, useState, type ReactNode } from 'react';
import { SlidersHorizontal } from 'lucide-react';
import { Popover, PopoverContent, PopoverTrigger } from '@/components/ui/popover';
import { Anahtar, KitapDugme, Pencere, SeciciGrup } from '@/components/kitap/kontroller';
import {
  EL_YAZISI_SECENEKLERI, GORUNUM_SECENEKLERI, SAYFA_DUZENI_SECENEKLERI, YAZI_BOYU_SECENEKLERI,
  type ElYazisi, type GorunumSecimi, type SayfaDuzeni, type YaziBoyu,
} from '@/lib/kitap-tema';
import './kitap.css';

/** lambaKaranlikta: G10, the reading lamp in the dark theme too; efektKapali: paper and cloth texture off. */
export interface ArayuzDegeri { gorunum: GorunumSecimi; duzen: SayfaDuzeni; el: ElYazisi; boy: YaziBoyu; lambaKaranlikta: boolean; efektKapali: boolean }

/**
 * The "Arayüz" section of the settings (T3): appearance, page layout, hand, text size, lamp and texture (ui-polish 9).
 * dokuAnahtari: the game derives the texture from the effects level (Okuma), so it hides this switch there.
 */
export function ArayuzAyarlari({ deger, degisince, dokuAnahtari = true }: { deger: ArayuzDegeri; degisince: (d: ArayuzDegeri) => void; dokuAnahtari?: boolean }) {
  const el = EL_YAZISI_SECENEKLERI.map((s) => ({ ...s, etiket: <span className="kitap-el-ornek" data-kitap-el={s.deger}>{s.etiket}</span>, ad: `${s.etiket}, ${s.ad}` }));
  return (
    <section className="kitap-arayuz" aria-labelledby="kitap-arayuz-baslik">
      <h2 id="kitap-arayuz-baslik" className="kitap-arayuz-baslik">Arayüz</h2>
      <p className="kitap-etiket">Görünüm</p>
      <SeciciGrup etiket="Görünüm" deger={deger.gorunum} degisince={(gorunum) => degisince({ ...deger, gorunum })} secenekler={GORUNUM_SECENEKLERI} className="kitap-secici-gorunum" />
      <p className="kitap-etiket">Sayfa düzeni</p>
      <SeciciGrup etiket="Sayfa düzeni" deger={deger.duzen} degisince={(duzen) => degisince({ ...deger, duzen })} secenekler={SAYFA_DUZENI_SECENEKLERI} />
      <p className="kitap-etiket">El yazısı</p>
      <SeciciGrup etiket="El yazısı" deger={deger.el} degisince={(e) => degisince({ ...deger, el: e })} secenekler={el} />
      <p className="kitap-etiket">Yazı boyu</p>
      <SeciciGrup etiket="Yazı boyu" deger={deger.boy} degisince={(boy) => degisince({ ...deger, boy })} secenekler={YAZI_BOYU_SECENEKLERI} />
      <Anahtar etiket="Karanlık temada okuma lambası" acik={deger.lambaKaranlikta} degisince={(lambaKaranlikta) => degisince({ ...deger, lambaKaranlikta })} />
      {dokuAnahtari ? <Anahtar etiket="Kâğıt dokusu" acik={!deger.efektKapali} degisince={(v) => degisince({ ...deger, efektKapali: !v })} /> : null}
    </section>
  );
}

/**
 * Settings wheel on the desk: a small window under the button (popover.tsx; A0-5). alttan: on the phone the settings
 * open as a sheet from the bottom of the screen instead (A0-5); kapaninca runs when that sheet closes. children: further
 * sections under "Arayüz".
 */
export function AyarCarki({ deger, degisince, dokuAnahtari, alttan = false, kapaninca, children }: {
  deger: ArayuzDegeri; degisince: (d: ArayuzDegeri) => void; dokuAnahtari?: boolean; alttan?: boolean; kapaninca?: () => void; children?: ReactNode;
}) {
  const [acik, setAcik] = useState(false);
  // The sheet has no trigger of its own: it hands focus back to the button that opened it.
  const acanDugme = useRef<HTMLElement | null>(null);
  const dugme = (
    <KitapDugme tur="masa" onClick={alttan ? (olay) => { acanDugme.current = olay.currentTarget; setAcik(true); } : undefined}>
      <SlidersHorizontal aria-hidden="true" /><span className="kitap-dar-gizli">Ayarlar</span>
    </KitapDugme>
  );
  const icerik = <><ArayuzAyarlari deger={deger} degisince={degisince} dokuAnahtari={dokuAnahtari} />{children}</>;
  if (alttan) {
    return (
      <>
        {dugme}
        <Pencere acik={acik} degisince={(v) => { setAcik(v); if (!v) kapaninca?.(); }} baslik="Ayarlar" className="kitap-pencere-alt" kapaninca={(olay) => { olay.preventDefault(); acanDugme.current?.focus(); }}>{icerik}</Pencere>
      </>
    );
  }
  return (
    <Popover>
      <PopoverTrigger asChild>{dugme}</PopoverTrigger>
      <PopoverContent align="start" sideOffset={6} className="kitap-pusula">{icerik}</PopoverContent>
    </Popover>
  );
}
