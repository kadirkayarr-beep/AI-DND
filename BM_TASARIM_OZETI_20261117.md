# BM "önce model" — tasarım özeti (17 Kasım 2026)

Belgeler: `ai-dnd/docs/superpowers/specs/2026-11-17-bm-once-model-design.md` ve `ai-dnd/docs/superpowers/plans/2026-11-17-bm-once-model.md` (dal `task/bm-once-model-20261117`, push yok).

Sorun: konuşmada model cümleni hiç okumuyor; kelime kalıpları karar veriyor (son oyunda 28 hamlenin 11'i hazır cümle). Kodda bulunan kökler: B1 iş kapısı "işten bahsediyor" kararını kelimeyle veriyor; B3 günlük, NPC yalnız yerin adını söyleyince o yerdeki başka bir işi "duyuldu" sayıyor; B4/B6 NPC'ye saat ve varış sahnesi hiç gitmiyor; "Nivrek burada; tezgâhı açık." satıcıya "?"li her soruda basılıyor; "Dorin. Tamam." hazır havuzdan.

Yaklaşımlar:
- A (önerim): konuşmadaki her cümleyi önce model okur; eski kalıplar yalnız model cevap vermezse çalışır. Tur başına yine en çok 2 çağrı. Bedel: bu turlar yerel modelde ~10 sn, bulutta ~2 sn uzar (tahmin).
- B: konuşma modeli hem okur hem konuşur (1 çağrı). Ret: iş/para kararı konuşmadan önce yazılamıyor; ya kelime listesi kalır ya eski "sonradan düzelt" hatası döner.
- C: yalnız kalıp tetiklenince model onaylar. Ucuz ama kalıplar karar vermeye devam eder; B1 türü yanlışları kaçırır.
Neden A: K37'yi birebir karşılıyor, B1'i kökünden çözüyor, 2 çağrı sınırına sığıyor.

Hepsinde ortak: NPC'ye saat, varış sahnesi, kendi söylediği söylenti ve kendi açtığı iş gider; günlük yalnız gerçekten söyleneni yazar; tur kaydı "hazır satırla biten hamle" oranını ölçer.

Plan: 12 görev. 4'ü aynı anda (ayrı worktree) başlar, gerisi sırayla. Para/kayıt/Geri Al'a dokunan 3 görev (iş kapısı, sahne kaydı, günlük) Opus ile bağımsız incelenir; sonda bütün dal Opus incelemesi.
Süre tahmini: 10-14 saat ajan işi (paralelle ~1 gün). Token tahmini: 4-6 milyon (tahmin, ölçülmedi).

Senin kararların (her biri evet/hayır):
1. A yaklaşımı (konuşma turları yerelde ~10 sn uzar) onaylıyor musun?
2. B7: kasabadan çıkarken uyarı söylensin ama yürüyüş aynı turda sürsün mü?
3. NPC'ye senin gördüğün varış anlatımı (en çok 600 harf) verilsin mi?
4. Günlükteki genel "Söylediklerin konuşmada duyuldu." satırı kaldırılsın mı?
5. Sonraki oyunda hedef: hazır satırla biten hamle (para/zar/kural hariç) en çok %10 olsun mu?

Doğrulamadıklarım: B1'de tam hangi kelimenin tetiklediği, B2'de söylentinin neden eksik kaldığı, B5'in kökü, süre ve token rakamları. Test koşmadım; yalnız kod okudum.
