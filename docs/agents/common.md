# Ortak çalışma kuralları (plan brifleri için tek kaynak)

Biten game.py bölme planlarından (Plan 3-6) çıkan süreç dersleri. Her yeni plan brifi bunları yeniden yazmaz, bu dosyaya işaret eder. Kaynak borç satırları: D-455, D-457, D-460, D-479, D-481, D-482, D-491.

## Komut ve koşu hijyeni (D-455, D-481)

- `bash -c` ve `bash -lc` yok, salt okunur ya da boş olsa bile (CLAUDE.md kuralı). Bekleme döngüsü ayrı bir betik dosyasından koşar.
- Ayrık (arka plan) başlatma PowerShell aracından yazılmaz; araç `>` karakterini kendisi ayrıştırır ve hiçbir şey başlamaz. Biçim bir Git Bash komut satırıdır.
- `python3 -` heredoc'u Windows python taslağında asılabilir; betik dosyasına yazıp `python <dosya>` çalıştır.
- Her bekleme döngüsünün üst süresi vardır. Bash aracı yaklaşık 180 s sonra ön plan çağrısını arka plana alır; döngüler buna göre kısa tutulur. Oturum ve dilim sonunda açık `bash`/`sleep` süreçlerine bakılır.
- Ekilen (dikilen) bir motor dosyası geri konunca `git restore --staged <dosya>` çalışır ve `git status --short` boş olmalıdır; `slot.sh` ekilen dosyayı sahneye alır, dizin ekimi tutabilir.
- Tek seferlik denetim çıktıları (sayımlar, `RESULT` satırları) `tee` ile ham `.out` dosyasına yazılır ve deftere o dosya adıyla bağlanır; çıktı filtresi `RESULT` satırını kesmemelidir.
- Bir betikte `rc=$?` bir boru sonrası okunmaz; `${PIPESTATUS[0]}` kullanılır.
- WSL içinde dikey çizgili desenle `pgrep -af` komut satırından değil, ledger betiğinden koşar (desen WSL kabuğunda yeniden ayrıştırılır).
- İki "yarı" ajanı aynı anda gönderilmez; tek paket kuralı yalnız `.out` el sıkışmasıyla korunur. Hedefli koşu, kapıdan ("geçti" kararı) önce koşulmaz.
- Taban adımı gürültü kümelerini hesaplar (D-469 b).

## Tam paket ve ölçüm (D-491)

- Taban ve kapı tam paketleri aynı yüksüz koşulda alınır: koşu sırasında paralel SLOT 2 koşusu yok. Başlangıç yükünün yanında koşu ortası yük satırı da yazılır.
- Bayrak açık koşu bayrak kapalıdan yavaştır (Plan 6: yaklaşık 1 900 s açık, 1 730 s kapalı); hız sınırları bayrak başına ayrı okunur.

## Prova ve sınav (D-479, D-482)

- Bir planın provası statik adımda bütün `ENGINE_SET` ve `NEIGHBOURS` koşar, yalnız seçili bir kısmı değil.
- Sınav ya da bölme çapında yeniden denetim koşan plan: metin, tutulan işlev değişiminden sonra güncellenir; yakalama biçimi içe aktarılamıyorsa 4b biçimi kullanılır; M7 el çifti yalnız `_PART_MODULES`'e modül ekleyen toplu taşımada kullanılır; iz için `-L :<ad>:` biçimi (`-L '/^def <ad>(/,+1:<dosya>'` yalnız iki satır okur).

## Yazım kuralları (D-457, D-460)

- Hız kazancı ölçümle değil mekanizmayla kanıtlıysa metin bunu söyler (Plan 4 Görev 1: A/B `p4t1` 1.0056, kümülatif 1.0183 -> 1.0009 gürültü sınırında; kazanç `HOOK_CALLS_PER_TURN` 3050.7 -> 0.0 ve prova 0.9928 ile dayanır). Ölçülmüş yüzde hızlanma iddia edilmez.
- Bir ağaç adı ile commit ağacı farklıysa ifade düzeltilir: Plan 4 `task-1-report.md` Adım 5'teki "80adfbda sonra 77e03670" doğrusu e728ca5b'dir; tek fark `docs/agents/onay-listesi-20261115.md` +7 satır, `ai-dnd/` aynı, hız kanıtı geçerli.
