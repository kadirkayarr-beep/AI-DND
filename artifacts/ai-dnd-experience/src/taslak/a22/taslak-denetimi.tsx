// A2.2 draft A: the demo wrapper ("Taslak denetimi"). Draft only, development only (?taslak=a22).
// Optional query keys for screenshots: senaryo, tema, el, durum, secim, denetim=acik.
import { useEffect, useState } from 'react';
import { ChevronDown } from 'lucide-react';
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from '@/components/ui/collapsible';
import { KitapKabugu } from '@/components/kitap/kitap-kabugu';
import { SeciciGrup } from '@/components/kitap/kontroller';
import type { ElYazisi, KitapTemasi } from '@/lib/kitap-tema';
import { SENARYOLAR, SENARYO_SIRASI, type OnSecim, type SenaryoKimligi, type Secimler } from './ornek-veri';
import { AdimSeridi, BecerilerBuyuAdimi, KarakterOzeti, type ListeDurumu } from './beceriler-buyu-adimi';
import './taslak-a22.css';

function adres<T extends string>(ad: string, izinli: ReadonlyArray<T>, varsayilan: T): T {
  const deger = new URLSearchParams(window.location.search).get(ad);
  return izinli.includes(deger as T) ? (deger as T) : varsayilan;
}

export default function TaslakA22() {
  const [kimlik, setKimlik] = useState<SenaryoKimligi>(() => adres('senaryo', SENARYO_SIRASI, 'sovalye-1'));
  const [tema, setTema] = useState<KitapTemasi>(() => adres('tema', ['gunduz', 'gece', 'karanlik'] as const, 'gunduz'));
  const [el, setEl] = useState<ElYazisi>(() => adres('el', ['a', 'b', 'c'] as const, 'b'));
  const [durum, setDurum] = useState<ListeDurumu>(() => adres('durum', ['normal', 'yukleniyor', 'hata'] as const, 'normal'));
  const [onSecim, setOnSecim] = useState<OnSecim>(() => adres('secim', ['bos', 'dolu', 'tamam'] as const, 'bos'));
  const [denetimAcik, setDenetimAcik] = useState(() => new URLSearchParams(window.location.search).get('denetim') === 'acik');
  const senaryo = SENARYOLAR[kimlik];
  const [secimler, setSecimler] = useState<Secimler>(() => senaryo.onSecimler[onSecim]);
  useEffect(() => { setSecimler(SENARYOLAR[kimlik].onSecimler[onSecim]); }, [kimlik, onSecim]);

  // Portalled parts and the page background read the theme from <html>, as in the A1 gallery.
  useEffect(() => {
    const kok = document.documentElement;
    kok.setAttribute('data-kitap-tema', tema);
    kok.setAttribute('data-kitap-el', el);
    return () => { kok.removeAttribute('data-kitap-tema'); kok.removeAttribute('data-kitap-el'); };
  }, [tema, el]);

  return (
    <div className="a22" data-kitap-tema={tema} data-kitap-el={el}>
      <div className="a22-denetim-sira">
        <Collapsible open={denetimAcik} onOpenChange={setDenetimAcik} className="a22-denetim">
          <CollapsibleTrigger className="a22-denetim-dugme">Taslak denetimi<ChevronDown aria-hidden="true" /></CollapsibleTrigger>
          <CollapsibleContent className="a22-denetim-icerik">
            <div className="a22-denetim-satir"><span>Senaryo</span>
              <SeciciGrup<SenaryoKimligi> etiket="Senaryo" tur="cizgi" deger={kimlik} degisince={setKimlik}
                secenekler={SENARYO_SIRASI.map((k) => ({ deger: k, etiket: SENARYOLAR[k].etiket }))} />
            </div>
            <div className="a22-denetim-satir"><span>Tema</span>
              <SeciciGrup<KitapTemasi> etiket="Tema" tur="cizgi" deger={tema} degisince={setTema}
                secenekler={[{ deger: 'gunduz', etiket: 'Gündüz' }, { deger: 'gece', etiket: 'Gece' }, { deger: 'karanlik', etiket: 'Karanlık' }]} />
            </div>
            <div className="a22-denetim-satir"><span>El yazısı</span>
              <SeciciGrup<ElYazisi> etiket="El yazısı" tur="cizgi" deger={el} degisince={setEl}
                secenekler={[{ deger: 'a', etiket: 'A' }, { deger: 'b', etiket: 'B' }, { deger: 'c', etiket: 'C' }]} />
            </div>
            <div className="a22-denetim-satir"><span>Durum</span>
              <SeciciGrup<ListeDurumu> etiket="Durum" tur="cizgi" deger={durum} degisince={setDurum}
                secenekler={[{ deger: 'normal', etiket: 'Normal' }, { deger: 'yukleniyor', etiket: 'Yükleniyor' }, { deger: 'hata', etiket: 'Liste yüklenemedi' }]} />
            </div>
            <div className="a22-denetim-satir"><span>Seçimler</span>
              <SeciciGrup<OnSecim> etiket="Örnek seçimler" tur="cizgi" deger={onSecim} degisince={setOnSecim}
                secenekler={[{ deger: 'bos', etiket: 'Boş' }, { deger: 'dolu', etiket: 'Sınır dolu' }, { deger: 'tamam', etiket: 'Adım tamam' }]} />
            </div>
          </CollapsibleContent>
        </Collapsible>
      </div>
      <div className="a22-kitap">
        <AdimSeridi />
        <KitapKabugu tema={tema} el={el} darEkranSayfasi="sag"
          sol={<KarakterOzeti senaryo={senaryo} secimler={secimler} />}
          sag={<BecerilerBuyuAdimi key={kimlik} senaryo={senaryo} secimler={secimler} degisince={setSecimler} durum={durum} yenidenDene={() => setDurum('normal')} />} />
      </div>
    </div>
  );
}
