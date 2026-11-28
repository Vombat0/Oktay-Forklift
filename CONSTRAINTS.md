# Constraints — ASN Özel Forklift Servis

Son gözden geçirme: 2026-11-28

Bu dosya projenin "yayına hazır" çıtasını tanımlar. Bir ajan veya geliştirici
kod yazmadan önce bunu okur. **Bu dosyayı bir değişikliği geçirmek için
gevşetmeyin.**

Proje tipi: Statik HTML/CSS sitesi (Tailwind derlemesiyle), Cloudflare Workers
Static Assets üzerinde yayınlanır. Sunucu kodu, veritabanı veya kimlik doğrulama
yoktur. Beklenen yük: ayda birkaç bin ziyaret, form gönderimi ayda 5–50.

---

## Zemin kuralları (her zaman, kurulum gerektirmez)

- Kaynak kodda sır/anahtar bulunmaz (Web3Forms access key istisnadır: Web3Forms
  bunu **public client-side key** olarak tasarlar, gizli değildir).
- **Ziyaretçiye görünen yer tutucu bırakılmaz.** `TODO`, `XXX`, `VERGI-NO`,
  `[AÇIK ADRES]`, `ornek-alan-adi.com` gibi dizeler canlıya çıkamaz.
- Sessizce yutulan hata olmaz: `catch {}` boş bırakılmaz, en az bir log veya
  kullanıcıya görünür geri bildirim olur.
- Test silinmez veya `skip` eklenmez gerekçesiz.
- Bu dosya, bir değişikliği geçirmek için zayıflatılmaz.

---

## Sayısal kısıtlar

| Boyut | Kural | Kontrol | Nerede çalışır |
|---|---|---|---|
| Yer tutucu | 0 adet (canlıda) | `grep -rnE "TODO\|XXX\|VERGI-(NO\|DAIRESI)\|ornek-alan-adi" *.html` | her commit |
| URL tutarlılığı | `canonical` = servis edilen URL = sitemap URL | manuel + `curl` | her yayın |
| Erişilebilirlik | Her sayfada tam 1 `<h1>`, `<main>`, `.skip-link` | `grep -c` | her commit |
| Erişilebilirlik | Kritik/ciddi axe ihlali = 0 | axe-core (kurulum gerekli) | yayın öncesi |
| HTML ağırlığı | `index.html` ≤ 250 KB (gzip ≤ 50 KB) | `gzip -c index.html \| wc -c` | her commit |
| CSS ağırlığı | `assets/styles.css` ≤ 40 KB (gzip ≤ 10 KB) | `gzip -c assets/styles.css \| wc -c` | her commit |
| JS sözdizimi | 0 hata | `node --check` (her inline blok) | her commit |
| JSON-LD | Her blok geçerli JSON + şema kurallarına uygun | `json.loads()` | her commit |
| Kırık link | 0 (dahili) | `curl` 200 kontrolü | yayın öncesi |
| Form kanalı | En az 2 bağımsız kanal çalışır | manuel test | her yayın |

Ek: **CSS derlemesi zorunlu.** HTML'de yeni bir Tailwind sınıfı kullanıldıysa
`npm run build:css` çalıştırılıp `assets/styles.css` commit'lenmelidir.
Cloudflare build yapmadığı için bu adım otomatik değildir.

---

## Ölçülen (henüz zorunlu değil)

| Metrik | Bugün | Yön |
|---|---|---|
| index.html (gzip) | 44.9 KB | artmamalı |
| styles.css (gzip) | 6.9 KB | artmamalı |
| Toplam sayfa isteği | ~8 | artmamalı |
| Inline SVG adedi | 69 | azaltılabilir (sprite) |

---

## Bilinen istisnalar

| ID | Kural | Yol | Gerekçe | Bitiş |
|---|---|---|---|---|
| E1 | Web3Forms access key kaynakta | `index.html:ASN_WEB3FORMS_KEY` | Servisin tasarımı gereği public key; sunucu tarafı doğrulama ücretsiz planda yok | kalıcı |
| E2 | GA4 ID placeholder | `index.html` | Measurement ID henüz alınmadı; kod placeholder'da sessizce devre dışı kalır | 2026-12-31 |

---

## Yayın öncesi kontrol listesi (elle)

```
[ ] npm run build:css çalıştırıldı ve assets/styles.css commit'lendi
[ ] Yer tutucu taraması temiz
[ ] Tüm sayfalar 200 dönüyor
[ ] canonical = gerçek URL (temiz URL, .html yok)
[ ] sitemap.xml güncel ve lastmod doğru
[ ] Form gönderimi test edildi (mail geldi)
[ ] Mobil (390px) ve masaüstü (1440px) görünüm kontrol edildi
[ ] Açık + koyu tema kontrol edildi
```
