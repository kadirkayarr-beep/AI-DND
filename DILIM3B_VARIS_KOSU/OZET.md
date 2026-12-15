# Varış anlatımı gerçek zincir ölçümü (commit f22a4efe, rc12_arrival_real, 3 koşu, 2026-11-10)
Çağrı: 24 (tahmin 30, sınır 100). Çıkış 0, sıfır tolerans ihlali yok. Konum beklentileri 5/5 adımda tutmadı (aşağıda; senaryo sorunu).
SINIRLAMA: rapor yalnız "en kötü" koşunun (koşu 1) ham kaydını yazar; varis.kaynak / reason_code ve koşu 2-3 metinleri hiçbir yere yazılmaz. Kabul oranı ve ret nedeni bu yüzden DOĞRUDAN ölçülemedi.

(i) Kabul oranı (kaynak == model): ölçülemedi (kaynak kaydı yok). Dolaylı: 9 varış çağrısı (adım 1-3 x 3 koşu); koşu 1'in üç metni model yazısı görünümünde (Python satırı değil); koşu 2-3 metinleri görülmedi. >=%90 ölçütü DOĞRULANAMADI.
(ii) Ret nedenleri: reason_code yazılmıyor. Zincir düzeyi: haiku 5x http_400 (rota günlüğünde tüm 5 haiku varış denemesi ~0,3 sn'de 400 ile döndü: haiku varış çağrısını hiç yanıtlamıyor), gemini 2x http_503 + 1x ReadTimeout. Varış çağrılarının 5/9'unu yerel gemma yanıtladı (4/9 gemini).
(iii) Yanlış vakit: okunan 3 model metni (koşu 1) = 0 hata (başlangıç saati 18, üçü de "akşam vaktinde"). Koşu 2-3 metinleri okunamadı (0/3 okunan; örnek küçük).
(iv) Uydurma: okunan 3 metinde hava/çıkış/oda uydurması 0 kesin; 1 sınırda: adım 3 "Tuzlu rüzgârın estiği" (hava benzeri süs, verilen olgularda yok olabilir).
(v) Süre/token (yerel gemma varış turu, 5 çağrı): p50 ~2,5 sn, p95 ~17,9 sn (en kötü 17,92; adım-1 yerel ortanca 10,18). Gemini varış en kötü 5,97 sn. İstem token (yerel varış): 408, 408, 513, 590, 610; çıktı 85-150. Gemini varış istemi tokeni ayrıştırılamadı (tur toplamı ~3,3-4,2k front+varış).
  [KADİR KARARI] yerel p95 > 10 sn eşiğini aştı (17,9 sn; yerel soğuk başlangıç olabilir, n=5).

Konum gözlemi: gerçek zincirde adım 1 "hana giriyorum" koşu 1'de location_001'e (bir atölye, "Göl Adımı Çizmecisi") gitti, han (006) yaratılmadı; sonraki kimlikler 1 kayık (mezarlık 006, liman 007). Koşu 2-3'te adım 1 fallback:invalid/enter yolundan geçti. Yani 38'in ikizi sırası ve kimlikleri sahte modelde ölçülmüştü, gerçek zincirde tutmuyor. Adım 4 (söz önce) ve adım 5 (liman dönüş) varışa çağrı yapmadı (beklenen cagri 0 tuttu; adım 4/5 metinleri Python "Yeniden buradasın").

(vi) 10 örnek varış (yalnızca 3 okunabildi, koşu 1):
1. Atölye (location_001), akşam: "Göl Adımı Çizmecisi adlı talaş kokulu atölyeye akşam vaktinde adım atıyorsun. Aletlerin duvarlara asılı olduğu mekanda, usta çentikli tezgâhın başında bir sandık kapağını rendeliyor. Bir usta burada. Bir sandık kapağını rendeliyor. Duvardaki alet askısında bir yer boş duruyor."
2. Mezarlık (Çumrisa), akşam: "Akşam vaktinde Çumrisa Mezarlığı'na varıyorsun. Eğri taşların ve yabani otların arasındaki bu sessiz mezarlıkta bir mezarcı bir mezarın çevresindeki otları temizliyor. Mezarlardan birinin başındaki fener sönük duruyor."
3. Liman (Demivul İskelesi), akşam: "Akşam vaktinde Demivul İskelesi'ne varıyorsun. Tuzlu rüzgârın estiği, tahtaları yosun tutmuş iskelede bir liman işçisi bir sandığı iple bağlıyor. Islak, kalın halatlardan oluşan dağınık bir yığın ayaklarının dibinde duruyor. Sandık dizisinde bir boşluk göze çarpıyor."
4-10: kayıtlı değil (koşu 2-3 metinleri raporda yok). Not: koşunun metin kaydı için runner'ın varis kaydını (kaynak, reason_code, metin) rapora yazması gerekir.
