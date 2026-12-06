import { useAppearance } from '@/components/appearance-provider';
import { Anahtar, SeciciGrup } from '@/components/kitap/kontroller';
import type { EffectsLevel, InkRevealSpeed } from '@/lib/appearance-settings';

const EFEKTLER: ReadonlyArray<{ deger: EffectsLevel; etiket: string }> = [
  { deger: 'off', etiket: 'Kapalı' },
  { deger: 'low', etiket: 'Az' },
  { deger: 'full', etiket: 'Tam' },
];

const MUREKKEP_HIZLARI: ReadonlyArray<{ deger: InkRevealSpeed; etiket: string }> = [
  { deger: 'slow', etiket: 'Yavaş' },
  { deger: 'normal', etiket: 'Normal' },
  { deger: 'fast', etiket: 'Hızlı' },
  { deger: 'instant', etiket: 'Anında' },
];

/*
 * "Okuma" under "Arayüz" in the book settings: the appearance store's settings that something still reads, on kit
 * controls. The old Gece/Gündüz/Sistem choice is Arayüz's Görünüm now; the story font size is Arayüz's Yazı boyu.
 * Dice set, health gauge, spell-slot style and font scale have no consumer yet, so they have no control here.
 */
export function OkumaAyarlari() {
  const { settings, setSetting } = useAppearance();
  return (
    <section className="kitap-arayuz kitap-okuma" aria-labelledby="kitap-okuma-baslik">
      <h2 id="kitap-okuma-baslik" className="kitap-arayuz-baslik">Okuma</h2>
      <p className="kitap-etiket">Efekt seviyesi</p>
      <SeciciGrup etiket="Efekt seviyesi" deger={settings.effectsLevel} degisince={(v) => setSetting('effectsLevel', v)} secenekler={EFEKTLER} />
      <p className="kitap-etiket">Hareketi azalt ayarı sistemden okunur; açıksa efektleri sınırlar.</p>
      <p className="kitap-etiket">Mürekkep belirme hızı</p>
      <SeciciGrup etiket="Mürekkep belirme hızı" deger={settings.inkRevealSpeed} degisince={(v) => setSetting('inkRevealSpeed', v)} secenekler={MUREKKEP_HIZLARI} />
      <Anahtar etiket="Yüksek kontrast" acik={settings.highContrast} degisince={(v) => setSetting('highContrast', v)} />
      <Anahtar etiket="Disleksi dostu yazı tipi" acik={settings.dyslexiaFont} degisince={(v) => setSetting('dyslexiaFont', v)} />
      <Anahtar etiket="Ana menü müziği" acik={settings.menuMusic} degisince={(v) => setSetting('menuMusic', v)} />
    </section>
  );
}
