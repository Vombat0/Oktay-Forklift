#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ASN Özel Forklift Servis — hizmet ve bölge sayfası jeneratörü.
hakkinda.html'den kabuk (head/header/footer) alır, her sayfa için
özgün içerik + canonical + OG + JSON-LD üretir.

Kullanım:  python3 tools/sayfa-uret.py
"""
import re, os, json, html
from urllib.parse import quote

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KAYNAK = os.path.join(KOK, 'hakkinda.html')
DOM = 'https://asnforkliftservis.com.tr'
CSS_VER = '20261129a'

src = open(KAYNAK, encoding='utf-8').read()

bas_taraf = src[:src.index('<head>')]  # <!DOCTYPE html> + <html ...> açılışı

# ─── Kabuk parçalarını çıkar ────────────────────────────────────────────────
bas_taraf = src[:src.index('<head>')]  # <!DOCTYPE html> + <html ...> açılışı
head_full = src[src.index('<head>'):src.index('</head>')]
body_start = src.index('<body')
body_open = src[body_start:src.index('>', body_start) + 1]
header_blok = src[src.index('    <!-- ÜST BAR'):src.index('    </header>') + len('    </header>')]
footer_blok = src[src.index('    <!-- Sade footer -->'):src.index('    </footer>') + len('    </footer>')]
tema_script = src[src.index('    <script>\n        /* Tema sistemi'):src.rindex('</body>')]


def head_uret(title, desc, canonical, og_image_alt):
    """hakkinda.html head'ini alıp title/desc/canonical/OG'yi değiştirir."""
    h = head_full
    h = h.replace('assets/styles.css?v=20261128g', f'assets/styles.css?v={CSS_VER}')
    t_html = title.replace('&', '&amp;')  # HTML bağlamında kaçırılmış başlık
    h = re.sub(r'<title>.*?</title>', f'<title>{t_html}</title>', h, flags=re.S)
    h = re.sub(r'<meta name="description" content="[^"]*">',
               f'<meta name="description" content="{desc}">', h, count=1)
    h = re.sub(r'<link rel="canonical" href="[^"]*">',
               f'<link rel="canonical" href="{canonical}">', h, count=1)
    h = re.sub(r'<meta property="og:title" content="[^"]*">',
               f'<meta property="og:title" content="{t_html}">', h, count=1)
    h = re.sub(r'<meta property="og:description" content="[^"]*">',
               f'<meta property="og:description" content="{desc}">', h, count=1)
    h = re.sub(r'<meta property="og:url" content="[^"]*">',
               f'<meta property="og:url" content="{canonical}">', h, count=1)
    h = re.sub(r'<meta name="twitter:title" content="[^"]*">',
               f'<meta name="twitter:title" content="{t_html}">', h, count=1)
    h = re.sub(r'<meta name="twitter:description" content="[^"]*">',
               f'<meta name="twitter:description" content="{desc}">', h, count=1)
    h = re.sub(r'<meta property="og:image:alt" content="[^"]*">',
               f'<meta property="og:image:alt" content="{og_image_alt}">', h, count=1)
    # JSON-LD bloğunu çıkar (sayfaya özel yeniden yazılacak)
    h = re.sub(r'\s*<script type="application/ld\+json">.*?</script>', '', h, flags=re.S)
    # og:image:alt ekle (kaynak şablonda yoksa)
    if 'og:image:alt' not in h:
        h = h.replace('<meta property="og:locale" content="tr_TR">',
                      '<meta property="og:image:alt" content="' + og_image_alt + '">\n    '
                      '<meta property="og:locale" content="tr_TR">', 1)
    # </head> kapatıcısını düşür: JSON-LD enjeksiyonundan sonra sayfa_yaz kapatacak
    h = h.replace('</head>', '')
    return h


def jsonld_uret(ad, aciklama, url, tip='Service'):
    """WebPage + Service + BreadcrumbList şeması."""
    if tip == 'Service':
        ana = {
            "@type": "Service",
            "name": ad,
            "description": aciklama,
            "url": url,
            "provider": {
                "@type": "Organization",
                "name": "ASN Özel Forklift Servis",
                "url": f"{DOM}/",
                "telephone": "+905339540425"
            },
            "areaServed": [
                {"@type": "City", "name": "İzmir"},
                {"@type": "AdministrativeArea", "name": "Ege Bölgesi"},
                {"@type": "Country", "name": "Türkiye"}
            ],
            "serviceType": ad
        }
        crumb_ad = ad
    else:  # Place
        ana = {
            "@type": "WebPage",
            "name": ad,
            "description": aciklama,
            "url": url,
            "about": {"@id": f"{DOM}/#business"},
            "isPartOf": {"@id": f"{DOM}/#website"}
        }
        crumb_ad = ad

    crumb = {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Ana Sayfa", "item": f"{DOM}/"},
            {"@type": "ListItem", "position": 2, "name": crumb_ad, "item": url}
        ]
    }
    return json.dumps({"@context": "https://schema.org", "@graph": [ana, crumb]},
                      ensure_ascii=False, indent=2)


def sayfa_yaz(dosya, title, desc, slug, h1, icerik_html, jsonld_tip, og_alt, iliskiler=None):
    canonical = f"{DOM}/{slug}"
    h = head_uret(title, desc, canonical, og_alt)
    j = jsonld_uret(h1, desc, canonical, jsonld_tip)
    bolge = jsonld_tip != 'Service'
    cta_baslik = 'Bu bölge için servis talebi' if bolge else 'Bu hizmet için teklif alın'
    ilgili_html = ''
    if iliskiler:
        lis = ''.join(
            '\n                <li><a href="' + u + '" class="inline-flex px-3 py-1.5 rounded-lg theme-elevated border theme-border theme-text text-xs font-semibold hover:opacity-80 transition-all">' + a + '</a></li>'
            for a, u in iliskiler)
        ilgili_html = f'''
        <nav class="mt-8" aria-label="İlgili sayfalar">
            <h2 class="font-display font-bold text-lg theme-text mb-3">İlgili sayfalar</h2>
            <ul class="flex flex-wrap gap-2">{lis}
            </ul>
        </nav>'''
    govde = f'''{bas_taraf}{h}
    <script type="application/ld+json">
{j}
    </script>
</head>
{body_open}

    <a href="#main-content" class="skip-link">İçeriğe geç</a>

{header_blok}

    <main id="main-content" class="max-w-3xl mx-auto px-4 sm:px-6 py-10 sm:py-14">
        <nav class="text-xs mb-5 theme-muted" aria-label="Konum">
            <a href="/" class="underline hover:opacity-70">Ana Sayfa</a>
            <span class="mx-1.5" aria-hidden="true">/</span>
            <span class="theme-text-sec">{h1}</span>
        </nav>

        <h1 class="font-display font-extrabold text-3xl sm:text-4xl theme-text tracking-tight mb-3">
            {h1}
        </h1>

        <div class="space-y-6">
{icerik_html}
        </div>
{ilgili_html}

        <div class="mt-10 p-6 sm:p-7 rounded-2xl theme-card border theme-border theme-shadow">
            <h2 class="font-display font-bold text-lg theme-text mb-2">{cta_baslik}</h2>
            <p class="text-sm theme-text-sec leading-relaxed mb-4">
                Arıza, bakım veya fiyat teklifi için formu doldurun; İzmir Işıkkent merkezli mobil servis ekibimiz
                aynı gün dönüş yapar. Acil durumlarda 7/24 telefon hattını kullanabilirsiniz.
            </p>
            <div class="flex flex-wrap gap-2.5">
                <a href="/#teklif-formu" class="inline-flex items-center gap-2 px-4 py-3 rounded-lg theme-btn-primary text-xs font-bold uppercase tracking-wide">
                    Teklif Formunu Aç
                </a>
                <a href="tel:+905339540425" class="inline-flex items-center gap-2 px-4 py-3 rounded-lg border theme-border theme-surface theme-text text-xs font-bold font-mono">
                    0533 954 04 25
                </a>
                <a href="https://wa.me/905339540425?text={{WA_METIN}}"
                   target="_blank" rel="noopener noreferrer"
                   class="inline-flex items-center gap-2 px-4 py-3 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold uppercase tracking-wide">
                    WhatsApp
                </a>
            </div>
        </div>

        <div class="mt-6 p-5 rounded-xl theme-elevated border theme-border">
            <p class="text-xs theme-text-sec leading-relaxed">
                <strong class="theme-text">Bağımsız özel servis bildirimi:</strong>
                ASN Özel Forklift Servis bağımsız bir özel teknik servis işletmesidir; hiçbir forklift üreticisinin,
                distribütörünün veya marka sahibinin yetkili servisi, temsilcisi ya da iş ortağı değildir. Adı geçen
                marka ve model adları yalnızca hizmet verilen makine tiplerini tanımlamak amacıyla kullanılmıştır ve
                ilgili marka sahiplerinin tescilli markalarıdır.
            </p>
        </div>
    </main>

{footer_blok}

{tema_script}</body>
</html>
'''
    govde = govde.replace('{WA_METIN}', quote(f'Merhaba ASN Özel Forklift Servis, {h1} hakkında bilgi almak istiyorum.'))
    yol = os.path.join(KOK, dosya)
    open(yol, 'w', encoding='utf-8').write(govde)
    print(f'  ✓ {dosya}')


def kart(baslik, metin, ek_metin=''):
    return f'''            <section class="theme-card rounded-2xl border theme-border theme-shadow p-6 sm:p-8">
                <h2 class="font-display font-bold text-xl theme-text mb-3 theme-accent-text">{baslik}</h2>
                {metin}
                {ek_metin}
            </section>'''


def p(t):
    return f'<p class="text-sm theme-text-sec leading-relaxed">{t}</p>'


def ul(maddeler):
    li = ''.join(f'<li>{m}</li>' for m in maddeler)
    return f'<ul class="list-disc pl-5 text-sm theme-text-sec leading-relaxed space-y-1.5 mt-3">{li}</ul>'


def faq(sorular):
    blok = ''
    for s, c in sorular:
        blok += f'''<details class="theme-elevated border theme-border rounded-lg p-4">
                    <summary class="font-bold text-sm theme-text cursor-pointer">{s}</summary>
                    <p class="text-sm theme-text-sec leading-relaxed mt-2">{c}</p>
                </details>'''
    return f'<div class="space-y-2.5 mt-3">{blok}</div>'


# ═══════════════════════════════════════════════════════════════════════════
# HİZMET SAYFALARI
# ═══════════════════════════════════════════════════════════════════════════

HIZMETLER = [
    dict(
        slug='mobil-forklift-servisi',
        dosya='mobil-forklift-servisi.html',
        h1='Mobil Forklift Servisi',
        title='Mobil Forklift Servisi | Yerinde Arıza Tespiti | ASN Özel Servis',
        desc='İzmir Işıkkent merkezli mobil forklift servisi: dizel, akülü ve LPG forkliftlerde yerinde arıza tespiti, onarım ve bakım. 7/24 saha servisi. Tel: 0533 954 04 25',
        og='ASN Özel Forklift Servisi mobil saha ekibi',
        icerik=[
            kart('Mobil servis nedir, neden önemlidir?',
                 p('Mobil forklift servisi, makinenin atölyeye taşınması yerine <strong class="theme-text">bulunduğu sahada</strong> '
                   'bakım ve onarım yapılmasıdır. Forklift bir depo veya fabrikanın operasyon hattının parçası olduğu için '
                   'servis için makineyi durdurmak saatler değil, günler kaybettirir. Gezici servis aracımız teşhis cihazı, '
                   'hidrolik test saati, tork anahtarları ve sık kullanılan yedek parçalarla donatılmıştır; bu sayede '
                   'arıza vakalarının büyük bölümü tek ziyarette kapatılır.') +
                 ul(['Yerinde bilgisayarlı arıza tespiti (Curtis, ZAPI, Sevcon, Danaher sürücü sistemleri)',
                     'Hidrolik basınç ölçümü ve valf kalibrasyonu',
                     'Akü hücre ölçümü, bome kontrolü ve redresör testi',
                     'Motor, şanzıman ve diferansiyel sökme-takma işlemleri',
                     'Presli dolgu lastik değişimi (sahada pres aparatı ile)'])),
            kart('Hangi durumlarda mobil servis çağırmalısınız?',
                 p('Makine ekranda hata kodu veriyorsa, kaldırma veya yürüyüş tepki vermiyorsa, hidrolik yağ kaçağı '
                   'varsa veya operatör "bugün normal çalışmıyor" diyorsa mobil servis doğru seçimdir. Ayrıca planlı '
                   'periyodik bakımlar da sahada yapılabilir; operasyonu durdurmadan vardiya dışı saatlerde '
                   'randevu veriyoruz.') +
                 ul(['Ekranda hata kodu / alarm mesajı (örn. Toyota CD-3, ZAPI alarm listesi)',
                     'Kaldırma, tilt veya yürüyüş fonksiyonunun çalışmaması',
                     'Hidrolik silindir, hortum veya valf kaçağı',
                     'Akü şarj süresinin kısalması veya hiç şarj olmaması',
                     'Aşırı ısınma, duman, anormal ses veya titreşim'])),
            kart('Saha müdahalesinin sınırları — dürüst bilgi',
                 p('Her arıza sahada çözülemez. Şanzıman veya motor revizyonu gibi işlemler kontrollü bir revizyon '
                   'düzeninde yapılmalıdır. Bu durumda makineyi sökme, taşıma ve revizyon sürecini açıkça bildirir, '
                   'tahmini süre ve maliyeti iş emrine yazarız. Sahada yapılamayacak bir işi "yapıldı" diye '
                   'göstermeyiz.') +
                 ul(['Sahada yapılabilir: teşhis, ayar, filtre/sıvı değişimi, parça değişimi, lastik, akü bakımı',
                     'Revizyon düzeni gerekir: şanzıman, diferansiyel, motor iç revizyon, mast komple söküm',
                     'Her iki durumda da önce yazılı teklif, onay sonrası işlem'])),
            kart('Sık sorulan sorular', faq([
                ('Ne kadar sürede sahaya geliyorsunuz?',
                 'İzmir Işıkkent merkezliyiz. İzmir içinde acil çağrılarda hedefimiz ilk 60 dakika, '
                 'Ege Bölgesi ve diğer illerde mesafeye göre aynı gün veya ertesi gün. Kesin süre telefon '
                 'görüşmesinde konumunuza göre bildirilir.'),
                ('Servis ücreti nasıl hesaplanıyor?',
                 'Arıza tespit ve keşif ücreti alınır; onarımı onayladığınızda bu tutar toplam faturadan mahsup edilir. '
                 'İşçilik ve parça ayrı kalem olarak yazılı teklifte gösterilir.'),
                ('Hangi markalara bakıyorsunuz?',
                 'Toyota, Linde, Jungheinrich, Hyster, Yale, Still, Hangcha, Komatsu, LiuGong, TCM, Clark, Crown '
                 've benzeri tüm yaygın markalara bağımsız özel servis veriyoruz.'),
                ('Gece veya hafta sonu gelebilir misiniz?',
                 'Evet. 7/24 acil hat üzerinden ulaşabilirsiniz; gece, hafta sonu ve resmi tatil çağrıları '
                 'öncelik sırasına göre planlanır.')
            ]))
        ],
    ),
    dict(
        slug='periyodik-bakim',
        dosya='periyodik-bakim.html',
        h1='Periyodik Forklift Bakımı (250/500/1000/2000 Saat)',
        title='Periyodik Forklift Bakımı 250 / 500 / 1000 / 2000 Saat | ASN',
        desc='Çalışma saatine göre forklift bakımı: 250, 500, 1000 ve 2000 saat protokolleri. Sahada yağ, filtre, zincir, fren ve hidrolik kontrolleri; yazılı bakım raporu.',
        og='ASN Özel Forklift Servisi periyodik bakım',
        icerik=[
            kart('Periyodik bakım neden çalışma saatine göre yapılır?',
                 p('Forklift bakımı takvim süresine göre değil, <strong class="theme-text">çalışma saatine</strong> göre planlanır. '
                   'Çünkü aşınma motorun dönme sayısına, hidrolik pompanın kaldırma döngüsüne, fren balatasının '
                   'durma sayısına bağlıdır. 500 saat çalışan bir makine ile 2.000 saat çalışan makine aynı yaşta '
                   'olsa bile aynı bakımı almaz. Bu yüzden her üretici bakım aralıklarını saat bazında tanımlar.') +
                 ul(['250 saat: temel koruyucu bakım (yağ, filtre, gres, güvenlik kontrolü)',
                     '500 saat: kapsamlı filtre + asansör zinciri ve hidrolik kontrol',
                     '1000 saat: şanzıman, diferansiyel ve hidrolik sistem sıvı değişimi',
                     '2000 saat: ağır revizyon, komple sıvı yenileme, çatal aşınma ölçümü'])),
            kart('Bakımda neler yapılıyor? (gerçek kontrol listesi)',
                 p('Aşağıdaki maddeler bakım protokolümüzün özetidir. Her bakım sonunda imzalı kontrol listesi ve '
                   'ölçüm değerleri (basınç, kalınlık, voltaj) size teslim edilir.') +
                 ul(['Motor yağı ve yağ filtresi, hava filtresi, yakıt filtresi değişimi',
                     'Hidrolik yağ seviyesi, dönüş filtresi ve havalandırma kontrolü',
                     'Asansör zinciri uzama ölçümü ve eşit gerginlik kalibrasyonu',
                     'Fren balata kalınlığı, fren hidroliği ve el freni tutuş testi',
                     'Direksiyon rot başı, dingil burç ve porya rulman boşluk kontrolü',
                     'Akü hücre voltajı, bome (asit yoğunluğu) ve kutup başı oksit kontrolü',
                     'Çatal topuk aşınma kalınlığı ve çatlak kontrolü (İSG kriteri)',
                     'Aydınlatma, korna, geri vites ikazı ve acil stop testi'])),
            kart('İSG periyodik kontrol ile farkı',
                 p('Periyodik bakım ile İSG (İş Sağlığı ve Güvenliği) periyodik kontrolü farklı şeylerdir. '
                   'Bakım, makinenin sağlıklı çalışmasını sağlar. İSG periyodik kontrolü ise yetkili kişi tarafından '
                   'yapılan ve yasal olarak belgelenen bir denetimdir. Biz bakım kapsamında İSG kontrolüne '
                   '<strong class="theme-text">hazırlık</strong> yapıyor, tespit ettiğimiz uygunsuzlukları raporluyoruz; '
                   'ancak yetkili İSG kontrol kuruluşu değiliz ve resmi İSG raporu düzenlemiyoruz. Bu ayrımı '
                   'müşterilerimize her zaman açıkça bildiriyoruz.') +
                 ul(['Bakım = makinenin çalışır ve güvenli kalması',
                     'İSG periyodik kontrol = yetkili kuruluş tarafından yasal denetim ve belge',
                     'Biz bakım + tespit + rapor sunuyoruz; resmi İSG belgesi düzenlemiyoruz'])),
            kart('Sık sorulan sorular', faq([
                ('Bakımı sahada mı yapıyorsunuz?',
                 'Evet, mobil servis aracımızla kendi sahanızda yapıyoruz. Vardiya dışı saatlerde randevu vererek '
                 'operasyonunuzu durdurmamanızı sağlıyoruz.'),
                ('Bakım sözleşmesi yapıyor musunuz?',
                 'Evet. Bronz (yılda 2 bakım), Gümüş (yılda 4 bakım + öncelikli servis) ve Altın Filo (3+ makine, '
                 'aylık sabit abonelik) paketlerimiz var. Ayrıntılar ana sayfadaki Bakım Paketleri bölümünde.'),
                ('Bakım sonrası ne alıyorum?',
                 'İmzalı bakım kontrol listesi, ölçüm değerleri, değiştirilen parça listesi ve bir sonraki bakım '
                 'saati önerisi. Kurumsal müşterilerde filo sicil dosyası tutulur.'),
                ('Bakım yapılmazsa ne olur?',
                 'Küçük ihmaller zincirleme arızaya dönüşür: filtre tıkanması motor aşınmasına, zincir uzaması '
                 'mast hasarına, fren balatası bitmesi kazaya yol açar. Bakım maliyeti her zaman arıza maliyetinden düşüktür.')
            ]))
        ],
    ),
    dict(
        slug='motor-sanziman-revizyonu',
        dosya='motor-sanziman-revizyonu.html',
        h1='Forklift Motor ve Şanzıman Revizyonu',
        title='Forklift Motor ve Şanzıman Revizyonu | ASN Özel Forklift Servis',
        desc='Forklift motor, tork konvertörlü şanzıman ve diferansiyel revizyonu. Kompresyon ve basınç ölçümü, mikrometrik kontrol, ölçüm raporu, yazılı garanti.',
        og='ASN Özel Forklift Servisi motor şanzıman revizyonu',
        icerik=[
            kart('Ne zaman revizyon gerekir?',
                 p('Motor veya şanzıman revizyonu, parça değişimiyle çözülemeyen aşınma durumlarında yapılır. '
                   'Erken belirtileri tanımak, revizyon maliyetini ciddi biçimde düşürür. Aşağıdaki belirtiler '
                   'birikimli olarak görülüyorsa revizyon değerlendirmesi yapılmalıdır.') +
                 ul(['Egzozdan mavi duman ve artan yağ tüketimi (segman/silindir aşınması)',
                     'Soğukken zor çalışma, rölantide titreme, güç kaybı',
                     'Şanzımanda vites geçişinde sarsıntı, gecikme veya kayma',
                     'Şanzıman yağında metal tozu veya yanık kokusu',
                     'Yokuşta çekiş kaybı, hidrostatik sistemde basınç düşüklüğü',
                     'Anormal uğultu (diferansiyel dişli aşınması)'])),
            kart('Revizyon süreci nasıl işliyor?',
                 p('Revizyon, tahmine dayalı değil <strong class="theme-text">ölçüme dayalı</strong> yapılır. Önce söküm ve '
                   'parça ölçümü, ardından değişecek parça listesi ve yazılı teklif. Onay sonrası toplama, test ve '
                   'teslim. Her aşamada fotoğraf ve ölçüm kaydı tutarız.') +
                 ul(['1. Ön teşhis: basınç, kompresyon ve hata kodu ölçümü',
                     '2. Söküm ve parça ölçümü (mikrometre, komparatör)',
                     '3. Yazılı teklif: değişecek parçalar, işçilik, süre',
                     '4. Onay sonrası toplama — orijinal veya A-kalite muadil parça',
                     '5. Test: yüksüz ve tam yük altında çalıştırma',
                     '6. Teslim: ölçüm raporu + garanti belgesi'])),
            kart('Garanti koşulları',
                 p('Revizyon işçiliğimiz <strong class="theme-text">6 ay / 500 çalışma saati</strong>, kullanılan '
                   'orijinal ve OEM yedek parçalar <strong class="theme-text">6–12 ay</strong> (üretici/tedarikçi garantisi '
                   'kapsamında) garantilidir. Garanti kapsamı dışındaki durumlar (yanlış yakıt, aşırı yük, '
                   'operatör hatası, üçüncü taraf müdahalesi) iş emrinde açıkça belirtilir.') +
                 ul(['6 ay / 500 saat işçilik garantisi',
                     '6–12 ay parça garantisi (orijinal/OEM)',
                     'Kapsam dışı: yanlış yakıt, aşırı yük, operatör hatası, dış müdahale'])),
            kart('Sık sorulan sorular', faq([
                ('Revizyon ne kadar sürer?',
                 'Şanzıman revizyonu genellikle 1–3 iş günü, motor revizyonu parça tedarikine bağlı olarak '
                 '3–7 iş günü sürer. Kesin süre söküm sonrası parça ölçümünden sonra verilir.'),
                ('Yeni makine almak mı, revizyon yapmak mı daha mantıklı?',
                 'Makinenin şasi, mast ve hidrolik durumu iyiyse revizyon genellikle yeni makine maliyetinin '
                 '%20–35\'i kadardır. Mast veya şasi ciddi hasarlıysa yeni makine değerlendirilmelidir. '
                 'Bunu ölçüm sonrası size dürüstçe söyleriz.'),
                ('Hangi markaların revizyonunu yapıyorsunuz?',
                 'Toyota, Linde, Jungheinrich, Hyster, Yale, Still, Hangcha, Komatsu, LiuGong, TCM, Clark, Crown '
                 've benzeri markalarda motor ve şanzıman revizyonu yapıyoruz.')
            ]))
        ],
    ),
    dict(
        slug='hidrolik-sistem-onarimi',
        dosya='hidrolik-sistem-onarimi.html',
        h1='Forklift Hidrolik Sistem Onarımı',
        title='Forklift Hidrolik Sistem Onarımı | Asansör, Silindir, Valf — ASN',
        desc='Forklift hidrolik onarım: kaldırma ve tilt silindiri keçesi, valf bloğu, pompa ve hortum değişimi. Bar bazında basınç ölçümü ve kaçak testi ile arıza tespiti.',
        og='ASN Özel Forklift Servisi hidrolik sistem onarımı',
        icerik=[
            kart('Hidrolik sistemin görevi ve zayıf noktaları',
                 p('Forkliftin kaldırma, indirme, tilt (öne-arkaya yatırma) ve yan kaydırma fonksiyonlarının tamamı '
                   'hidrolik sistemle çalışır. Sistem; pompa, valf bloğu, silindirler, hortumlar ve yağ deposundan '
                   'oluşur. Aşınma en çok <strong class="theme-text">silindir keçelerinde</strong> ve '
                   '<strong class="theme-text">hortum bağlantılarında</strong> görülür.') +
                 ul(['Kaldırma silindiri: yükü taşıyan ana eleman, keçe aşınması en sık arıza',
                     'Tilt silindiri: mast açısını kontrol eder, mil yüzeyi çizilirse kaçak başlar',
                     'Valf bloğu: basınç ve yön kontrolü, iç kaçak performansı düşürür',
                     'Hidrolik pompa: basınç üretir, aşınma kaldırma hızını yavaşlatır',
                     'Hortum ve rekorlar: titreşimle gevşeme ve yaşlanma kaçağı'])),
            kart('Belirtiler — neyi fark etmelisiniz?',
                 p('Hidrolik arızalar genellikle yavaş başlar. "Eskiden daha hızlı kaldırıyordu" cümlesi çoğu zaman '
                   'pompa veya valf aşınmasının ilk işaretidir. Erken müdahale, silindir ve mast hasarını önler.') +
                 ul(['Yerde hidrolik yağ birikmesi (sarı-kahve renkli leke)',
                     'Kaldırma hızının belirgin yavaşlaması',
                     'Yükte kendiliğinden inme (iç kaçak)',
                     'Tilt fonksiyonunun tam açıya ulaşmaması',
                     'Pompa bölgesinden anormal uğultu veya ısınma',
                     'Direksiyonun sertleşmesi (ortak pompa kullanılıyorsa)'])),
            kart('Onarım yaklaşımımız',
                 p('Hidrolik onarımda "tahminle parça değiştirme" yapmıyoruz. Önce basınç ölçümü ve kaçak testi '
                   'yapılır, hangi elemanın arızalı olduğu ölçümle belirlenir, sonra teklif verilir. Bu yaklaşım '
                   'gereksiz parça maliyetini önler.') +
                 ul(['Basınç ölçümü (bar) ve sistem performans testi',
                     'Silindir keçe ve mil yüzey kontrolü',
                     'Valf bloğu iç kaçak ve basınç kalibrasyonu',
                     'Hortum ve rekor değişimi (orijinal veya uygun basınç sınıfı)',
                     'Hidrolik yağ ve filtre yenileme, sistem hava alma'])),
            kart('Sık sorulan sorular', faq([
                ('Hidrolik yağ kaçağı tehlikeli mi?',
                 'Evet. Kaçak hem çevre kirliliği hem kayma/yanma riski yaratır. Ayrıca yağ seviyesi düşerse pompa '
                 'kuru çalışır ve kısa sürede hasar görür. Kaçak fark ettiğinizde makineyi kullanmayı bırakın.'),
                ('Silindir tamiri mi, değişimi mi?',
                 'Mil yüzeyi çizilmemişse keçe takımı ile tamir genellikle yeterlidir ve daha ekonomiktir. '
                 'Mil çizik veya eğikse değişim gerekir. Ölçüm sonrası size iki seçeneği de maliyetiyle sunarız.'),
                ('Hangi hidrolik yağı kullanıyorsunuz?',
                 'Makinenin üretici spesifikasyonuna uygun viskozite sınıfını kullanırız. Yanlış viskozite '
                 'seçimi pompa aşınmasının yaygın nedenlerinden biridir.')
            ]))
        ],
    ),
    dict(
        slug='aku-ve-elektronik-sistemler',
        dosya='aku-ve-elektronik-sistemler.html',
        h1='Akülü Forklift — Akü ve Elektronik Sistem Onarımı',
        title='Akülü Forklift Akü ve Elektronik Onarımı | Curtis, ZAPI — ASN',
        desc='Akülü forklift akü ve elektronik servisi: hücre voltajı ve bome ölçümü, redresör kontrolü, Curtis / ZAPI / Sevcon sürücü kartı arıza tespiti ve tamiri.',
        og='ASN Özel Forklift Servisi akü ve elektronik sistemler',
        icerik=[
            kart('Akülü forkliftin kalbi: akü ve sürücü kartı',
                 p('Elektrikli forkliftlerde arızaların büyük bölümü iki kaynaktan çıkar: <strong class="theme-text">traksiyoner '
                   'akü</strong> ve <strong class="theme-text">sürücü kartı</strong> (inverter). Akü yaşlandıkça voltaj çöker, '
                   'kart hatası verir; kart arızalandığında ise akü sağlıklı olsa bile makine yürümez. Bu iki sistemi '
                   'birlikte ölçmek gerekir; aksi halde yanlış parça değişimi yapılır.') +
                 ul(['Traksiyoner akü: hücre voltajı, bome (asit yoğunluğu), iç direnç',
                     'Şarj redresörü: şarj eğrisi, kesme otomatiği, kablo/fiş',
                     'Sürücü kartı: Curtis, ZAPI, Sevcon, Danaher, SME göstergeli sistemler',
                     'Kontaktörler ve sigortalar: ark, platin aşınması, temas direnci',
                     'Motor fırçaları (DC): kömür boyu, kollektör yüzeyi'])),
            kart('Hata kodu okuma ve gerçek teşhis',
                 p('Akülü forkliftlerde ekranda görünen hata kodu bir <strong class="theme-text">belirti</strong>dir, '
                   'teşhis değil. Aynı kod birden fazla nedenden kaynaklanabilir. Biz kodu okur, ardından ölçüm '
                   'yaparız: akü voltajı, kablo demeti direnci, sensör sinyali ve kart çıkışı. Ancak bu ölçümlerden '
                   'sonra parça değişimi öneririz.') +
                 ul(['Kod okuma (gösterge / diyagnostik cihaz)',
                     'Akü yük altında voltaj düşüm ölçümü',
                     'Kablo demeti ve konnektör direnç kontrolü',
                     'Sensör sinyal doğrulama (hız, açı, sıcaklık)',
                     'Kart çıkış ölçümü ve motor akım testi'])),
            kart('Akü ömrünü uzatmanın gerçek yolları',
                 p('Traksiyoner akü pahalı bir bileşendir. Doğru kullanım ömrü 2–3 katına çıkarabilir. Aşağıdaki '
                   'maddeler bakım kapsamında kontrol ettiğimiz ve müşteriye raporladığımız noktalardır.') +
                 ul(['Derin deşarjdan kaçının: %80 altına indirmeyin',
                     'Şarj sonrası aküyü soğumaya bırakın, hemen kullanmayın',
                     'Saf su seviyesini düzenli kontrol edin (plaka üstü 10–15 mm)',
                     'Kutup başlarını temiz ve gresli tutun',
                     'Ayda bir dengeleme (equalizing) şarjı yapın',
                     'Aküyü sıcak ortamda şarj etmeyin'])),
            kart('Sık sorulan sorular', faq([
                ('Aküm şarj tutmuyor, değiştirmeli miyim?',
                 'Her zaman değil. Önce hücre voltajı ve bome ölçümü yapılır. Tek tük hücre arızalıysa '
                 'değişim veya sülfat giderme denenebilir. Tüm hücreler çökmüşse yeni akü gerekir.'),
                ('Kart tamir edilebilir mi?',
                 'Bazı kart arızaları (soğuk lehim, kapasitör, IGBT) tamir edilebilir; bazıları üretici '
                 'tarafından onarılamaz. Ölçüm sonrası tamir mi değişim mi daha mantıklı, maliyetiyle birlikte söyleriz.'),
                ('Hangi marka kartlara bakıyorsunuz?',
                 'Curtis, ZAPI, Sevcon, Danaher, SME ve benzeri yaygın sürücü sistemleri. Marka bağımsız çalışıyoruz.')
            ]))
        ],
    ),
    dict(
        slug='yedek-parca',
        dosya='yedek-parca.html',
        h1='Forklift Yedek Parça ve Dolgu Lastik',
        title='Forklift Yedek Parça ve Dolgu Lastik | Orijinal & OEM — ASN',
        desc='Forklift yedek parça tedariği ve presli dolgu lastik değişimi: filtre, fren, hidrolik, elektrik grubu. Orijinal veya A-kalite muadil yazılı belirtilir.',
        og='ASN Özel Forklift Servisi yedek parça',
        icerik=[
            kart('Orijinal mi, muadil mi? — doğru soru',
                 p('Yedek parçada tek doğru cevap yoktur. Kritik ve güvenlikle ilgili parçalarda (fren, direksiyon, '
                   'kaldırma zinciri, çatal) <strong class="theme-text">orijinal (OEM)</strong> tercih edilmelidir. '
                   'Filtre, keçe, hortum gibi parçalarda <strong class="theme-text">A-kalite muadil</strong> hem ekonomik '
                   'hem yeterli olabilir. Biz her iki seçeneği de sunar, hangisini neden önerdiğimizi açıklarız.') +
                 ul(['Orijinal (OEM): üretici spesifikasyonuna birebir uyum, en yüksek güvenilirlik',
                     'A-kalite muadil: aynı ölçü ve malzeme sınıfı, daha ekonomik',
                     'Kullanılan parçanın türü, menşei ve garanti süresi iş emrinde yazılı belirtilir',
                     'Güvenlik kritik parçalarda muadil önermeyiz'])),
            kart('Tedarik edebildiğimiz parça grupları',
                 p('Yaygın markaların hızlı tüketim parçalarını stokta veya kısa tedarik süresiyle sağlıyoruz. '
                   'Nadir parçalarda tedarik süresini önceden bildiririz; süre vermeden sipariş açmayız.') +
                 ul(['Filtre grubu: motor yağı, hava, yakıt, hidrolik dönüş filtreleri',
                     'Fren grubu: balata, kampana, fren merkezi, hidrolik yağ',
                     'Hidrolik: silindir keçe takımı, hortum, rekor, valf',
                     'Yürüyen aksam: porya rulmanı, rot başı, dingil burcu',
                     'Lastik: presli dolgu lastik, tekerlek bijonu',
                     'Elektrik: kontaktör, sigorta, fırça, sensör'])),
            kart('Presli dolgu lastik değişimi',
                 p('Forklift lastikleri hava değil dolgu malzemesi ile üretilir; bu yüzden patlamaz ama aşınır. '
                   'Aşınmış lastik hem çekişi hem dengeyi bozar, ayrıca yük altında kayma riski yaratır. '
                   'Sahada pres aparatımızla yerinde değişim yapabiliyoruz.') +
                 ul(['Aşınma göstergesi: diş derinliği ve yanak çatlağı',
                     'Sahada pres ile sökme-takma (atölyeye taşımaya gerek yok)',
                     'Bijon tork değerinin üretici spesifikasyonuna göre sıkılması',
                     'Değişim sonrası denge ve çekiş kontrolü'])),
            kart('Sık sorulan sorular', faq([
                ('Parça garantisi ne kadar?',
                 'Orijinal ve OEM parçalarda 6–12 ay (üretici/tedarikçi garantisi kapsamında). '
                 'Garanti süresi her parçada iş emrinde ayrıca yazılır.'),
                ('Parçayı kendim getirsem takar mısınız?',
                 'Evet, ancak dışarıdan gelen parçanın garantisi bizde olmaz. Bu durumu iş emrinde açıkça belirtiriz.'),
                ('Tedarik süresi ne kadar?',
                 'Hızlı tüketim parçalarında genellikle aynı gün veya 1 iş günü. Nadir parçalarda süre '
                 'tedarikçiye bağlıdır ve önceden bildirilir.')
            ]))
        ],
    ),
]

# ═══════════════════════════════════════════════════════════════════════════
# BÖLGE SAYFALARI
# ═══════════════════════════════════════════════════════════════════════════

BOLGELER = [
    dict(
        slug='izmir-forklift-servisi',
        dosya='izmir-forklift-servisi.html',
        h1='İzmir Forklift Servisi',
        title='İzmir Forklift Servisi | 7/24 Mobil Bakım ve Onarım — ASN',
        desc='İzmir genelinde 7/24 mobil forklift servisi: Işıkkent merkezli ekip, şehir içi acil çağrılarda hızlı müdahale. Yerinde arıza tespiti, bakım ve onarım hizmeti.',
        og='ASN Özel Forklift Servisi İzmir',
        icerik=[
            kart('İzmir\'de forklift servisi: neden yerel ekip önemli?',
                 p('Forklift arızası, depo veya fabrikada operasyonu durduran bir olaydır. Bu yüzden servis için '
                   'bekleme süresi doğrudan paraya dönüşür. <strong class="theme-text">İzmir Işıkkent merkezli</strong> '
                   'olduğumuz için şehir içindeki çağrılara hızlı ulaşabiliyoruz; ayrıca bölgeyi ve bölgedeki sanayi '
                   'yapısını tanıyoruz. Bu, hem doğru parçayı yanımızda getirmeyi hem de gereksiz ziyareti önlemeyi sağlar.') +
                 ul(['Işıkkent merkezli gezici servis aracı ve seyyar atölye donanımı',
                     'İzmir içinde acil çağrılarda hedef ilk 60 dakika',
                     'Bölgedeki OSB ve sanayi sitelerine düzenli güzergâh',
                     'Sık kullanılan parçaların araçta hazır bulunması'])),
            kart('İzmir\'de hizmet verdiğimiz başlıca bölgeler',
                 p('İzmir\'in sanayi yoğunluğu yüksek bölgelerinde düzenli olarak sahadayız. Aşağıdaki bölgeler '
                   'için ayrı sayfalarımız da mevcut; kendi bölgenizi seçerek detay görebilirsiniz.') +
                 '<ul class="list-disc pl-5 text-sm theme-text-sec leading-relaxed space-y-1.5 mt-3">'
                 '<li><a href="/izmir-isikkent-forklift-servisi" class="underline theme-accent-text">Işıkkent</a> — merkez üssümüz</li>'
                 '<li><a href="/kemalpasa-osb-forklift-servisi" class="underline theme-accent-text">Kemalpaşa OSB</a></li>'
                 '<li><a href="/cigli-aosb-forklift-servisi" class="underline theme-accent-text">Çiğli Atatürk OSB</a></li>'
                 '<li><a href="/aliaga-osb-forklift-servisi" class="underline theme-accent-text">Aliağa OSB</a></li>'
                 '<li>Torbalı / Pancar OSB, Bornova, Buca, Gaziemir, Karabağlar, Menemen, Urla</li>'
                 '</ul>'),
            kart('İzmir\'de en sık karşılaştığımız arızalar',
                 p('Bölgedeki filo yapısına göre arıza dağılımı değişir. İzmir\'de depo ve lojistik yoğunluğu '
                   'nedeniyle aşağıdaki arızalar öne çıkıyor:') +
                 ul(['Akülü forkliftlerde şarj tutmama ve sürücü kartı alarmı',
                     'Yoğun vardiyada hidrolik silindir keçe kaçağı',
                     'Lojistik sahalarında lastik aşınması ve çekiş kaybı',
                     'Tozlu ortamlarda hava filtresi tıkanması ve aşırı ısınma',
                     'Transpalet ve reach truck hidrolik pompa aşınması'])),
            kart('Sık sorulan sorular', faq([
                ('İzmir\'in hangi ilçelerine geliyorsunuz?',
                 'İzmir genelinde hizmet veriyoruz: Işıkkent, Kemalpaşa, Çiğli, Aliağa, Torbalı, Bornova, Buca, '
                 'Gaziemir, Karabağlar, Menemen, Urla ve çevre ilçeler.'),
                ('Sadece İzmir\'e mi hizmet veriyorsunuz?',
                 'Hayır. İzmir merkezliyiz ancak Manisa, Aydın, Denizli, Muğla ve Ege Bölgesi\'nin tamamı ile '
                 '81 ile mobil servis verebiliyoruz.'),
                ('İzmir dışına gelirken ek ücret alıyor musunuz?',
                 'Mesafeye göre yol/ulaşım kalemi eklenir ve bu tutar teklifte önceden yazılır. Sürpriz kalem çıkarmıyoruz.'),
                ('İzmir içinde planlı bakım için ne kadar önceden haber vermeliyiz?',
                 'OSB, liman ve havalimanı üçgenindeki sahaları güzergâh bazında grupluyoruz. Işıkkent’ten varış '
                 'konuma göre yaklaşık 30–90 dakika sürebilir. Sevkiyatın sakinleştiği mesai sonrası veya hafta '
                 'sonu penceresi için birkaç gün önceden haber vermeniz, üretimi durdurmadan bakımı kolaylaştırır.')
            ]))
        ],
    ),
    dict(
        slug='izmir-isikkent-forklift-servisi',
        dosya='izmir-isikkent-forklift-servisi.html',
        h1='Işıkkent Forklift Servisi (İzmir)',
        title='Işıkkent Forklift Servisi (İzmir) | Mobil Servis Üssümüz | ASN',
        desc='Merkez üssümüz İzmir Işıkkent: Işıkkent Nakliyeciler Sitesi ve çevresindeki depo, lojistik ve sanayi sahalarına 7/24 mobil forklift servisi.',
        og='ASN Özel Forklift Servisi Işıkkent İzmir',
        icerik=[
            kart('Işıkkent: merkez üssümüz',
                 p('ASN Özel Forklift Servis\'in mobil servis üssü <strong class="theme-text">İzmir Işıkkent</strong>\'tedir. '
                   'Bu, Işıkkent ve çevresindeki sanayi sitelerine en hızlı ulaşabildiğimiz bölge olduğumuz anlamına gelir. '
                   'Nakliyeciler Sitesi, oto tamirciler sitesi ve çevredeki depo-lojistik tesislerinde yoğun '
                   'olarak sahadayız.') +
                 ul(['Servis üssü Işıkkent\'te — en kısa ulaşım süresi',
                     'Nakliyeciler Sitesi ve çevre sanayi sitelerine düzenli güzergâh',
                     'Acil çağrılarda öncelikli müdahale',
                     'Parça ve ekipman merkeze yakın, tedarik hızlı'])),
            kart('Işıkkent\'te hizmet verdiğimiz makine tipleri',
                 p('Bölgedeki işletme profili ağırlıklı olarak <strong class="theme-text">depo, lojistik ve nakliye</strong> '
                   'üzerine kurulu. Buna uygun makine tiplerinde deneyimliyiz.') +
                 ul(['Dizel forklift (2–5 ton) — yoğun vardiya kullanımı',
                     'LPG\'li forklift — kapalı depo ve market operasyonu',
                     'Akülü (elektrikli) forklift — iç lojistik ve raf arası',
                     'Reach truck / istif makinesi — yüksek raf operasyonu',
                     'Akülü ve hidrolik transpalet — yükleme rampası'])),
            kart('Işıkkent\'te sık gördüğümüz arızalar',
                 p('Nakliye ve depo operasyonunun yoğunluğu belirli arızaları öne çıkarıyor. Özellikle yükleme '
                   'rampasında çalışan makinalarda hidrolik ve fren aşınması hızlı olur.') +
                 ul(['Rampa çalışmasında hidrolik silindir ve hortum yorulması',
                     'Sürekli start-stop nedeniyle fren balatası ve kontaktör aşınması',
                     'Tozlu saha koşullarında hava filtresi ve radyatör tıkanması',
                     'Akülü makinalarda şarj altyapısı kaynaklı voltaj sorunları',
                     'Presli dolgu lastikte hızlı aşınma (beton zemin + ağır yük)'])),
            kart('Sık sorulan sorular', faq([
                ('Işıkkent\'e ne kadar sürede geliyorsunuz?',
                 'Merkez üssümüz Işıkkent\'te olduğu için bu bölge en hızlı ulaştığımız alandır. '
                 'Acil çağrılarda hedefimiz ilk 30–60 dakika.'),
                ('Nakliyeciler Sitesi\'ne geliyor musunuz?',
                 'Evet, bölgede düzenli olarak sahadayız. Randevulu bakım ve acil çağrı için ulaşabilirsiniz.'),
                ('Merkez ofisinize gelebilir miyim?',
                 'Sabit müşteri kabul ofisimiz yok; hizmetimizi tamamen yerinde mobil saha servisi olarak veriyoruz. '
                 'Bu sayede sizi bekletmeden makinenin başında oluyoruz.'),
                ('Işıkkent’te mesai dışı bakım planlanabilir mi?',
                 'Evet. Yedek parça ve ticaret işletmelerinin yoğun olduğu dar sokaklarda servis aracının giriş '
                 'saatini önceden belirliyoruz. Işıkkent içi ulaşım yaklaşık 20–45 dakika olabilir; site trafiği '
                 've yük boşaltma sırası bu süreyi değiştirir. Bakım için sevkiyat öncesi veya mesai sonrası uygun.')
            ]))
        ],
    ),
    dict(
        slug='kemalpasa-osb-forklift-servisi',
        dosya='kemalpasa-osb-forklift-servisi.html',
        h1='Kemalpaşa OSB Forklift Servisi',
        title='Kemalpaşa OSB Forklift Servisi | Fabrika & Üretim — ASN',
        desc='Kemalpaşa OSB\'de forklift servisi: çok vardiyalı üretim tesisleri için vardiya dışı periyodik bakım, yerinde arıza onarımı ve filo bakım takvimi planlaması.',
        og='ASN Özel Forklift Servisi Kemalpaşa OSB',
        icerik=[
            kart('Kemalpaşa OSB: üretim odaklı filo profili',
                 p('Kemalpaşa Organize Sanayi Bölgesi, İzmir\'in en yoğun <strong class="theme-text">üretim</strong> '
                   'bölgelerinden biri. Buradaki forkliftler genellikle ağır hizmet koşullarında çalışır: sürekli '
                   'vardiya, ağır yük, tozlu veya sıcak ortam. Bu profil, bakım aralıklarının sıkı tutulmasını gerektirir.') +
                 ul(['Çok vardiyalı üretim → yüksek çalışma saati, sık bakım ihtiyacı',
                     'Ağır yük taşıma → şasi, mast ve hidrolik yorulması',
                     'Tozlu/sıcak ortam → filtre ve soğutma sistemi yükü',
                     'Hat duruşunun maliyeti yüksek → önleyici bakım kritik'])),
            kart('Üretim tesisleri için bakım yaklaşımı',
                 p('Üretim tesislerinde tek makine arızası hattı durdurabilir. Bu yüzden burada çalışma modeli '
                   'arıza sonrası onarım değil <strong class="theme-text">planlı önleyici bakım</strong> olmalıdır. '
                   'Filoyu birlikte değerlendirip her makine için ayrı bakım takvimi çıkarıyoruz.') +
                 ul(['Filo bazlı bakım takvimi (her makine için ayrı saat planı)',
                     'Vardiya dışı bakım randevusu — üretimi durdurmadan',
                     'Kritik yedek parça stok önerisi (hat duruşunu önlemek için)',
                     'Filo sicil dosyası: her makinenin bakım ve arıza geçmişi'])),
            kart('Kemalpaşa OSB\'de hizmet kapsamı',
                 p('Bölgedeki tesislerde dizel, LPG ve akülü forkliftlerin yanı sıra ağır hizmet makinaları da '
                   'kullanılıyor. Bu makinalarda motor ve şanzıman revizyonu talebi de yüksek.') +
                 ul(['Dizel forklift (3–10 ton) — ağır hizmet',
                     'LPG\'li forklift — iç lojistik',
                     'Akülü forklift ve reach truck — depo operasyonu',
                     'Motor, şanzıman ve diferansiyel revizyonu',
                     'Presli dolgu lastik ve fren grubu yenileme'])),
            kart('Sık sorulan sorular', faq([
                ('Kemalpaşa OSB\'ye düzenli geliyor musunuz?',
                 'Evet. Bölgeye düzenli güzergâhımız var. Filonuz için planlı bakım takvimi oluşturup '
                 'vardiya dışı saatlerde gelebiliyoruz.'),
                ('Filo bakım sözleşmesi yapıyor musunuz?',
                 'Evet. 3 ve üzeri makine için Altın Filo paketi (aylık sabit abonelik) sunuyoruz. '
                 'Bu pakette öncelikli servis ve parça indirimi var.'),
                ('Hat duruşunu önlemek için ne öneriyorsunuz?',
                 'Kritik yedek parçaları (filtre, fren balatası, kontaktör, hortum) tesiste stok tutmak '
                 've periyodik bakımı aksatmamak. Arıza sonrası onarım her zaman daha pahalıdır.'),
                ('Kemalpaşa OSB’de bakım hangi vardiya aralığında yapılmalı?',
                 'İki veya üç vardiya çalışan üretim ve lojistik depolarında paletli sevkiyatın azaldığı vardiya '
                 'değişimini öneriyoruz. Işıkkent’ten bölgeye ulaşım yaklaşık 45–75 dakika sürebilir. Yoğun '
                 'kaldırma döngüsü olan makineleri hafta sonu penceresine alıp mast ve fren testini üretimden ayırıyoruz.')
            ]))
        ],
    ),
    dict(
        slug='cigli-aosb-forklift-servisi',
        dosya='cigli-aosb-forklift-servisi.html',
        h1='Çiğli Atatürk OSB Forklift Servisi',
        title='Çiğli Atatürk OSB Forklift Servisi | ASN Özel Forklift Servis',
        desc='İzmir Çiğli Atatürk OSB\'de forklift servisi: gıda, kimya ve üretim tesislerine yerinde bakım, hijyen uyumlu çalışma, arıza ve revizyon. 7/24 mobil servis.',
        og='ASN Özel Forklift Servisi Çiğli AOSB',
        icerik=[
            kart('Çiğli AOSB: çeşitlilik ve hijyen gereksinimi',
                 p('Çiğli Atatürk Organize Sanayi Bölgesi\'nde gıda, kimya, plastik ve metal sektörleri bir arada. '
                   'Bu çeşitlilik, forklift servisinde <strong class="theme-text">ortama uygun çalışma</strong> gerektirir. '
                   'Gıda tesislerinde hijyen, kimya tesislerinde ise güvenlik protokolleri öne çıkar.') +
                 ul(['Gıda tesisleri: hijyen kurallarına uyum, gıda sınıfı yağ seçimi',
                     'Kimya tesisleri: kimyasala dayanıklı malzeme, güvenli çalışma izni',
                     'Plastik/metal: tozlu ortam, filtre ve soğutma yükü',
                     'Soğuk hava depoları: düşük sıcaklıkta akü ve hidrolik davranışı'])),
            kart('Gıda ve soğuk hava tesislerinde dikkat ettiklerimiz',
                 p('Gıda üretim alanına giren forklift, bir üretim ekipmanı gibi değerlendirilmelidir. Yağ kaçağı '
                   'ürün kontaminasyonu riski taşır; bu yüzden bu tesislerde hidrolik sistem kontrolü daha sık yapılır.') +
                 ul(['Hidrolik kaçak kontrolü (kontaminasyon riski)',
                     'Gıda sınıfı hidrolik yağ seçeneği',
                     'Soğuk hava deposunda akü kapasitesi ve şarj davranışı',
                     'Temizlik sonrası elektrik bağlantı ve konnektör kontrolü',
                     'Çalışma izni ve giriş protokollerine uyum'])),
            kart('Çiğli AOSB\'de hizmet kapsamı',
                 p('Bölgedeki tesislerde hem iç lojistik hem de üretim hattı beslemesinde forklift kullanılıyor. '
                   'Akülü ve LPG\'li makinalar ağırlıklı; bazı tesislerde dizel ağır hizmet makinaları da var.') +
                 ul(['Akülü forklift ve reach truck — soğuk hava ve depo',
                     'LPG\'li forklift — kapalı üretim alanı',
                     'Dizel forklift — açık saha ve ağır yük',
                     'Periyodik bakım ve İSG kontrol hazırlığı',
                     'Elektronik kart ve akü sistemleri'])),
            kart('Sık sorulan sorular', faq([
                ('Gıda tesisine uygun servis veriyor musunuz?',
                 'Evet. Hijyen kurallarına uygun çalışıyor, gerekli durumda gıda sınıfı yağ kullanıyoruz. '
                 'Tesisinizin giriş ve çalışma izni protokollerine uyarız.'),
                ('Soğuk hava deposunda bakım yapılabiliyor mu?',
                 'Evet, ancak akü ve hidrolik davranışı düşük sıcaklıkta farklıdır. Bakım planlamasında '
                 'bu faktörü dikkate alıyoruz.'),
                ('Çiğli\'ye ne kadar sürede geliyorsunuz?',
                 'Işıkkent merkezliyiz; Çiğli\'ye mesafe kısa. Acil çağrılarda genellikle aynı gün içinde ulaşıyoruz.'),
                ('Gıda tesisinde bakım nasıl zamanlanır?',
                 'Üretim ve yıkama programı ile sevkiyat arasındaki pencereyi tesis kalite ekibiyle belirliyoruz. '
                 'Işıkkent’ten Çiğli AOSB’ye ulaşım yaklaşık 30–60 dakika sürebilir. Dar koridor istifleme '
                 'ekipmanının mast ve fren testini ürün trafiğinden ayrı yapmak için mesai sonrası randevu öneriyoruz.')
            ]))
        ],
    ),
    dict(
        slug='manisa-osb-forklift-servisi',
        dosya='manisa-osb-forklift-servisi.html',
        h1='Manisa OSB Forklift Servisi',
        title='Manisa OSB Forklift Servisi | 7/24 Yerinde Mobil Servis — ASN',
        desc='Manisa OSB\'ye düzenli mobil forklift servisi: filo bazlı bakım takvimi, yerinde arıza tespiti, motor ve şanzıman revizyonu. İzmir merkezli ekip, yazılı teklif.',
        og='ASN Özel Forklift Servisi Manisa OSB',
        icerik=[
            kart('Manisa OSB: büyük ölçekli üretim',
                 p('Manisa Organize Sanayi Bölgesi, Ege Bölgesi\'nin en büyük sanayi bölgelerinden biri. Buradaki '
                   'tesisler genellikle <strong class="theme-text">büyük filolar</strong> işletiyor ve çok vardiyalı '
                   'üretim yapıyor. Bu ölçekte bakım, tek tek makine değil filo yönetimi olarak ele alınmalıdır.') +
                 ul(['Büyük filo → makine bazlı bakım takvimi zorunlu',
                     'Çok vardiyalı üretim → yüksek çalışma saati',
                     'Ağır hizmet makinaları → revizyon talebi yüksek',
                     'Hat duruşu maliyeti yüksek → önleyici bakım kritik'])),
            kart('Manisa OSB\'ye hizmet modelimiz',
                 p('İzmir Işıkkent merkezliyiz; Manisa OSB\'ye düzenli güzergâhımız var. Büyük filolarda '
                   'planlı bakım takvimi oluşturup her makineyi sırayla ele alıyoruz. Bu, hem operasyonu '
                   'durdurmadan bakım yapmayı hem de arıza sürprizini azaltmayı sağlar.') +
                 ul(['Filo bazlı planlı bakım takvimi',
                     'Vardiya dışı randevu — üretimi durdurmadan',
                     'Hat duruşunu önlemek için kritik parça stok önerisi',
                     'Filo sicil dosyası ve düzenli raporlama'])),
            kart('Bölgede sık gördüğümüz makine ve arızalar',
                 p('Manisa OSB\'de otomotiv yan sanayi, beyaz eşya ve gıda tesisleri yoğun. Bu tesislerde '
                   'genellikle ağır hizmet dizel ve LPG\'li makinalar kullanılıyor; akülü filolar da hızla artıyor.') +
                 ul(['Ağır hizmet dizel forkliftlerde motor ve şanzıman yorulması',
                     'Yoğun vardiyada hidrolik silindir keçe kaçağı',
                     'LPG\'li makinalarda regülatör ve yakıt sistemi arızası',
                     'Akülü filolarda şarj altyapısı ve kart alarmları',
                     'Tozlu ortamda filtre ve radyatör tıkanması'])),
            kart('Sık sorulan sorular', faq([
                ('Manisa OSB\'ye geliyor musunuz?',
                 'Evet. İzmir Işıkkent merkezliyiz ve Manisa OSB\'ye düzenli hizmet veriyoruz. '
                 'Yol/ulaşım kalemi teklifte önceden yazılır.'),
                ('Büyük filo için özel çalışma modeliniz var mı?',
                 'Evet. 3 ve üzeri makine için Altın Filo paketi (aylık sabit abonelik) sunuyoruz: öncelikli '
                 'servis, parça indirimi ve filo sicil dosyası.'),
                ('Acil arızada ne kadar sürede gelirsiniz?',
                 'Manisa OSB\'ye mesafeye göre aynı gün içinde ulaşıyoruz. Acil çağrılarda telefon görüşmesinde '
                 'kesin süre bildirilir.'),
                ('JIT sevkiyatı olan tesiste bakım nasıl planlanır?',
                 'Beyaz eşya ve elektronik OEM tedarik zincirinde JIT sevkiyat saatleri ile vardiya değişimini '
                 'birlikte ele alıyoruz. Işıkkent’ten Manisa OSB’ye ulaşım yaklaşık 50–80 dakika sürebilir. '
                 'Uzun mesafe seyir yapan forkliftlerde lastik, fren ve soğutma kontrolünü sevkiyat öncesine almayı öneriyoruz.')
            ]))
        ],
    ),
    dict(
        slug='aliaga-osb-forklift-servisi',
        dosya='aliaga-osb-forklift-servisi.html',
        h1='Aliağa OSB Forklift Servisi',
        title='Aliağa OSB Forklift Servisi | Ağır Hizmet & Liman — ASN',
        desc='Aliağa OSB ve liman bölgesinde forklift servisi: ağır hizmet makinaları ve tuzlu korozyonlu ortamda korozyon, bağlantı oksidi ve topraklama kontrollü bakım.',
        og='ASN Özel Forklift Servisi Aliağa OSB',
        icerik=[
            kart('Aliağa: ağır hizmet ve deniz ortamı',
                 p('Aliağa Organize Sanayi Bölgesi; demir-çelik, gemi söküm, kimya ve liman operasyonlarının '
                   'yoğun olduğu bir bölge. Buradaki forkliftler <strong class="theme-text">ağır hizmet</strong> '
                   'koşullarında ve genellikle <strong class="theme-text">tuzlu/korozif deniz ortamında</strong> çalışır. '
                   'Bu iki faktör bakım stratejisini doğrudan değiştirir.') +
                 ul(['Ağır hizmet: yüksek tonaj, sürekli çalışma, şasi/mast yorulması',
                     'Deniz ortamı: tuzlu hava → korozyon, elektrik bağlantı oksidi',
                     'Toz ve duman: filtre ve soğutma sistemi yükü',
                     'Liman operasyonu: 7/24 vardiya, duruş maliyeti yüksek'])),
            kart('Korozif ortamda bakım farkı',
                 p('Tuzlu hava, normal bir sahada yıllarca sorun çıkarmayan bağlantıları aylar içinde oksitleyebilir. '
                   'Bu yüzden Aliağa bölgesinde elektrik bağlantı ve korozyon kontrolünü bakım kapsamına '
                   '<strong class="theme-text">ayrı bir kalem</strong> olarak ekliyoruz.') +
                 ul(['Konnektör ve kutup başı oksit/korozyon kontrolü',
                     'Şasi ve mast yüzey korozyon kontrolü, koruyucu uygulama önerisi',
                     'Hidrolik hortum ve rekor yüzey kontrolü',
                     'Topraklama ve kaçak akım ölçümü',
                     'Filtre ve soğutma sistemi daha sık kontrol'])),
            kart('Aliağa\'da hizmet kapsamı',
                 p('Bölgede ağır tonajlı dizel makinalar ve liman ekipmanı ağırlıklı. Bu makinalarda motor, '
                   'şanzıman ve hidrolik revizyon talebi yüksek; ayrıca ağır yük nedeniyle çatal ve mast '
                   'yorulması sık görülüyor.') +
                 ul(['Ağır hizmet dizel forklift (5–16 ton)',
                     'Liman / iskele istif ekipmanı',
                     'Motor, şanzıman ve diferansiyel revizyonu',
                     'Çatal aşınma ölçümü ve mast yorulma kontrolü',
                     'Korozyon önleyici bakım uygulamaları'])),
            kart('Sık sorulan sorular', faq([
                ('Aliağa\'ya geliyor musunuz?',
                 'Evet. İzmir Işıkkent merkezliyiz ve Aliağa OSB ile liman bölgesine düzenli hizmet veriyoruz.'),
                ('Ağır tonajlı makinalara bakıyor musunuz?',
                 'Evet. 5–16 ton aralığındaki ağır hizmet forkliftlerde motor, şanzıman ve hidrolik revizyonu yapıyoruz.'),
                ('Tuzlu ortam için özel bir uygulamanız var mı?',
                 'Korozyon kontrolünü bakım kapsamına ayrı kalem olarak ekliyoruz: bağlantı oksidi, yüzey '
                 'korozyonu ve topraklama ölçümü. Bu, deniz ortamında arıza sıklığını belirgin azaltır.'),
                ('Liman sahasında bakım ne zaman planlanmalı?',
                 'Gemi, konteyner elleçleme ve geri dönüşüm sahasındaki yük trafiğinin izin verdiği pencereyi '
                 'saha yetkilisiyle seçiyoruz. Işıkkent’ten Aliağa’ya ulaşım yaklaşık 60–90 dakika sürebilir. '
                 'Ağır hizmet dizel ve LPG’li makinelerde hafta sonu bakımı, uzun test sürüşü için daha uygundur.')
            ]))
        ],
    ),
]


# ═══════════════════════════════════════════════════════════════════════════
# SAYFAYA ÖZGÜ EK İÇERİK (SSS kartından önce eklenir) — 700+ kelime hedefi
# ═══════════════════════════════════════════════════════════════════════════

EK = {
    'mobil-forklift-servisi': [
        kart('Çağrıdan kapatmaya: mobil servis akışı',
             p('Şeffaf ilerlemeyen mobil servis, makine duruşunu uzatmaktan başka işe yaramaz. Çağrı anından '
               'iş kapatmaya kadar her adımı kayıt altına alıyoruz:') +
             ul(['1) Çağrı ve ön yönlendirme: marka-model, saat sayacı, arıza belirtisi ve hata kodu fotoğrafını '
                 'WhatsApp veya telefondan alıyor, ilk değerlendirmeyi hemen yapıyoruz',
                 '2) Donanım ve parça hazırlığı: tahmini arıza grubuna göre araç stokundan keçe, filtre, hortum, '
                 'sigorta, kontaktör gibi malzemeler yüklenir',
                 '3) Sahada teşhis: diyagnostik bağlantı, basınç ve gerilim ölçümü, görsel kaçak muayenesi',
                 '4) Yazılı teklif ve onay: kalem kalem teklif sunulur; onayınız olmadan tek parça değiştirilmez',
                 '5) Test ve teslim: yüksüz ve yüklü fonksiyon testi, iş emri, ölçüm kaydı ve garanti belgesi'])),
    ],
    'periyodik-bakim': [
        kart('Bakım planı nasıl kurulur? Saat sayacı okuma düzeni',
             p('Bakım takviminin temeli makinenin saat sayacıdır. Sayaç arızalıysa veya okunmuyorsa üretici '
               'saat yerine takvim varsayılır ve bu genellikle bakımın gecikmesi anlamına gelir. Önerdiğimiz düzen:') +
             ul(['Sayaç değerini her hafta aynı gün okuyup makine kartına yazın; ortalama günlük kullanım saatiniz',
                 'Ağır toz, üç vardiya veya tam yükle çalışma varsa üreticinin "ağır şart" aralığını uygulayın — '
                 'genellikle normal aralığın yarısı kadar',
                 'Sezonluk yoğun çalışma dönemlerinde (hasat, liman yoğunluğu) bakımı saat dolmadan öne çekin',
                 'Yeni revizyon sonrası ilk 50–100 saat: kaçak ve bağlantı kontrolü — "ilk devreye alma kontrolü"',
                 'Bakım saatini geçiren makine sıraya alınmaz; önce risk değerlendirmesi yapılır'],
                ),
             p('Geciken bakımın tipik faturası: tıkanan yağ filtresi turbo ve yatak aşınmasına, tıkanan hidrolik '
               'dönüş filtresi pompa kavitasyonuna, gerginlik farkı bozulmuş asansör zinciri mast ve makara '
               'hasarına, ömrü bitmiş fren balatası kampana yüzeyinin çizilmesine dönüşür. Her birinde onarım '
               'maliyeti bakım maliyetinin kat kat üzerindedir.')),
    ],
    'motor-sanziman-revizyonu': [
        kart('Ölçüm yoksa revizyon kararı yoktur',
             p('Revizyon pahalı bir işlemdir ve yalnızca ölçümle gerekçelendirilmelidir. Karar öncesi uyguladığımız '
               'temel ölçümler:') +
             ul(['Silindir kompresyonu: her silindir ayrı ölçülür; silindirler arası belirgin fark kaçak işaretidir',
                 'Sıcak rölantide yağ basıncı: üretici alt sınırının altı, pompa veya yatak aşınmasına işaret eder',
                 'Şanzıman uygulama basıncı: düşük basınç pompa aşınması, valf kaçağı veya tıkalı filtre demektir',
                 'Tork konvertör kontrolü: serbest dönüş ve kilitlenme davranışı, tek yönlü kavrama muayenesi',
                 'Şanzıman yağı gözlemi: metal parlaklığı ve yanık koku balata ömrünün bittiğini gösterir'],
                ),
             p('Aynı belirtiler basit bir ayar, düşük yağ seviyesi veya tıkalı filtre kaynaklı da olabilir. Ölçüm '
               'yapmadan "şanzıman bitmiş" raporu vermiyoruz; alt sınırda bir parça varsa önce onu söylüyoruz.')),
    ],
    'hidrolik-sistem-onarimi': [
        kart('Hidrolik yağ: sistemin görünmez parçası',
             p('Hidrolik arızaların önemli bir bölümü yağdan kaynaklanır. Yağ, yalnızca güç iletmez; soğutur, '
               'yağlar ve kirlilik taşır. Bakımında baktığımız noktalar:') +
             ul(['Viskozite sınıfı üretici spesifikasyonuna göre seçilir (yaygın sınıf ISO VG 32 / VG 46); '
                 'yanlış viskozite pompa sesi, düşük hız ve ısınma olarak geri döner',
                 'Çalışma yağ sıcaklığı sürekli 80 °C üzerindeyse soğutucu tıkanıklığı veya valf iç kaçak aranır',
                 'Yağ sütümsü renkteyse su karışımı vardır; Conta ve soğutucu sızıntısı araştırılır',
                 'Filtre tıkanma göstergesi kırmızı bölgede ise ertelemeden değişim yapılır',
                 'Keçe değişiminde mil yüzeyi kontrolsüz keçe takılmaz: çizik mil yeni keçeyi de bozar'],
                ),
             p('Sistem havası da performans düşürür: kabarcıklı yağ, titrek kaldırma ve pompada kavitasyon sesi '
               'tipik belirtilerdir. Onarım sonrası sistemi prosedüre uygun havasını alarak teslim ediyoruz.')),
    ],
    'aku-ve-elektronik-sistemler': [
        kart('Şarj sistemi: aküden ayrı düşünülmemeli',
             p('"Akü bitti" denen şikâyetlerin azımsanmayacak kısmının kaynağı akü değil şarj altyapısıdır. '
               'Bu yüzden ölçümü üç noktada yapıyoruz: akü, redresör ve bağlantı hattı.') +
             ul(['Üç aşamalı şarj: hızlı dolum, tamamlama, bakım (float) — faz gerilimleri redresörde ölçülür',
                 'Fiş ve kablo hattı: ark izi, ısınmış konnektör, çatlak izolasyon; yük altında voltaj düşümüne neden olur',
                 'Otomatik su verme arızası hücreleri kuru bırakır ve sülfatlaşma başlatır',
                 'Dengeleme şarjı yapılmayan akülerde hücreler arası voltaj farkı büyür, kapasite düşer',
                 'Şarj odası havalandırması ve göz duşu: hidrojen gazı birikimi iş güvenliği riskidir'],
                ),
             p('Kart tarafında dürüst sınırımız: soğuk lehim çatlakları, şişmiş kondansatörler ve hasarlı güç '
               'transistörleri sıklıkla onarılabilir; koruma katmanlı ve yazılıma bağlı bazı kartlara ise teknik '
               'olarak müdahale edilemez. Hangi durumda onarım, hangi durumda değişim önerdiğimizi ölçümden '
               'sonra gerekçesiyle yazıyoruz.')),
    ],
    'yedek-parca': [
        kart('Doğru parça: plaka ve seri numarası disiplinleri',
             p('Yanlış parça, hem para hem gün kaybıdır. Sipariş disiplinimiz:') +
             ul(['Model plakasındaki marka, model, seri numarası ve kapasite bilgisi olmadan parça siparişi açmıyoruz',
                 'Aynı modelin farklı üretim yıllarında parça değişebilir; seri aralığına göre seçim yapıyoruz',
                 'Parça numarasını ve görselini sipariş onayında size gösteriyoruz',
                 'Geçici çözümler (sargı, takoz, bypass) iş emrinde açıkça yazılır; takip onarımı planlanır'],
                ),
             p('Dolgu lastikte doğru eşleşme yalnız ebat demek değildir: jant çapı (ör. 700-12, 8.25-15, 23x9-10), '
               'jant kanadı uyumu ve montaj sonrası bijon tork değerinin üretici verisine göre uygulanması '
               'birlikte kontrol edilir. Aşınmış lastikle çalışmak fren mesafesini ve yokuş dengesini bozar.')),
    ],
    'izmir-forklift-servisi': [
        kart('İzmir genelinde çalışma modelimiz',
             p('İzmir bir ucundan diğer ucuna uzun bir coğrafya. Servisi planlarken bölgeye göre öncelik '
               'belirliyoruz:') +
             ul(['Acil çağrılarda operasyon durduran arızalar önceliklidir; konuma göre en yakın araç yönlendirilir',
                 'Planlı bakım ziyaretleri haftalık bloklar hâlinde planlanır; aynı sahada birkaç makine tek '
                 'ziyarette alınır',
                 'Ataşmanlı makinalar (klas, döner başlık, makaslı platform) için kontrol listesine ataşman '
                 'hidroliği ve bağlantı elemanları eklenir',
                 'Şehir dışı sahalar için yol kalemi teklifte açıkça yazar; sürpriz maliyet çıkarmıyoruz'],
                ),
             p('Filo büyüklüğüne göre önerimiz de değişir: tek iki makinede periyodik bakım + kritik sarf stoğu '
               'listesi yeterliken, on makinenin üzerinde makine bazlı saat takvimi, sicil dosyası ve aylık '
               'durum raporu gerekir. Bu planlamayı ücretsiz ön değerlendirmede birlikte yapıyoruz.')),
    ],
    'izmir-isikkent-forklift-servisi': [
        kart('Bölgede çalışırken dikkat ettiğimiz operasyonel gerçekler',
             p('Işıkkent temposu yüksek bir bölge: sabah ve akşam sevkiyat saatlerinde rampalar dolu, koridorlar '
               'meşguldur. Servis planını bu tempoya göre yapıyoruz:') +
             ul(['Müdahale saatini depo şefi ve operatörle önceliklendirerek planlıyoruz; operasyonu '
                 'biz durdurmuyoruz',
                 'Reach truck ve dar koridor makinalarında çatal ucu açılması ile çatal kilit pimi kontrolü '
                 'rutin adımlarımızdandır',
                 'Rampa eşiklerine çarpmış forkliftlerde tampon, çatal taşıyıcı ve tilt bağlantılarını ayrıca kontrol ederiz',
                 'Saha elektriği (380 V hat, uzatma kablosu kalitesi) şarj verimini etkiler; ölçmeden geçmeyiz'],
                ),
             p('Aynı gün ulaşmayı hedefliyoruz; kesin süreyi yoğunluk ve konuma göre telefon teyidiyle '
               'veriyoruz. Hedef vermek yerine teyit vermek, plan yapan işletme için daha değerlidir.')),
    ],
    'kemalpasa-osb-forklift-servisi': [
        kart('OSB tesislerinde iş izni ve saha disiplini',
             p('Organize sanayi sitesinde üretim sahasına girmek ayrı bir disiplindir. Randevu öncesinde '
               'tesis gereksinimlerini netleştiriyoruz:') +
             ul(['İş izni, giriş eğitimi ve İSG kuralları: evrak ve kişisel koruyucu donanım eksiksiz geliriz',
                 'Kaynak ve taşlama gibi sıcak iş gerektiren onarımlar için sıcak iş iznini işlem öncesi alırız',
                 'Vardiya boşlukları ve haftalık bakım penceresine göre randevu planlarız',
                 'Atık yönetimi: kullanılmış yağ, filtre ve akü malzemesinin lisanslı bertaraf sürecine '
                 'uygun şekilde teslimini belgeleriz'],
                ),
             p('Örnek plan — üç vardiya çalışan dört makinelik bir filo: makine başına aylık 250 saatlik temel '
               'bakım penceresi, yılda iki kez 1000 saatlik genişletilmiş bakım (şanzıman ve hidrolik yağ dahil), '
               'yıl sonunda makine bazlı durum raporu ve stok önerisi. Bu düzen, plansız duruşları belirgin '
               'azaltır; sayılar her tesiste farklı olur, hedefi birlikte belirleriz.')),
    ],
    'cigli-aosb-forklift-servisi': [
        kart('Hassas üretim ortamlarında servis disiplini',
             p('Üretim ortamı servis prosedürünü belirler. Tesis tipine göre uyguladığımız ek adımlar:') +
             ul(['Gıda alanında yağ kaçağı doğrudan kontaminasyon riskidir: üretim alanına girmeden kaçak '
                 'muayenesi, işlem sırasında damlama koruması',
                 'Un, plastik granül ve kimyasal tozlu alanlarda elektrik panosu ve konnektörleri işlem '
                 'sonrası basınçlı hava ile temizler ve kontrol ederiz',
                 'Yıkamalı (wash-down) makinalarda: su temas riski olan yataklar, konnektör ve motor '
                 'havalandırması ayrı kontrol listesindedir',
                 'Soğuk hava deposu akülerinde kapasite düşüşü ve yoğuşma kaynaklı oksitlenme her '
                 'bakımda ayrıca raporlanır'],
                ),
             p('Kalite ve müşteri denetimleri için servis kaydı, ölçüm değerleri ve iş emri numarası talep '
               'edebilirsiniz; tüm işlemlerimizde bu belgeleri standart olarak sunuyoruz.')),
    ],
    'manisa-osb-forklift-servisi': [
        kart('Büyük filolarda kayıt ve raporlama düzeni',
             p('Manisa OSB ölçeğinde bakım, "çağrıl ve gel" modeliyle sürdürülemez. Önerdiğimiz ve uyguladığımız düzen:') +
             ul(['Makine envanter dosyası: plaka bilgisi, saat sayacı geçmişi, iş emri ve arıza kayıtları',
                 '250/500/1000/2000 saat pencerelerine göre randevu planı; aynı haftaya yığılmayı önleyen takvim',
                 'Aylık özet raporu: yapılan işlemler, toplam maliyet, tekrar eden arızalar ve öneriler',
                 'Kritik sarf stoğu: filtre, keçe, balata, kontaktör, sigorta — tesisin yoğunluğuna göre liste'],
                ),
             p('Tekrarlayan arızalarda dürüst maliyet analizi yapıyoruz: bir makine aynı grupta üçüncü kez '
               'arıza yaptıysa revizyon, yenileme ve yeni makine karşılaştırmasını yazılı sunarız. '
               '"Tamir edilebilir" diye sınırsız tamir önermiyoruz; filo ekonomisi kararı sizin kararınızdır, '
               'biz veri tarafını eksiksiz getiririz.')),
    ],
    'aliaga-osb-forklift-servisi': [
        kart('Ağır tonaj ve darbeli yük: yorulma kontrol adımları',
             p('Liman ve demir-çelik sahalarında makinalar isim etiketindeki kapasitenin ötesinde bir '
               'yük profiliyle çalışır: darbeli yükleme, ani yön değişimi, uzun vardiyalar. Yorulma '
               'kontrollerimiz:') +
             ul(['Mast profili ve kaynak dikişlerinde çatlak taraması; şüpheli bölgelerde penetrant (çatlak '
                 'kontrol) muayenesi önerilir',
                 'Çatal topuk ve taban kalınlığı kalibreli kumpasla ölçülür; sınır aşan çatal yenisiyle '
                 'değiştirilir — kaynak dolgu güvenlik nedeniyle önerilmez',
                 'Burç-pim boşlukları ölçümü: milimetrenin kesirlerindeki fark, yük altında savrulma ve '
                 'kontrol kaybı demektir',
                 'Dingil pivot ve salıncak burçları darbeli yüklemede ilk gevşeyen noktalardır; boşluk '
                 'kontrolü rutinimizdedir',
                 'Klas, bobin tutucu gibi ataşmanlarda ataşman hidroliği ayrı basınç testine tabidir'],
                ),
             p('Bu kontroller sonucunda raporluyoruz: hangi parça sınırda, ne kadar ömür kaldı, değişim '
               'planı nedir. Ağır hizmet sınıfında "kırılınca değiştir" yaklaşımı iş kazası riskidir.')),
    ],
}

# Hizmet ↔ bölge çapraz linkleri (her sayfada en az 3 iç link + Footer dışı)
ILISKILER = {
    'mobil-forklift-servisi': [
        ('/periyodik-bakim', 'Periyodik Forklift Bakımı saat protokolleri'),
        ('/aku-ve-elektronik-sistemler', 'Akü ve elektronik sistem onarımı'),
        ('/izmir-forklift-servisi', 'İzmir Forklift Servisi'),
        ('/kemalpasa-osb-forklift-servisi', 'Kemalpaşa OSB servisi'),
        ('/manisa-osb-forklift-servisi', 'Manisa OSB servisi'),
    ],
    'periyodik-bakim': [
        ('/motor-sanziman-revizyonu', 'Motor ve şanzıman revizyonu'),
        ('/yedek-parca', 'Yedek parça ve dolgu lastik'),
        ('/izmir-forklift-servisi', 'İzmir Forklift Servisi'),
        ('/kemalpasa-osb-forklift-servisi', 'Kemalpaşa OSB servisi'),
        ('/aliaga-osb-forklift-servisi', 'Aliağa OSB servisi'),
    ],
    'motor-sanziman-revizyonu': [
        ('/hidrolik-sistem-onarimi', 'Hidrolik sistem onarımı'),
        ('/periyodik-bakim', 'Periyodik bakım protokolleri'),
        ('/kemalpasa-osb-forklift-servisi', 'Kemalpaşa OSB servisi'),
        ('/aliaga-osb-forklift-servisi', 'Aliağa OSB servisi'),
        ('/manisa-osb-forklift-servisi', 'Manisa OSB servisi'),
    ],
    'hidrolik-sistem-onarimi': [
        ('/mobil-forklift-servisi', 'Mobil forklift servisi'),
        ('/motor-sanziman-revizyonu', 'Motor ve şanzıman revizyonu'),
        ('/izmir-forklift-servisi', 'İzmir Forklift Servisi'),
        ('/izmir-isikkent-forklift-servisi', 'Işıkkent servisi'),
        ('/cigli-aosb-forklift-servisi', 'Çiğli AOSB servisi'),
    ],
    'aku-ve-elektronik-sistemler': [
        ('/mobil-forklift-servisi', 'Mobil forklift servisi'),
        ('/yedek-parca', 'Yedek parça ve dolgu lastik'),
        ('/izmir-isikkent-forklift-servisi', 'Işıkkent servisi'),
        ('/izmir-forklift-servisi', 'İzmir Forklift Servisi'),
        ('/cigli-aosb-forklift-servisi', 'Çiğli AOSB servisi'),
    ],
    'yedek-parca': [
        ('/periyodik-bakim', 'Periyodik bakım protokolleri'),
        ('/mobil-forklift-servisi', 'Mobil forklift servisi'),
        ('/aliaga-osb-forklift-servisi', 'Aliağa OSB servisi'),
        ('/kemalpasa-osb-forklift-servisi', 'Kemalpaşa OSB servisi'),
        ('/izmir-forklift-servisi', 'İzmir Forklift Servisi'),
    ],
    'izmir-forklift-servisi': [
        ('/mobil-forklift-servisi', 'Mobil forklift servisi'),
        ('/periyodik-bakim', 'Periyodik bakım protokolleri'),
        ('/hidrolik-sistem-onarimi', 'Hidrolik sistem onarımı'),
        ('/aku-ve-elektronik-sistemler', 'Akü ve elektronik sistem onarımı'),
    ],
    'izmir-isikkent-forklift-servisi': [
        ('/izmir-forklift-servisi', 'İzmir Forklift Servisi'),
        ('/mobil-forklift-servisi', 'Mobil forklift servisi'),
        ('/aku-ve-elektronik-sistemler', 'Akü ve elektronik sistem onarımı'),
        ('/yedek-parca', 'Yedek parça ve dolgu lastik'),
    ],
    'kemalpasa-osb-forklift-servisi': [
        ('/izmir-forklift-servisi', 'İzmir Forklift Servisi'),
        ('/periyodik-bakim', 'Periyodik bakım protokolleri'),
        ('/motor-sanziman-revizyonu', 'Motor ve şanzıman revizyonu'),
        ('/yedek-parca', 'Yedek parça ve dolgu lastik'),
    ],
    'cigli-aosb-forklift-servisi': [
        ('/izmir-forklift-servisi', 'İzmir Forklift Servisi'),
        ('/periyodik-bakim', 'Periyodik bakım protokolleri'),
        ('/aku-ve-elektronik-sistemler', 'Akü ve elektronik sistem onarımı'),
        ('/hidrolik-sistem-onarimi', 'Hidrolik sistem onarımı'),
    ],
    'manisa-osb-forklift-servisi': [
        ('/izmir-forklift-servisi', 'İzmir Forklift Servisi'),
        ('/motor-sanziman-revizyonu', 'Motor ve şanzıman revizyonu'),
        ('/periyodik-bakim', 'Periyodik bakım protokolleri'),
        ('/yedek-parca', 'Yedek parça ve dolgu lastik'),
    ],
    'aliaga-osb-forklift-servisi': [
        ('/izmir-forklift-servisi', 'İzmir Forklift Servisi'),
        ('/motor-sanziman-revizyonu', 'Motor ve şanzıman revizyonu'),
        ('/hidrolik-sistem-onarimi', 'Hidrolik sistem onarımı'),
        ('/yedek-parca', 'Yedek parça ve dolgu lastik'),
    ],
}

BOLGE_KAPSAM = {
    'izmir-forklift-servisi': 'İzmir ve ilçeleri, Türkiye',
    'izmir-isikkent-forklift-servisi': 'İzmir Işıkkent ve çevresi',
    'kemalpasa-osb-forklift-servisi': 'Kemalpaşa OSB, İzmir',
    'cigli-aosb-forklift-servisi': 'Çiğli Atatürk OSB, İzmir',
    'manisa-osb-forklift-servisi': 'Manisa Organize Sanayi Bölgesi',
    'aliaga-osb-forklift-servisi': 'Aliağa OSB ve liman bölgesi, İzmir',
}


# ═══════════════════════════════════════════════════════════════════════════
# SAYFAYA ÖZGÜ EK İÇERİK — SSS kartından önce birleştirilir (700+ kelime hedefi)
# ═══════════════════════════════════════════════════════════════════════════

EK = {
    'mobil-forklift-servisi': [
        kart('Mobil servis aracında standart donanım',
             p('Mobil servis aracı, tam donanımlı bir seyyar atölye işlevi gördüğü sürece değerlidir. '
               'Işıkkent üssünden sevk ettiğimiz araçlarda standart olarak bulunan ekipman:') +
             ul(['Curtis, ZAPI ve Sevcon sürücü sistemleri için bilgisayarlı diyagnostik bağlantı setleri',
                 'Hidrolik test saati (0–500 bar) ve basınç hortumu seti',
                 'Multimetre, pens ampermetre, yoğunluk ölçer (bome) ve hücre voltaj followerı',
                 'Tork anahtarı seti, keçe ve somun sökme aparatları',
                 'Jeneratör, kaynak makinesi ve portatif aydınlatma',
                 'Yaygın filtre, hortum, keçe takımı, sigorta, kontaktör ve şalter stok setleri'],
                ),
             p('Çağrı sırasında makinenin marka-model ve kapasitesini, saat sayacı değerini, ekrandaki hata '
               'kodunun fotoğrafını ve sahanızın giriş bilgisini hazırlamanız; ekibimizin doğru donanımla tek '
               'seferde gelmesini sağlar. Arıza vakalarının büyük bölümü bu sayede ilk ziyarette kapatılır.')),
    ],
    'periyodik-bakim': [
        kart('Saat sayacı takibi ve geciken bakımın gerçek faturası',
             p('Bakım planının temeli makinenin saat sayacıdır. Sayaç arızalı ya da okunmuyorsa takvim '
               'varsayımına geçilir; bu da çoğunlukla bakımın gecikmesi anlamına gelir. Önerdiğimiz takip düzeni:') +
             ul(['Sayaç değerini her hafta aynı gün okuyup makine kartına kaydedin',
                 'Ağır toz, üç vardiya veya tam yüke yakın çalışma varsa üreticinin "ağır şart" aralığını uygulayın — '
                 'çoğu markada normal aralığın yarısı kadardır',
                 'Liman, hasat gibi sezonluk yoğun dönemlerde bakımı saat dolmadan öne çekin',
                 'Yeni revizyon geçirmiş makinede ilk 50–100 saatte "ilk servis kontrolü": kaçak ve bağlantı sıkılığı'],
                ),
             p('Geciken bakımın tipik faturası: tıkanan yağ filtresi turbo ve yatak aşınmasına, tıkalı hidrolik '
               'dönüş filtresi pompa kavitasyonuna, gerginliği bozulan asansör zinciri mast ve makara hasarına, '
               'ömrü biten fren balatası kampana yüzeyi çizilmesine dönüşür. Bu arızaların her birinde onarım '
               'maliyeti, yapılmayan bakımın maliyetinin kat kat üzerindedir.')),
    ],
    'motor-sanziman-revizyonu': [
        kart('Ölçüm yoksa revizyon kararı yoktur',
             p('Revizyon pahalı bir işlemdir ve belirtilerle değil ölçümle gerekçelendirilmelidir. Karar '
               'öncesinde uyguladığımız temel ölçümler:') +
             ul(['Silindir kompresyonu: her silindir ayrı ölçülür; silindirler arası fark kaçak değerlendirmesinin basisidir',
                 'İş sıcaklığında motor yağı basıncı: üretici alt sınırının altı, pompa veya yatak aşınmasına işaret eder',
                 'Şanzıman hidrolik basıncı: düşük basınç pompa aşınması, valf kaçağı veya tıkalı filtre anlamına gelebilir',
                 'Tork konvertör kontrolü: serbest dönme ve kilitlenme davranışına göre görsel-mekanik muayene',
                 'Şanzıman yağı gözlemi: metal parlaklığı ve yanık koku balata ömrünün sonunu gösterir'],
                ),
             p('Aynı belirtiler basit bir ayarsızlık, düşük yağ seviyesi veya tıkalı filtreden de kaynaklanabilir. '
               'Ölçüm yapmadan "şanzıman bitti" raporu vermiyoruz; neden alt seviyeli bir parça ise önce onu '
               'söylüyor, revizyon gerekiyorsa sayılarla sunuyoruz.')),
    ],
    'hidrolik-sistem-onarimi': [
        kart('Hidrolik yağ: sistemin görünmez parçası',
             p('Hidrolik arızaların önemli bir kısmının kaynağı yağdır. Yağ yalnızca güç iletmez; soğutur, '
               'yağlar ve kirleticiyi taşır. Yağ ve temizlik disiplinimiz:') +
             ul(['Viskozite sınıfı üretici spesifikasyonuna göre seçilir (yaygın ISO VG 32 / VG 46); yanlış sınıf '
                 'pompa sesi, ısınma ve yavaş kaldırma olarak geri döner',
                 'Yağ sıcaklığı sürekli 80 °C üzerindeyse soğutucu tıkanıklığı veya valf iç kaçağı araştırılır',
                 'Yağ sütümsü görünüyorsa su karışımı vardır; conta ve soğutucu sızıntısı aranır',
                 'Filtre tıkanma göstergesi kırmızıdaysa değişim ertelenmez',
                 'Keçe değişiminde mil yüzeyi kontrol edilmeden keçe takılmaz: çizik mil, yeni keçeyi de kısa '
                 'sürede bozar'],
                ),
             p('Sistem havası da performansı düşürür: köpüklü yağ, titrek kaldırma ve pompada kavitasyon sesi '
               'tipik belirtilerdir. Onarım sonrası sistemi prosedüre göre havasını alarak teslim ediyoruz.')),
    ],
    'aku-ve-elektronik-sistemler': [
        kart('Şarj sistemi: aküden ayrı düşünülemez',
             p('"Akü bitti" diye bildirilen şikâyetlerin azımsanmayacak kısmının kaynağı akü değil şarj '
               'altyapısıdır. Bu yüzden ölçümü üç noktada yapıyoruz: akü, redresör ve bağlantı hattı.') +
             ul(['Üç aşamalı şarj (hızlı dolum, tamamlama, bakım): redresörde faz gerilimi ve akım eğrisi ölçülür',
                 'Fiş, soket ve kablo hattı: ark izi, ısınmış konnektör, çatlak izolasyon — yük altında voltaj '
                 'düşümünün gizli nedenidir',
                 'Otomatik su verme sistemi arızası hücreleri kuru bırakır ve sülfatlaşmayı başlatır',
                 'Dengeleme (equalizing) şarjı düzenli yapılmayan akülerde hücreler arası voltaj farkı büyür',
                 'Şarj odası havalandırması ve göz duşu bakımı: hidrojen gazı birikimi iş güvenliği konusudur'],
                ),
             p('Kart tarafında dürüst sınırımız: soğuk lehim çatlakları, şişmiş kondansatörler ve hasarlı güç '
               'transistörleri sık onarılabilir; üretici korumalı veya yazılıma bağlı bazı kartlara ise teknik '
               'olarak müdahale edilemez. Hangi durumda onarım, hangi durumda değişim önerdiğimizi ölçüm '
               'sonrasında gerekçesiyle yazılı bildiririz.')),
    ],
    'yedek-parca': [
        kart('Doğru parça: plaka ve seri numarası disiplini',
             p('Yanlış parça hem para hem gün kaybıdır. Sipariş sırasındaki disiplinimiz:') +
             ul(['Model plakasındaki marka, model, seri numarası ve kapasite bilgisi olmadan parça siparişi açmıyoruz',
                 'Aynı modelin üretim yıllarına göre parçası değişebildiğinden seçim seri aralığına göre yapılır',
                 'Parça numarasını ve mümkünse görselini sipariş onayında size gösteririz',
                 'Geçici çözümler (sargı, takoz, bypass) iş emrinde açıkça yazılır; takip onarımı planlanır'],
                ),
             p('Dolgu lastikte doğru eşleşme yalnızca ebat demek değildir: jant çapı (ör. 700-12, 8.25-15, '
               '23x9-10), kanat profili uyumu ve montaj sonrası bijon torkunun üretici değerine sıkılması '
               'birlikte kontrol edilir. Aşınmış dolgu lastikle çalışmak fren mesafesini uzatır, yokuş '
               'dengesini bozar ve yük altında devrilme riskini artırır.')),
    ],
    'izmir-forklift-servisi': [
        kart('İzmir genelinde çalışma modelimiz',
             p('İzmir bir ucundan diğer ucuna uzun bir coğrafya. Servisi planlarken bölgesel önceliklendirme yapıyoruz:') +
             ul(['Acil çağrılarda operasyonu durduran arızalar önceliklidir; konuma göre en uygun araç yönlendirilir',
                 'Planlı bakım ziyaretleri haftalık bloklar hâlinde planlanır; aynı sahada birden fazla makine '
                 'tek ziyarette alınır',
                 'Ataşmanlı makinalarda (klas, döner başlık, forklift platformu) ataşman hidroliği ve bağlantı '
                 'elemanları kontrol listesine eklenir',
                 'Şehir dışı sahalar için yol/ulaşım kalemi teklifte açıkça belirtilir'],
                ),
             p('Önerimiz filo büyüklüğüne göre değişir: 1–2 makinede periyodik bakım ile kritik sarf stok '
               'listesi yeterliyken; 10 makine üzerinde makine başına saat takvimi, sicil dosyası ve aylık '
               'durum raporu gerekir. Bu planlamayı ücretsiz ön değerlendirmede birlikte yapıyoruz.')),
    ],
    'izmir-isikkent-forklift-servisi': [
        kart('Bölgenin operasyonel gerçeklerine göre planlama',
             p('Işıkkent yüksek tempolu bir bölge: sabah ve akşam sevkiyat saatlerinde rampalar dolu, '
               'koridorlar yoğun. Servis planını bu tempoya göre yapıyoruz:') +
             ul(['Müdahale saatini depo şefi ve operatörle öncelendirerek planlarız — operasyonu biz durdurmuyoruz',
                 'Dar koridor makinalarında (reach truck) çatal ucu açılması ve çatal kilit pimi kontrolü '
                 'rutin adımımızdır',
                 'Rampa ağzına çarpmış forkliftlerde tampon, çatal taşıyıcı ve tilt bağlantıları ayrıca kontrol edilir',
                 'Saha elektriği (380 V priz, uzatma kablosu kalitesi) şarj verimini etkiler; ölçmeden geçmeyiz'],
                ),
             p('Aynı gün ulaşmayı hedefliyoruz; kesin süreyi yoğunluk ve konuma göre telefonla teyit '
               'ediyoruz. Söz vermek yerine teyit vermek, plan yapmak zorundaki bir işletme için daha '
               'değerlidir.')),
    ],
    'kemalpasa-osb-forklift-servisi': [
        kart('OSB iş izni disiplini ve örnek bakım planı',
             p('Organize sanayi bölgesinde üretim sahasına girmek ayrı bir disiplindir. Randevu öncesi tesis '
               'gereksinimlerini netleştiririz:') +
             ul(['İş izni, giriş eğitimi ve İSG kuralları: evrak ve kişisel koruyucu donanım eksiksiz geliriz',
                 'Kaynak ve taşlama gerektiren onarımlarda sıcak iş izni işlem öncesi alınır',
                 'Vardiya boşlukları ve haftalık bakım penceresine göre randevu planlanır',
                 'Atık yönetimi: kullanılmış yağ ve filtre malzemesinin lisanslı bertaraf sürecine uygun '
                 'teslimi belgelenir'],
                ),
             p('Örnek plan — üç vardiya çalışan dört makinelik filo: makine başına aylık 250 saatlik temel '
               'bakım penceresi; yılda iki kez 1000 saatlik genişletilmiş bakım (şanzıman ve hidrolik yağ dahil); '
               'yıl sonunda makine bazlı durum raporu ve yedek parça önerisi. Bu düzen plansız duruşları '
               'belirgin azaltır; sayılar her tesiste farklıdır, hedefi birlikte belirleriz.')),
    ],
    'cigli-aosb-forklift-servisi': [
        kart('Hassas üretim ortamlarında servis disiplini',
             p('Üretim ortamı servis prosedürünü belirler. Tesis tipine göre uyguladığımız ek adımlar:') +
             ul(['Gıda tesisinde tek damla yağ kaçağı kontaminasyon riskidir: üretim alanına girmeden kaçak '
                 'muayenesi, işlem sırasında damlama koruması',
                 'Un, plastik granül ve kimyasal tozlu alanlarda elektrik panosu ve konnektörler işlem sonrası '
                 'kuru hava ile temizlenip kontrol edilir',
                 'Wash-down (yıkanabilir) makinalarda su temas riskli yataklar, konnektörler ve motor '
                 'havalandırması ayrı kontrol listesindedir',
                 'Soğuk hava deposu akülerinde kapasite düşüşü ve yoğuşma kaynaklı oksitlenme her bakımda '
                 'ayrıca raporlanır'],
                ),
             p('Denetim ve kalite kontrolleri için servis kaydı, ölçüm değerleri ve iş emri numarası '
               'isteyebilirsiniz; bütün işlemlerimizde bu belgeleri standart olarak sunuyoruz.')),
    ],
    'manisa-osb-forklift-servisi': [
        kart('Kayıt düzeni ve tekrarlayan arızada dürüst maliyet analizi',
             p('Manisa OSB ölçeğinde bakım, "çağır-gel" modeliyle sürdürülemez. Önerdiğimiz kayıt düzeni:') +
             ul(['Makine envanter dosyası: plaka bilgisi, saat sayacı geçmişi, iş emri ve arıza kayıtları',
                 '250/500/1000/2000 saat pencerelerine göre randevu takvimi; aynı haftaya yığılmayı önler',
                 'Aylık özet raporu: yapılan işlemler, toplam maliyet, tekrar eden arızalar ve öneriler',
                 'Kritik sarf stoğu: filtre, keçe, balata, kontaktör, sigorta — tesisin yoğunluğuna göre listelenir'],
                ),
             p('Tekrarlayan arızada dürüst maliyet analizi: aynı makine aynı sistemde üçüncü kez arızalandıysa '
               'revizyon, yenileme ve yeni makine karşılaştırmasını yazılı teklifle sunarız. "Tamir edilebilir" '
               'diye sınırsız tamir önermiyoruz; filo ekonomisi kararı size ait, biz veriyi eksiksiz masaya '
               'koyarız.')),
    ],
    'aliaga-osb-forklift-servisi': [
        kart('Ağır tonaj ve darbeli yükte yorulma kontrol adımları',
             p('Liman ve demir-çelik sahalarında makinalar etiket kapasitesinin ötesinde bir yük profiliyle '
               'çalışır: darbeli yükleme, ani yön değişimi, uzun vardiya. Yorulma kontrollerimiz:') +
             ul(['Mast profili ve kaynak dikişlerinde çatlak taraması; şüpheli bölgede penetrant (çatlak '
                 'kontrol) muayenesi önerilir',
                 'Çatal topuk ve taban kalınlığı kalibre kumpasla ölçülür; sınırı aşan çatal yenisiyle '
                 'değiştirilir — güvenlik nedeniyle kaynak dolgusu önerilmez',
                 'Burç-pim boşlukları ölçümü: milimetrenin kesirlerindeki fark, yük altında savrulma ve '
                 'kontrol kaybı demektir',
                 'Dingil pivot ve salıncak burçları darbeli yüklemede ilk gevşeyen noktalar arasındadır; '
                 'boşluk kontrolü rutinimizdedir',
                 'Klas, bobin tutucu gibi ataşmanlarda ataşman hidroliği ayrı basınç testine alınır'],
                ),
             p('Bu kontrollerin sonunda raporluyoruz: hangi parça sınırda, ne kadar ömür kaldı, değişim '
               'planı nedir. Ağır hizmet sınıfında "kırılınca değiştir" yaklaşımı iş kazası riskidir; '
               'planlı değişim her zaman daha ucuzdur.')),
    ],
}

# Sayfa özelinde kapsam, onay ve dürüstlük sınırlarını tamamlayan içerikler.
TAMAMLAYICI = {
    'mobil-forklift-servisi': [
        kart('Servis öncesi bilgi paylaşımı ve çalışma koşulları',
             p('Yerinde müdahalenin verimli olması için çağrı sırasında yalnızca arıza adını değil, çalışma '
               'koşullarını da konuşuyoruz. Makinenin son bakım tarihi, arızanın sıcakken mi soğukken mi '
               'başladığı, yakıt veya şarj durumu ve operatörün fark ettiği ses gibi bilgiler teşhis sırasını '
               'değiştirir. Fotoğraf ve kısa video gönderebilirseniz gerekli aparat ile parça önceden seçilir.') +
             ul(['Makine çevresinde güvenli çalışma alanı ve yeterli aydınlatma sağlanmalıdır',
                 'Yük altında kalan çatal veya ataşman, ekip gelmeden güvenli biçimde indirilmelidir',
                 'LPG tüpü, akü veya elektrik bağlantısına operatör tarafından yetkisiz müdahale yapılmamalıdır',
                 'Test sürüşü için saha yetkilisinin belirlediği güzergâh ve hız kuralları uygulanır',
                 'Değişen parça ve ölçüm sonucu iş kapanışında saha yetkilisiyle birlikte kontrol edilir']) +
             p('Sahada güvenli çalışma düzeni kurulamıyorsa onarıma başlamıyoruz. Ağır iç revizyon, pres veya '
               'kaldırma ekipmanı gerektiren işlerde de geçici ve riskli bir çözüm yerine uygun çalışma düzenini '
               'öneriyoruz. Kesin varış saati veremediğimiz durumlarda tahmini aralığı ve gecikme bilgisini '
               'telefonla paylaşıyor; sürpriz işçilik, yol veya parça kalemi eklemeden önce onay istiyoruz.')),
    ],
    'periyodik-bakim': [
        kart('Bakım kapsamı nasıl netleştirilir?',
             p('250, 500, 1000 ve 2000 saat başlıkları genel planlama çerçevesidir; her forkliftte aynı parçanın '
               'aynı saatte değişeceği anlamına gelmez. Üreticinin servis kitapçığı, makinenin yaşı, ataşman '
               'kullanımı ve çalışma ortamı birlikte değerlendirilir. Randevudan önce plaka fotoğrafı ve saat '
               'sayacı bilgisi alınır, önceki iş emirleri varsa tekrarlayan bulgular kontrol listesine eklenir.') +
             ul(['Bakım öncesi kapsam, parça ve işçilik kalemleri yazılı olarak onaylanır',
                 'Kontrolde saptanan ek arıza, bakım kapsamına sessizce eklenmez; ayrıca teklif edilir',
                 'Değişimi ertelenebilecek parça ile güvenlik nedeniyle hemen değişmesi gereken parça ayrılır',
                 'Ölçülemeyen veya söküm gerektiren noktalar raporda “kontrol edildi” diye işaretlenmez',
                 'Bir sonraki bakım tarihi değil yalnızca, tahmini çalışma saati de kayda yazılır']) +
             p('Resmi periyodik muayene veya kontrol belgesi düzenlemiyoruz; teknik bakım raporumuz bu belgelerin '
               'yerine geçmez. Ayrıca bakım, mevcut bir iç aşınmayı veya daha önce oluşmuş hasarı kendiliğinden '
               'gidermez. Böyle bir bulgu varsa makineyi çalıştırmanın riskini, gerekli onarımı ve ertelemenin '
               'olası sonucunu ayrı bir raporla açıklıyoruz. Karar ve onay süreci işletmenin yetkilisinde kalır.')),
    ],
    'motor-sanziman-revizyonu': [
        kart('Söküm sonrası kapsam değişirse ne olur?',
             p('Motor ve şanzımanın içindeki bütün aşınmalar dışarıdan kesin olarak görülemez. Bu nedenle ilk '
               'teşhis ile söküm sonrası parça listesi arasında fark çıkabilir. Ölçülen silindir, krank, dişli '
               've rulman sonuçları kaydedilir; ilk teklif dışında bir ihtiyaç doğarsa işlem durdurulur. Yeni '
               'kapsam, nedenleri ve toplam maliyet üzerindeki etkisi onayınıza sunulmadan parça siparişi açılmaz.') +
             ul(['Kullanılabilir parçalar ile değişimi zorunlu parçalar ayrı listelenir',
                 'Taşlama, honlama veya benzeri dış işlem gerekiyorsa kapsamda açıkça belirtilir',
                 'Revizyon ekonomik değilse onarım yerine farklı seçenekleri değerlendirmeniz için veri sunulur',
                 'Eski parçalar inceleme talebiniz varsa teslimde gösterilir',
                 'İlk çalıştırma sonrasında yağ, kaçak, sıcaklık ve basınç değerleri yeniden kontrol edilir']) +
             p('Her motor kodu ve şanzıman tipi için aynı onarım yöntemini uygulayamıyoruz. Teknik verisine '
               'ulaşılamayan, özel aparat gerektiren veya hasarın ekonomik onarım sınırını aştığı işlerde revizyonu '
               'üstlenmeme hakkımızı baştan belirtiyoruz. Verdiğimiz garanti; belirtilen işçilik ve parça kapsamıyla '
               'sıralıdır, makinenin diğer sistemlerini veya yanlış kullanım kaynaklı arızaları kapsamaz.')),
    ],
    'hidrolik-sistem-onarimi': [
        kart('Güvenli test ve kaçak kontrolünün sınırları',
             p('Hidrolik sistemde yüksek basınç altındaki küçük bir kaçak bile ciddi yaralanmaya yol açabilir. '
               'Kaçak elle yoklanmaz, hortum basınçlıyken sökülmez ve yük havada bırakılarak silindir üzerinde '
               'çalışılmaz. Test öncesinde yük indirilir, hareket alanı ayrılır ve basıncın güvenli biçimde '
               'boşaltılması sağlanır. İşletmenin saha kuralları bu teknik önlemlere ek olarak uygulanır.') +
             ul(['Mil eğriliği, silindir gövdesi hasarı ve iç yüzey durumu sökülmeden kesinleştirilemez',
                 'Basınç ayarı yapılırken üretici sınırını aşarak kaldırma kapasitesi artırılmaz',
                 'Çatlak veya kaynak onarımı güvenli olmayan taşıyıcı parçalar için değişim önerilir',
                 'Farklı basınç sınıfında hortum veya rekor, yalnızca uyması nedeniyle kullanılmaz',
                 'Test sonrası sızdırmazlık ve fonksiyon sonucu iş emrine yazılır']) +
             p('Mast ve şaside çatlak, ileri düzeyde mil hasarı veya özel valf kalibrasyon düzeni gerektiren '
               'durumlarda her işlemi sahada yapamıyoruz. Uygun ekipman ve uzmanlık gereken işi açıkça ayırıyoruz. '
               'Hidrolik onarım, hasarlı mekanik taşıyıcıları da yenilenmiş saymaz; böyle ek bir bulgu varsa '
               'makinenin kullanıma dönmesi için önce ilgili güvenlik sorununun giderilmesini şart koşarız.')),
    ],
    'aku-ve-elektronik-sistemler': [
        kart('Elektronik onarımda test, yazılım ve güvenlik sınırları',
             p('Akü ve elektronik sistemlerde parça üzerindeki etiket tek başına uyumluluk kanıtı değildir. Voltaj, '
               'akım sınıfı, motor tipi ve konektör pin yapısı karşılaştırılır. Onarılan kart mümkünse yük altında '
               'izlenir; aküde ise hücreler arası farkın yalnızca boşta değil çalışma sırasında da ölçülmesi gerekir.') +
             ul(['Üretici yazılımı, şifre veya özel programlama yetkisi gereken işlemler her kartta yapılamaz',
                 'Yanmış, çok katmanlı veya daha önce hatalı onarım görmüş kartlarda onarım garantisi verilemeyebilir',
                 'Kapasitesi ölçülmeden yalnızca yüzey voltajına bakılarak akünün sağlam olduğu söylenmez',
                 'Akü değişiminde hücre tipi, kasa ölçüsü ve forkliftin ağırlık dengesi birlikte değerlendirilir',
                 'Şarj alanında kıvılcım, açık alev ve yetersiz havalandırma varsa işlem güvenli koşul sağlanana kadar durur']) +
             p('Lityum batarya yönetim sistemi, üreticiye özel haberleşme veya yetkili programlama gerektiren '
               'konfigürasyonlarda bağımsız servis olarak her müdahaleyi yapamıyoruz. Bu durumda kodu silip '
               'makineyi teslim etmek yerine sınırı açıklıyoruz. Ölçüm sonucu onarımın ekonomik olmadığını '
               'gösteriyorsa değişim seçeneğini de aynı açıklıkla paylaşıyoruz.')),
    ],
    'yedek-parca': [
        kart('Sipariş, montaj ve garanti sorumluluğunun ayrımı',
             p('Parça talebini netleştirmek için etiket bilgileri yetmediğinde eski parçanın fotoğrafı, ölçüsü veya '
               'konektör detayı istenir. Benzer görünen iki keçe, sensör ya da lastik farklı üretim serilerinde '
               'çalışmayabilir. Teklifte parça türü ve adedi yazılır; tedarikçiden doğan termin değişikliği '
               'olduğunda teslim tarihi kesinmiş gibi korunmaz, güncel durum bildirilir.') +
             ul(['Güvenlik kritik parçalarda ölçüsü tutsa bile teknik uygunluğu belirsiz ürün kullanılmaz',
                 'Dışarıdan getirilen parçanın ürün ve tedarik garantisi ASN tarafından üstlenilmez',
                 'Yalnızca parça satışında, montaj ve sistem ayarı ayrıca talep edilmedikçe işçilik kapsamına girmez',
                 'Pres işlemi için jantta çatlak, aşırı korozyon veya uygunsuz kanat profili varsa montaj yapılmaz',
                 'Montaj sonrası bijon torku ve tekerlek çevresi kontrol edilmeden makine çalıştırılmaz']) +
             p('Piyasadan kaldırılmış veya üretici verisi bulunmayan her parçayı temin edemiyoruz. Muadil ürün '
               'sunduğumuzda bunu orijinal parça gibi faturalandırmıyoruz. Lastiğin dolgu olması patlamayacağı '
               'anlamına gelir; aşınmayacağı veya kapasite sınırının üzerinde güvenli taşıyacağı anlamına gelmez. '
               'Jant, aks veya mast tarafında tespit edilen ek uygunsuzluk giderilmeden yalnızca yeni parça '
               'takılmasını yeterli görmüyoruz.')),
    ],
    'izmir-forklift-servisi': [
        kart('Şehir genelinde randevu ve müdahale planı',
             p('İzmir içindeki çağrıları konum, arızanın operasyona etkisi ve ekibin o anki saha programına göre '
               'sıralıyoruz. İlk görüşmede ilçe ve tesis giriş bilgisi alınır; makinenin çalışıp çalışmadığı, '
               'yük altında kalıp kalmadığı ve güvenlik riski bulunup bulunmadığı sorulur. Böylece acil duruş ile '
               'planlanabilir bakım aynı kuyruğa eklenmez.') +
             ul(['60 dakika ifadesi şehir içi acil çağrılar için hedeftir; trafik ve mesafeye bağlı varış garantisi değildir',
                 'Uzak ilçelerde varış aralığı ve yol kalemi telefon görüşmesi ile teklifte ayrıca netleştirilir',
                 'Birden fazla makinesi olan işletmelerde planlı işler aynı ziyarette gruplanabilir',
                 'Gece yapılacak işlerde aydınlatma, tesis erişimi ve yetkili kişinin sahada bulunması gerekir',
                 'Parça tedariki gereken onarımlarda ikinci ziyaret ihtimali baştan açıklanır']) +
             p('Her ilçede hazır bekleyen ayrı bir servis ekibimiz veya sabit şubemiz yoktur; ekip Işıkkent '
               'merkezinden yönlendirilir. Ağır revizyon, resmi muayene ve özel kaldırma operasyonlarını da mobil '
               'servis kapsamı içinde göstermiyoruz. Yerinde tamamlanamayacak işte kapsam, sonraki adım ve olası '
               'maliyet yazılı hâle getirilir; belirsiz bir “hallederiz” sözüyle makine sökülmez.')),
    ],
    'izmir-isikkent-forklift-servisi': [
        kart('Işıkkent sahasında hızlı servisin gerçek koşulları',
             p('Merkeze yakınlık ulaşımı kolaylaştırır ancak her çağrının anında başlayacağı anlamına gelmez. '
               'Aynı anda devam eden işler, Nakliyeciler Sitesi içindeki araç trafiği ve tesisin vardiya düzeni '
               'planlamayı etkiler. Çağrıda açık konum ve kapı bilgisi paylaşılması, ekibin yanlış girişte zaman '
               'kaybetmesini önler.') +
             ul(['Sabit müşteri kabul ofisi olmadığı için makine veya parça bırakma randevusu telefonla netleştirilir',
                 'Rampa ve dar koridorda test yapılacaksa çevredeki yayalar ile yükler güvenli biçimde ayrılır',
                 'Reach truck gibi yüksek raf ekipmanlarında test için raf erişimi ve güvenli çalışma alanı gerekir',
                 'Atölye düzeni gerektiren iç revizyonlar yerinde servis olarak fiyatlandırılmaz',
                 'İş kapanışında yapılanlar ve kalan öneriler saha yetkilisine doğrudan aktarılır']) +
             p('Bölgeye yakın olmamızı kesin dakika veya kesin ilk seferde onarım garantisi olarak sunmuyoruz. '
               'Diyagnostik altyapısı bulunmayan, üretici şifresi gerektiren veya özel aparat isteyen arızalarda '
               'da her işlemi yapamıyoruz. Böyle bir sınırla karşılaşırsak hata kodunu silmekle yetinmeyip '
               'yapılabilen kontrolü, yapılamayan kısmı ve izlenecek güvenli yolu açıkça raporluyoruz.')),
    ],
    'kemalpasa-osb-forklift-servisi': [
        kart('Tesis girişinden iş kapanışına dokümantasyon',
             p('Kemalpaşa OSB’de servis süresini yalnızca onarım değil, tesisin giriş ve çalışma izni adımları da '
               'etkiler. Randevuda ziyaretçi evrakı, kişisel koruyucu donanım, sıcak iş izni ve makinenin '
               'durdurulacağı hat sorumlusu belirlenir. Ekipmanın üretim alanına girip giremeyeceği önceden '
               'sorulur; izin alınmadan kaynak, taşlama veya basınçlı test yapılmaz.') +
             ul(['Bakım planı üretici verisi ve makinenin gerçek saat sayacıyla hazırlanır',
                 'Filo raporu, işletmenin paylaştığı kimlik ve geçmiş kayıtların doğruluğuna bağlıdır',
                 'Resmi İSG periyodik kontrol raporu yerine teknik bakım ve bulgu raporu verilir',
                 'Gizlilik gereken alanlarda fotoğraf ve ölçüm kaydı yalnızca tesis izniyle tutulur',
                 'Atık parça ve yağın tesiste bırakılması veya bertaraf süreci iş öncesinde kararlaştırılır']) +
             p('Tesisin zorunlu eğitimini veya güvenlik şartını sağlamadan üretim sahasına girmiyoruz. Büyük '
               'revizyonların tamamını vardiya aralığında bitirmeyi de vaat etmiyoruz; parça ölçümü ve dış işlem '
               'süresi kapsamı değiştirebilir. Plan dışı bir bulgu çıktığında üretimin yeniden başlaması için '
               'geçici çözümün güvenli olup olmadığını değerlendiriyor, uygun değilse makineyi çalıştırmıyoruz.')),
    ],
    'cigli-aosb-forklift-servisi': [
        kart('Hijyen ve kimyasal ortamda görev ayrımı',
             p('Çiğli AOSB’de servis prosedürü tesisin ürettiği ürüne göre değişir. Gıda bölümünde kullanılacak '
               'yağ, temizlik malzemesi ve ekipman tesisin kalite birimiyle seçilir. Kimyasal alanda ise ortam '
               'bilgisi ve güvenlik talimatı alınmadan elektrikli ekipman kullanılmaz. Teknik servis iş emri, '
               'tesisin hijyen veya proses güvenliği onayının yerine geçmez.') +
             ul(['Gıda sınıfı yağ ihtiyacı ürün güvenlik verisi ve tesis onayıyla doğrulanır',
                 'Soğuk odada akü testi için sıcaklık ve yoğuşma koşulları kayda eklenir',
                 'Yıkama sonrası nemli konektör veya pano üzerinde enerjili kontrol yapılmaz',
                 'Toz veya kimyasal nedeniyle özel koruma gereken sahada genel ekipmanla çalışılmaz',
                 'Kontaminasyon şüphesi varsa alan temizliği ve ürün kararı tesisin yetkilisine bırakılır']) +
             p('Ex-proof ekipman, hijyen sertifikasyonu, laboratuvar analizi ve resmi çevre ölçümü sağlamıyoruz; '
               'bunlar forklift mekanik servisinden ayrı uzmanlık alanlarıdır. Tesiste gerekli üretici belgesine '
               'veya kimyasal güvenlik bilgisine ulaşılamıyorsa uygun parça ve çalışma yöntemi konusunda varsayımda '
               'bulunmuyoruz. Onarım sonrası üretime alma kararını tesisin kalite ve güvenlik sorumlusu verir.')),
    ],
    'manisa-osb-forklift-servisi': [
        kart('Manisa güzergâhında filo planlaması ve maliyet',
             p('Manisa OSB çağrılarında tek makinelik acil iş ile çok makineli planlı bakım aynı şekilde '
               'fiyatlandırılmaz. Yol, saha erişimi, vardiya aralığı ve parça hazırlığı teklifte ayrı kalemler '
               'olarak görünür. Planlı filo işlerinde mümkün olan kontroller tek ziyarette gruplanır; ancak '
               'güvenlik nedeniyle durdurulması gereken makine, programı korumak için çalıştırılmaz.') +
             ul(['Manisa’da sürekli hazır bekleyen ayrı ekip yerine Işıkkent merkezli planlı yönlendirme yapılır',
                 'Aynı gün hedefi yoğunluk, yol ve parça durumuna göre telefonla teyit edilir',
                 'Filo raporunun sağlıklı olması için makine kodları ve saat verileri işletmeyle birlikte eşleştirilir',
                 'Revizyon süresi söküm, ölçüm ve parça tedariki tamamlanmadan kesinleştirilmez',
                 'Aylık bakım kapsamı ile ek arıza onarımı teklif ve iş emrinde ayrı gösterilir']) +
             p('Büyük filoda her makineye aynı anda müdahale edebileceğimizi veya kesintisiz yerinde ekip '
               'bulundurabileceğimizi söylemiyoruz. Yerinde teknisyen talebi ayrıca planlanır. Ölçüm ve kayıt '
               'olmadan “arıza riski sıfır” raporu da vermiyoruz; bakım riski azaltır fakat beklenmeyen arızayı '
               'ortadan kaldırmaz. Kritik üretim için yedek makine ve stok planını işletmeyle birlikte netleştiririz.')),
    ],
    'aliaga-osb-forklift-servisi': [
        kart('Liman ve ağır sanayi sahalarında güvenlik önceliği',
             p('Aliağa’daki liman ve ağır sanayi sahalarında servis, makinenin teknik durumu kadar çalışma '
               'izinlerine de bağlıdır. Saha giriş eğitimi, yük trafiği, vincin çalışma bölgesi ve kimyasal '
               'maruziyet bilgisi randevuda alınır. Kontrolsüz alanda mast kaldırma, yük testi veya sıcak iş '
               'yapılmaz; gerekli izolasyon tesis yetkilisiyle kurulur.') +
             ul(['Çatlak şüphesinde penetrant veya ileri tahribatsız muayene için yetkin uzman ve uygun düzen gerekir',
                 'Forkliftin kapasitesi basınç ayarı veya ataşman değişimiyle yükseltilmez',
                 'Korozyon görünümü temizlenmeden kalan metal kalınlığı hakkında kesin karar verilmez',
                 'Liman sahasında bağımsız ekip bulunduğu veya her terminale doğrudan girilebildiği varsayılmaz',
                 'Ağır parça sökümünde uygun kapasiteli kaldırma ekipmanı ve sertifikalı aparat şartı aranır']) +
             p('Her tonajdaki liman ekipmanına ve özel istif makinesine aynı teknik desteği veremiyoruz. Model '
               've sistem bilgisi ön görüşmede doğrulanır; yetkinlik veya aparat yetersizse işi üstlenmiyoruz. '
               'Korozyonu kapatmak yapısal onarım değildir. Şasi, çatal veya mastta güvenlik sınırını aşan hasar '
               'varsa görünür bir kaplama yapmak yerine kullanımı durdurup uygun onarım ya da değişim öneriyoruz.')),
    ],
}

# Hizmet ↔ bölge karşılıklı linkleri (sayfa başına Footer dışı ≥3 iç link)
ILISKILER = {
    'mobil-forklift-servisi': [
        ('Periyodik Bakım', '/periyodik-bakim'),
        ('Akü ve Elektronik Sistemler', '/aku-ve-elektronik-sistemler'),
        ('İzmir Forklift Servisi', '/izmir-forklift-servisi'),
        ('Kemalpaşa OSB', '/kemalpasa-osb-forklift-servisi'),
        ('Manisa OSB', '/manisa-osb-forklift-servisi'),
    ],
    'periyodik-bakim': [
        ('Motor ve Şanzıman Revizyonu', '/motor-sanziman-revizyonu'),
        ('Yedek Parça ve Dolgu Lastik', '/yedek-parca'),
        ('İzmir Forklift Servisi', '/izmir-forklift-servisi'),
        ('Kemalpaşa OSB', '/kemalpasa-osb-forklift-servisi'),
        ('Aliağa OSB', '/aliaga-osb-forklift-servisi'),
    ],
    'motor-sanziman-revizyonu': [
        ('Hidrolik Sistem Onarımı', '/hidrolik-sistem-onarimi'),
        ('Periyodik Bakım', '/periyodik-bakim'),
        ('Kemalpaşa OSB', '/kemalpasa-osb-forklift-servisi'),
        ('Aliağa OSB', '/aliaga-osb-forklift-servisi'),
        ('Manisa OSB', '/manisa-osb-forklift-servisi'),
    ],
    'hidrolik-sistem-onarimi': [
        ('Mobil Forklift Servisi', '/mobil-forklift-servisi'),
        ('Motor ve Şanzıman Revizyonu', '/motor-sanziman-revizyonu'),
        ('İzmir Forklift Servisi', '/izmir-forklift-servisi'),
        ('Işıkkent', '/izmir-isikkent-forklift-servisi'),
        ('Çiğli AOSB', '/cigli-aosb-forklift-servisi'),
    ],
    'aku-ve-elektronik-sistemler': [
        ('Mobil Forklift Servisi', '/mobil-forklift-servisi'),
        ('Yedek Parça ve Dolgu Lastik', '/yedek-parca'),
        ('İzmir Forklift Servisi', '/izmir-forklift-servisi'),
        ('Işıkkent', '/izmir-isikkent-forklift-servisi'),
        ('Çiğli AOSB', '/cigli-aosb-forklift-servisi'),
    ],
    'yedek-parca': [
        ('Periyodik Bakım', '/periyodik-bakim'),
        ('Mobil Forklift Servisi', '/mobil-forklift-servisi'),
        ('Aliağa OSB', '/aliaga-osb-forklift-servisi'),
        ('Kemalpaşa OSB', '/kemalpasa-osb-forklift-servisi'),
        ('İzmir Forklift Servisi', '/izmir-forklift-servisi'),
    ],
    'izmir-forklift-servisi': [
        ('Mobil Forklift Servisi', '/mobil-forklift-servisi'),
        ('Periyodik Bakım', '/periyodik-bakim'),
        ('Hidrolik Sistem Onarımı', '/hidrolik-sistem-onarimi'),
        ('Akü ve Elektronik Sistemler', '/aku-ve-elektronik-sistemler'),
    ],
    'izmir-isikkent-forklift-servisi': [
        ('İzmir Forklift Servisi', '/izmir-forklift-servisi'),
        ('Mobil Forklift Servisi', '/mobil-forklift-servisi'),
        ('Akü ve Elektronik Sistemler', '/aku-ve-elektronik-sistemler'),
        ('Yedek Parça ve Dolgu Lastik', '/yedek-parca'),
    ],
    'kemalpasa-osb-forklift-servisi': [
        ('İzmir Forklift Servisi', '/izmir-forklift-servisi'),
        ('Periyodik Bakım', '/periyodik-bakim'),
        ('Motor ve Şanzıman Revizyonu', '/motor-sanziman-revizyonu'),
        ('Yedek Parça ve Dolgu Lastik', '/yedek-parca'),
    ],
    'cigli-aosb-forklift-servisi': [
        ('İzmir Forklift Servisi', '/izmir-forklift-servisi'),
        ('Periyodik Bakım', '/periyodik-bakim'),
        ('Akü ve Elektronik Sistemler', '/aku-ve-elektronik-sistemler'),
        ('Hidrolik Sistem Onarımı', '/hidrolik-sistem-onarimi'),
    ],
    'manisa-osb-forklift-servisi': [
        ('İzmir Forklift Servisi', '/izmir-forklift-servisi'),
        ('Motor ve Şanzıman Revizyonu', '/motor-sanziman-revizyonu'),
        ('Periyodik Bakım', '/periyodik-bakim'),
        ('Yedek Parça ve Dolgu Lastik', '/yedek-parca'),
    ],
    'aliaga-osb-forklift-servisi': [
        ('İzmir Forklift Servisi', '/izmir-forklift-servisi'),
        ('Motor ve Şanzıman Revizyonu', '/motor-sanziman-revizyonu'),
        ('Hidrolik Sistem Onarımı', '/hidrolik-sistem-onarimi'),
        ('Yedek Parça ve Dolgu Lastik', '/yedek-parca'),
    ],
}


def tam_icerik(sayfa):
    """Ek içerikleri SSS kartından önce birleştirir."""
    parcalar = list(sayfa['icerik'])
    ek = EK.get(sayfa['slug'], []) + TAMAMLAYICI.get(sayfa['slug'], [])
    parcalar = (parcalar[:-1] + ek + parcalar[-1:]) if parcalar else ek
    return '\n'.join(parcalar)


if __name__ == '__main__':
    print('Hizmet sayfaları:')
    for h in HIZMETLER:
        sayfa_yaz(h['dosya'], h['title'], h['desc'], h['slug'], h['h1'],
                  tam_icerik(h), 'Service', h['og'], ILISKILER[h['slug']])
    print('\nBölge sayfaları:')
    for b in BOLGELER:
        sayfa_yaz(b['dosya'], b['title'], b['desc'], b['slug'], b['h1'],
                  tam_icerik(b), 'Place', b['og'], ILISKILER[b['slug']])
    print('\nToplam 12 sayfa üretildi.')
