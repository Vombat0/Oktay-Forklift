/* =====================================================================
   ASN Özel Forklift Servis — uygulama betiği (assets/app.js)
   index.html içinden çıkarıldı: tarayıcı önbelleğine alınabilir,
   HTML boyutu küçülür ve CSP için inline script sayısı azalır.
   onclick="..." ile çağrılan fonksiyonlar global kapsamda tanımlıdır.
   ===================================================================== */
/* -------------------------------------------------------------------
           1. TEMA SİSTEMİ (asn_theme birincil + toyo_theme geriye dönük uyumluluk)
        -------------------------------------------------------------------- */
        function syncThemeUI() {
            const isDark = document.documentElement.classList.contains('dark');
            // İkon görünürlüğü artık CSS ile yönetiliyor (html.dark .theme-icon-*),
            // bu yüzden ilk boyamada parlama olmaz. Burada yalnızca erişilebilirlik
            // nitelikleri güncellenir.
            document.querySelectorAll('[data-theme-toggle]').forEach(btn => {
                btn.setAttribute('aria-pressed', isDark ? 'true' : 'false');
                btn.setAttribute('aria-label', isDark ? 'Açık temaya geç' : 'Koyu temaya geç');
            });
        }

        function toggleSiteTheme() {
            const htmlEl = document.documentElement;
            const willBeDark = !htmlEl.classList.contains('dark');
            if (willBeDark) {
                htmlEl.classList.add('dark');
                try {
                    localStorage.setItem('asn_theme', 'dark');
                    localStorage.setItem('toyo_theme', 'dark');
                } catch (e) {}
            } else {
                htmlEl.classList.remove('dark');
                try {
                    localStorage.setItem('asn_theme', 'light');
                    localStorage.setItem('toyo_theme', 'light');
                } catch (e) {}
            }
            syncThemeUI();
        }

        syncThemeUI();

        /* -------------------------------------------------------------------
           1b. PANO KOPYALAMA (navigator.clipboard + execCommand fallback)
        -------------------------------------------------------------------- */
        async function copyTextToClipboard(text, buttonElement) {
            let copied = false;
            if (navigator.clipboard && window.isSecureContext) {
                try {
                    await navigator.clipboard.writeText(text);
                    copied = true;
                } catch (err) {
                    copied = false;
                }
            }
            if (!copied) {
                try {
                    const tempTextarea = document.createElement('textarea');
                    tempTextarea.value = text;
                    tempTextarea.setAttribute('readonly', '');
                    tempTextarea.style.position = 'fixed';
                    tempTextarea.style.left = '-9999px';
                    document.body.appendChild(tempTextarea);
                    tempTextarea.select();
                    copied = document.execCommand('copy');
                    document.body.removeChild(tempTextarea);
                } catch (err) {
                    copied = false;
                }
            }

            if (buttonElement) {
                const originalHtml = buttonElement.getAttribute('data-original') || buttonElement.innerHTML;
                buttonElement.setAttribute('data-original', originalHtml);
                buttonElement.innerHTML = copied ? 'Kopyalandı ✓' : 'Kopyalanamadı';
                buttonElement.disabled = true;
                setTimeout(() => {
                    buttonElement.innerHTML = originalHtml;
                    buttonElement.disabled = false;
                }, 1500);
            }
        }

        /* -------------------------------------------------------------------
           2. MOBİL ÇEKMECE MENÜ KONTROLÜ
        -------------------------------------------------------------------- */
        const mobileMenuToggle = document.getElementById('mobile-menu-toggle');
        const mobileDrawer = document.getElementById('mobile-drawer');
        const menuOpenIcon = document.getElementById('menu-open-icon');
        const menuCloseIcon = document.getElementById('menu-close-icon');

        if (mobileMenuToggle && mobileDrawer) {
            mobileMenuToggle.addEventListener('click', () => {
                const isHidden = mobileDrawer.classList.contains('hidden');
                if (isHidden) {
                    mobileDrawer.classList.remove('hidden');
                    menuOpenIcon.classList.add('hidden');
                    menuCloseIcon.classList.remove('hidden');
                    mobileMenuToggle.setAttribute('aria-expanded', 'true');
                    mobileMenuToggle.setAttribute('aria-label', 'Menüyü Kapat');
                } else {
                    mobileDrawer.classList.add('hidden');
                    menuOpenIcon.classList.remove('hidden');
                    menuCloseIcon.classList.add('hidden');
                    mobileMenuToggle.setAttribute('aria-expanded', 'false');
                    mobileMenuToggle.setAttribute('aria-label', 'Menüyü Aç');
                }
            });
        }

        document.querySelectorAll('.mobile-nav-link').forEach(link => {
            link.addEventListener('click', () => {
                mobileDrawer.classList.add('hidden');
                menuOpenIcon.classList.remove('hidden');
                menuCloseIcon.classList.add('hidden');
                if (mobileMenuToggle) {
                    mobileMenuToggle.setAttribute('aria-expanded', 'false');
                    mobileMenuToggle.setAttribute('aria-label', 'Menüyü Aç');
                }
            });
        });

        function closeMobileMenu(refocusToggle) {
            if (!mobileDrawer || mobileDrawer.classList.contains('hidden')) return;
            mobileDrawer.classList.add('hidden');
            menuOpenIcon.classList.remove('hidden');
            menuCloseIcon.classList.add('hidden');
            if (mobileMenuToggle) {
                mobileMenuToggle.setAttribute('aria-expanded', 'false');
                mobileMenuToggle.setAttribute('aria-label', 'Menüyü Aç');
                if (refocusToggle) mobileMenuToggle.focus();
            }
        }

        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') closeMobileMenu(true);
        });

        document.addEventListener('click', (e) => {
            const mainHeader = document.getElementById('main-header');
            if (mainHeader && !mainHeader.contains(e.target)) closeMobileMenu(false);
        });

        /* -------------------------------------------------------------------
           3. TEK BİRLEŞİK FİYAT TEKLİFİ & 7/24 SERVİS FORMU
        -------------------------------------------------------------------- */
        let activeFormMode = 'quote';

        function switchFormMode(mode, keepSelection) {
            activeFormMode = mode === 'emergency' ? 'emergency' : 'quote';
            const quoteTab = document.getElementById('mode-tab-quote');
            const emergencyTab = document.getElementById('mode-tab-emergency');
            const modeInput = document.getElementById('dispatch-mode-input');
            const categorySelect = document.getElementById('dispatch-category');
            const submitText = document.getElementById('dispatch-submit-text');

            if (quoteTab && emergencyTab) {
                if (activeFormMode === 'quote') {
                    quoteTab.className = 'form-mode-tab flex items-center justify-center px-2.5 py-2.5 rounded-t-lg border-b-2 border-brand-red dark:border-brand-orange theme-card theme-accent-text text-[11px] sm:text-xs font-bold text-center leading-tight transition-all cursor-pointer';
                    quoteTab.setAttribute('aria-selected', 'true');
                    emergencyTab.className = 'form-mode-tab flex items-center justify-center px-2.5 py-2.5 rounded-t-lg border-b-2 border-transparent theme-text-sec hover:theme-text text-[11px] sm:text-xs font-semibold text-center leading-tight transition-all cursor-pointer';
                    emergencyTab.setAttribute('aria-selected', 'false');
                } else {
                    emergencyTab.className = 'form-mode-tab flex items-center justify-center px-2.5 py-2.5 rounded-t-lg border-b-2 border-brand-red dark:border-brand-orange theme-card theme-accent-text text-[11px] sm:text-xs font-bold text-center leading-tight transition-all cursor-pointer';
                    emergencyTab.setAttribute('aria-selected', 'true');
                    quoteTab.className = 'form-mode-tab flex items-center justify-center px-2.5 py-2.5 rounded-t-lg border-b-2 border-transparent theme-text-sec hover:theme-text text-[11px] sm:text-xs font-semibold text-center leading-tight transition-all cursor-pointer';
                    quoteTab.setAttribute('aria-selected', 'false');
                }
            }

            if (modeInput) {
                modeInput.value = activeFormMode === 'emergency'
                    ? '7/24 Acil Arıza & Servis'
                    : 'Fiyat Teklifi & Bakım Paketi';
            }

            if (submitText) {
                submitText.textContent = activeFormMode === 'emergency'
                    ? '7/24 Acil Servis Talebini Gönder'
                    : 'Teklif / Servis Talebini Gönder';
            }

            if (categorySelect && !keepSelection) {
                const current = categorySelect.value || '';
                const isQuoteOpt = current.includes('Paketi') || current.includes('Periyodik Bakım');
                if (activeFormMode === 'emergency' && isQuoteOpt) {
                    categorySelect.value = 'Acil Yerinde Arıza Tespiti & Müdahale';
                } else if (activeFormMode === 'quote' && !isQuoteOpt) {
                    categorySelect.value = 'Gümüş Paket Teklifi (Yılda 4 Bakım + Ücretsiz Keşif + %15 İndirim)';
                }
            }
        }

        function focusUnifiedForm() {
            const panel = document.getElementById('ariza-ve-servis-paneli');
            const card = document.getElementById('unified-form-card');
            if (panel) {
                panel.scrollIntoView({ behavior: 'smooth', block: 'center' });
            }
            if (card) {
                card.classList.add('ring-2', 'ring-brand-orange');
                setTimeout(() => card.classList.remove('ring-2', 'ring-brand-orange'), 1800);
            }
            setTimeout(() => {
                const companyInput = document.getElementById('dispatch-company-input');
                if (companyInput) companyInput.focus();
            }, 550);
        }

        function buildDispatchWhatsAppMessage(refCode) {
            const category = (document.getElementById('dispatch-category') || {}).value || 'Gümüş Paket Teklifi';
            const machineType = (document.getElementById('dispatch-machine-select') || {}).value || 'Dizel Forklift';
            const fleetCount = (document.getElementById('dispatch-fleet-count') || {}).value || '1 Adet Makina';
            const companyOrName = ((document.getElementById('dispatch-company-input') || {}).value || '').trim() || 'Belirtilmedi';
            const phone = ((document.getElementById('dispatch-phone-input') || {}).value || '').trim() || 'Belirtilmedi';
            const brandNote = ((document.getElementById('dispatch-brand-input') || {}).value || '').trim() || 'Belirtilmedi';
            const modeLabel = (document.getElementById('dispatch-mode-input') || {}).value || 'Fiyat Teklifi & Bakım Paketi';
            const ref = refCode || 'ASN-' + Math.floor(1000 + Math.random() * 9000);

            return (
                `Merhaba ASN Özel Forklift Servis Ekibi,\n\n` +
                `Web sitenizden talep oluşturuyorum:\n` +
                `• Kayıt No: #${ref}\n` +
                `• Talep Türü: ${modeLabel}\n` +
                `• Seçilen Paket / Hizmet: ${category}\n` +
                `• Makina Tipi & Sayısı: ${machineType} (${fleetCount})\n` +
                `• Firma / Yetkili: ${companyOrName}\n` +
                `• Telefon: ${phone}\n` +
                `• Konum & Kısa Not: ${brandNote}`
            );
        }

        function sendDispatchViaWhatsApp() {
            const companyInput = document.getElementById('dispatch-company-input');
            const phoneInput = document.getElementById('dispatch-phone-input');
            const brandInput = document.getElementById('dispatch-brand-input');
            if (companyInput && !companyInput.value.trim()) {
                companyInput.focus();
                companyInput.reportValidity();
                return;
            }
            if (phoneInput && !phoneInput.value.trim()) {
                phoneInput.focus();
                phoneInput.reportValidity();
                return;
            }
            if (brandInput && !brandInput.value.trim()) {
                brandInput.focus();
                brandInput.reportValidity();
                return;
            }
            const ref = 'ASN-' + Math.floor(1000 + Math.random() * 9000);
            const msg = encodeURIComponent(buildDispatchWhatsAppMessage(ref));
            window.open(`https://wa.me/905339540425?text=${msg}`, '_blank', 'noopener,noreferrer');
        }

        // AbortController destekli güvenli fetch: en fazla timeoutMs bekler, süre dolunca isteği iptal eder.
        function fetchWithTimeout(url, options, timeoutMs) {
            const opts = Object.assign({}, options || {});
            const waitMs = Math.max(0, Number(timeoutMs) || 0);
            let controller = null;
            let timerId = null;

            if (typeof AbortController !== 'undefined') {
                controller = new AbortController();
                opts.signal = controller.signal;
                if (waitMs > 0) {
                    timerId = setTimeout(() => controller.abort(), waitMs);
                }
            }

            return fetch(url, opts).finally(() => {
                if (timerId) clearTimeout(timerId);
            });
        }

        // -------------------------------------------------------------------
        // FORM GÖNDERİM KANALLARI — barındırıcıdan bağımsız (Cloudflare Pages uyumlu)
        //   1) Web3Forms  : panel + e-posta bildirimi (ücretsiz: 250 gönderim/ay)
        //   2) FormSubmit : bağımsız yedek e-posta kanalı (yedek adres)
        //   3) WhatsApp   : kullanıcıya her zaman açık son çare
        // -------------------------------------------------------------------

        // Web3Forms erişim anahtarını buraya yazın (https://web3forms.com → ücretsiz).
        // Boş bırakılırsa bu kanal sessizce atlanır ve FormSubmit devreye girer.
        var ASN_WEB3FORMS_KEY = '52cc0514-dd85-4f3d-bc07-948a71f50a9a';

        async function submitFormToCloudAndEmail(formElement, emailPayload) {
            const formData = new FormData(formElement);
            const formName = formElement ? formElement.getAttribute('name') : '';
            if (!formData.get('form-name') && formName) {
                formData.set('form-name', formName);
            }
            if (emailPayload && typeof emailPayload === 'object') {
                Object.entries(emailPayload).forEach(([key, value]) => {
                    if (!key.startsWith('_') && !formData.has(key)) {
                        formData.append(key, String(value));
                    }
                });
            }

            // --- Kanal 1: FormSubmit AJAX (arka planda, en fazla 4000 ms) ---
            const submitPayload = Object.assign({}, emailPayload, {
                _captcha: 'false',
                _template: 'table',
                _honey: (formElement && formElement.querySelector('[name="bot-field"]') ? formElement.querySelector('[name="bot-field"]').value : '')
            });

            const formsubmitPromise = fetchWithTimeout('https://formsubmit.co/ajax/aokty0@gmail.com', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Accept': 'application/json'
                },
                body: JSON.stringify(submitPayload)
            }, 4000)
                .then(res => (res && res.ok) ? res.json().catch(() => null) : null)
                .then(data => Boolean(data && (data.success === true || data.success === 'true')))
                .catch(() => false);

            // --- Kanal 2: Web3Forms (ana kanal — panel + e-posta) ---
            let web3Ok = false;
            if (ASN_WEB3FORMS_KEY) {
                try {
                    const w3Payload = Object.assign({}, emailPayload, {
                        access_key: ASN_WEB3FORMS_KEY,
                        subject: (emailPayload && emailPayload._subject) || 'ASN Özel Forklift Servis — Yeni Talep',
                        from_name: 'ASN Özel Forklift Servis Web Sitesi',
                        botcheck: ''
                    });
                    const w3Res = await fetchWithTimeout('https://api.web3forms.com/submit', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                            'Accept': 'application/json'
                        },
                        body: JSON.stringify(w3Payload)
                    }, 3500);
                    if (w3Res && w3Res.ok) {
                        const w3Data = await w3Res.json().catch(() => null);
                        web3Ok = Boolean(w3Data && w3Data.success === true);
                    }
                } catch (err) {
                    web3Ok = false;
                }
            }

            // Web3Forms başarılıysa anında bitir (FormSubmit arka planda devam eder).
            if (web3Ok) {
                return true;
            }

            // Web3Forms yoksa/başarısızsa FormSubmit için en fazla 1800 ms daha bekle.
            const formsubmitOk = await Promise.race([
                formsubmitPromise,
                new Promise(resolve => setTimeout(() => resolve(false), 1800))
            ]);

            return Boolean(formsubmitOk);
        }

        function setFormSubmitting(submitBtn, textSpan, isBusy, idleText, busyText) {
            if (!submitBtn) return;
            submitBtn.disabled = isBusy;
            submitBtn.classList.toggle('opacity-60', isBusy);
            submitBtn.classList.toggle('cursor-not-allowed', isBusy);
            if (textSpan) {
                textSpan.textContent = isBusy ? busyText : idleText;
            }
        }

        const quickDispatchForm = document.getElementById('quick-dispatch-form');
        const dispatchResultBox = document.getElementById('dispatch-result-box');
        const dispatchErrorBox = document.getElementById('dispatch-error-box');
        const dispatchRefCode = document.getElementById('dispatch-ref-code');
        const dispatchRefInput = document.getElementById('dispatch-ref-input');
        const dispatchSummaryText = document.getElementById('dispatch-summary-text');
        const dispatchMailtoLink = document.getElementById('dispatch-mailto-link');
        const dispatchWhatsappLink = document.getElementById('dispatch-whatsapp-link');
        const dispatchErrorWaLink = document.getElementById('dispatch-error-wa-link');
        const dispatchSubmitBtn = document.getElementById('dispatch-submit-btn');
        const dispatchSubmitText = document.getElementById('dispatch-submit-text');

        if (quickDispatchForm) {
            quickDispatchForm.addEventListener('submit', async (e) => {
                e.preventDefault();

                const dispatchKvkkCheck = quickDispatchForm.querySelector('input[name="kvkk_onay"]');
                if (dispatchKvkkCheck && !dispatchKvkkCheck.checked) {
                    alert('Devam etmek için KVKK onayını işaretleyin.');
                    dispatchKvkkCheck.focus();
                    return;
                }

                const idleBtnLabel = activeFormMode === 'emergency'
                    ? '7/24 Acil Servis Talebini Gönder'
                    : 'Teklif / Servis Talebini Gönder';

                try {
                    const category = document.getElementById('dispatch-category').value;
                    const machineType = (document.getElementById('dispatch-machine-select') || {}).value || 'Dizel Forklift';
                    const fleetCount = (document.getElementById('dispatch-fleet-count') || {}).value || '1 Adet Makina';
                    const companyOrName = document.getElementById('dispatch-company-input').value.trim();
                    const brandNote = document.getElementById('dispatch-brand-input').value.trim();
                    const phone = document.getElementById('dispatch-phone-input').value.trim();
                    const modeLabel = (document.getElementById('dispatch-mode-input') || {}).value || 'Fiyat Teklifi & Bakım Paketi';

                    const randomRef = 'ASN-' + Math.floor(1000 + Math.random() * 9000);
                    if (dispatchRefInput) dispatchRefInput.value = randomRef;

                    setFormSubmitting(dispatchSubmitBtn, dispatchSubmitText, true, idleBtnLabel, 'Gönderiliyor...');
                    if (dispatchErrorBox) dispatchErrorBox.classList.add('hidden');
                    if (dispatchResultBox) dispatchResultBox.classList.add('hidden');

                    const emailDelivered = await submitFormToCloudAndEmail(quickDispatchForm, {
                        _subject: `ASN Özel Forklift Servis ${modeLabel} (#${randomRef}) - ${companyOrName}`,
                        Referans_No: `#${randomRef}`,
                        Talep_Modu: modeLabel,
                        Secilen_Paket_veya_Hizmet: category,
                        Makina_Tipi: machineType,
                        Makina_Sayisi: fleetCount,
                        Firma_veya_Yetkili: companyOrName,
                        Telefon: phone,
                        Konum_ve_Not: brandNote,
                        kvkk_onay: 'Evet'
                    });

                    setFormSubmitting(dispatchSubmitBtn, dispatchSubmitText, false, idleBtnLabel, 'Gönderiliyor...');

                    const summaryString = `Kayıt: #${randomRef} | ${modeLabel} | ${category} | ${machineType} (${fleetCount}) | Firma: ${companyOrName} | Tel: ${phone} | Not: ${brandNote}`;

                    dispatchRefCode.textContent = '#' + randomRef;
                    dispatchSummaryText.textContent = summaryString;

                    const plainBody = buildDispatchWhatsAppMessage(randomRef);
                    const mailSubject = encodeURIComponent(`ASN Özel Forklift Servis Talebi (#${randomRef}) - ${companyOrName}`);
                    const mailBody = encodeURIComponent(plainBody);
                    const waUrl = `https://wa.me/905339540425?text=${mailBody}`;

                    if (dispatchMailtoLink) {
                        dispatchMailtoLink.href = `mailto:servis@asnforkliftservis.com.tr?subject=${mailSubject}&body=${mailBody}`;
                    }
                    if (dispatchWhatsappLink) {
                        dispatchWhatsappLink.href = waUrl;
                    }
                    if (dispatchErrorWaLink) {
                        dispatchErrorWaLink.href = waUrl;
                    }

                    if (emailDelivered) {
                        if (typeof window.ASN_TRACK_FORM === 'function') {
                            window.ASN_TRACK_FORM({
                                mode: activeFormMode,
                                category: category,
                                machine_type: machineType,
                                fleet_size: fleetCount
                            });
                        }
                        if (dispatchResultBox) {
                            dispatchResultBox.classList.remove('hidden');
                            dispatchResultBox.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
                        }
                    } else {
                        if (dispatchErrorBox) {
                            dispatchErrorBox.classList.remove('hidden');
                            dispatchErrorBox.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
                        }
                    }
                } finally {
                    setFormSubmitting(dispatchSubmitBtn, dispatchSubmitText, false, idleBtnLabel, 'Gönderiliyor...');
                }
            });
        }

        /* -------------------------------------------------------------------
           4. HİZMET KATEGORİ FİLTRELEME SİSTEMİ & PAKET SEÇİMİ
        -------------------------------------------------------------------- */
        const serviceTabBtns = document.querySelectorAll('.service-tab-btn');
        const serviceCards = document.querySelectorAll('.service-card');

        serviceTabBtns.forEach(tab => {
            tab.addEventListener('click', () => {
                const filterVal = tab.getAttribute('data-filter');

                serviceTabBtns.forEach(t => {
                    t.className = 'service-tab-btn px-4 py-2 rounded-lg text-xs font-bold uppercase tracking-wider theme-card theme-text border theme-border transition-all cursor-pointer';
                });
                tab.className = 'service-tab-btn px-4 py-2 rounded-lg text-xs font-bold uppercase tracking-wider theme-btn-primary transition-all cursor-pointer';

                serviceCards.forEach(card => {
                    const categories = card.getAttribute('data-category');
                    if (filterVal === 'all' || categories.includes(filterVal)) {
                        card.classList.remove('hidden');
                    } else {
                        card.classList.add('hidden');
                    }
                });
            });
        });

        const serviceOptionMap = {
            '7/24 Mobil Yerinde Arıza Tespiti ve Onarım': {
                option: 'Acil Yerinde Arıza Tespiti & Müdahale',
                mode: 'emergency'
            },
            'Motor, Şanzıman ve Diferansiyel Revizyonu': {
                option: 'Motor, Şanzıman veya Diferansiyel Revizyonu',
                mode: 'emergency'
            },
            'Hidrolik Sistem, Asansör ve Ataşman Bakımı': {
                option: 'Hidrolik Sistem, Piston & Asansör Onarımı',
                mode: 'emergency'
            },
            'Akülü Forklift Elektronik Kart ve Akü Sistemleri': {
                option: 'Akü, Şarj Redresörü & Elektronik Kart Onarımı',
                mode: 'emergency'
            },
            'Kurumsal Periyodik Bakım ve Filo Yönetimi': {
                option: 'Gümüş Paket Teklifi (Yılda 4 Bakım + Ücretsiz Keşif + %15 İndirim)',
                mode: 'quote'
            },
            'Orijinal / OEM Yedek Parça ve Presli Lastik Değişimi': {
                option: 'Orijinal / OEM Yedek Parça & Dolgu Lastik Teklifi',
                mode: 'quote'
            }
        };

        function selectServiceForQuote(serviceTitle) {
            const mapped = serviceOptionMap[serviceTitle] || {
                option: 'Acil Yerinde Arıza Tespiti & Müdahale',
                mode: 'quote'
            };
            const selectEl = document.getElementById('dispatch-category');
            if (selectEl) {
                selectEl.value = mapped.option;
            }
            switchFormMode(mapped.mode, true);
            focusUnifiedForm();
        }

        function selectPackageForQuote(packageOptionValue) {
            const selectEl = document.getElementById('dispatch-category');
            if (selectEl) {
                selectEl.value = packageOptionValue;
            }
            switchFormMode('quote', true);
            focusUnifiedForm();
        }

        /* -------------------------------------------------------------------
           5. İNTERAKTİF FORKLIFT PERİYODİK BAKIM SAAT CETVELİ (#checklist-items)
        -------------------------------------------------------------------- */
        const maintenanceDatabase = {
            ic: {
                label: 'DİZEL / LPG FORKLIFT',
                '250': {
                    heading: '250 Saat Temel Koruyucu Bakım ve Güvenlik Kontrolleri',
                    duration: '1.5 - 2 Saat',
                    items: [
                        'Motor yağının ve motor yağ filtresinin yenilenmesi',
                        'Hava filtresi temizliği ve emiş hattı sızdırmazlık kontrolü',
                        'Asansör kızakları, zincirler ve dingil gresörlüklerinin yağlanması',
                        'Fren hidroliği, el freni ve ayak freni tutuş tolerans testi',
                        'Lastik hava basınçları veya dolgu lastik bijon tork kontrolü',
                        'Alternatör/vantilatör kayışı gerginlik ve çatlak kontrolü',
                        'Radyatör antifriz derecesi ve soğutma suyu seviyesi kontrolü',
                        'Aydınlatma, geri vites ikaz kornası ve tepe lambası kontrolü'
                    ]
                },
                '500': {
                    heading: '500 Saat Kapsamlı Yakıt, Filtre ve Asansör Bakımı',
                    duration: '2.5 - 3 Saat',
                    items: [
                        '250 saat bakımındaki tüm motor yağı ve filtre değişimleri',
                        'Dizel yakıt filtresi / su ayırıcı filtre değişimi (LPG regülatör kontrolü)',
                        'İç ve dış hava filtrelerinin takım olarak yenilenmesi',
                        'Hidrolik depo havalandırma ve dönüş filtresi kontrolü',
                        'Asansör kaldırma zincirlerinin uzama ve eşit gerginlik kalibrasyonu',
                        'Kaldırma ve tilt silindirlerinde kaçak ve mil yüzey kontrolü',
                        'Şanzıman yağ seviyesi ve tork konvertör basınç kontrolü',
                        'Direksiyon rot başları ve arka dingil burç boşluk kontrolü'
                    ]
                },
                '1000': {
                    heading: '1000 Saat Detaylı Şanzıman, Diferansiyel ve Hidrolik Bakımı',
                    duration: '4 - 5 Saat',
                    items: [
                        '500 saat bakımındaki tüm filtre ve sıvı değişim işlemleri',
                        'Otomatik / hidrostatik şanzıman yağının ve şanzıman filtresinin değişimi',
                        'Diferansiyel ve cer dişli grubu (ön aks) yağlarının yenilenmesi',
                        'Hidrolik sistem emiş ve dönüş filtrelerinin komple değişimi',
                        'Motor supap ayarlarının ve enjektör püskürtme değerlerinin kontrolü',
                        'Fren kampanalarının sökülerek balata ve merkez kontrolünün yapılması',
                        'Asansör rulmanlarının ve yan kaydırıcı (side-shift) pabuçlarının kontrolü',
                        'Komple elektrik tesisatı, marş ve şarj dinamosu performans ölçümü'
                    ]
                },
                '2000': {
                    heading: '2000 Saat Ağır Revizyon ve Komple Sistem Yenileme Bakımı',
                    duration: '1 İş Günü',
                    items: [
                        '1000 saat bakımındaki tüm motor, şanzıman ve filtre paketinin uygulanması',
                        'Hidrolik sistem yağının tamamen boşaltılarak tank temizliği ve yeni yağ dolumu',
                        'Soğutma sistemi radyatör temizliği ve antifrizin komple yenilenmesi',
                        'Motor triger / zamanlama sistemi ve devirdaim pompası kontrolü',
                        'Ön ve arka tekerlek porya rulmanlarının sökülüp greslenmesi ve keçe değişimi',
                        'Hidrolik pompa debi (bar) ölçümü ve valf bloğu basınç kalibrasyonu',
                        'Forklift çatallarının topuk aşınma kalınlık ve çatlak (İSG) ölçümü',
                        'Tam yük altında yürüyüş, rampa kalkış ve kaldırma performans testi'
                    ]
                }
            },
            ev: {
                label: 'AKÜLÜ (ELEKTRİKLİ) FORKLIFT',
                '250': {
                    heading: '250 Saat Akü, Kontaktör ve Güvenlik Kontrol Bakımı',
                    duration: '1.5 Saat',
                    items: [
                        'Traksiyoner akü hücrelerinin saf su seviyesi ve üst yüzey temizliği',
                        'Akü kutup başları, köprü bağlantıları ve rekorların oksit/tork kontrolü',
                        'Yürüyüş ve hidrolik pompa motoru çalışma sesi / sıcaklık kontrolü',
                        'Asansör kızakları, kaldırma zincirleri ve direksiyon aksı yağlaması',
                        'Elektronik sürücü kartı (inverter) soğutucu fan ve toz temizliği',
                        'Acil stop butonu, emniyet kemeri ve koltuk switch güvenlik testi',
                        'Fren pedalı, rejeneratif frenleme ve el freni kalibrasyonu',
                        'Şarj redresörü kablo, fiş ve şarj kesme otomatiği kontrolü'
                    ]
                },
                '500': {
                    heading: '500 Saat Elektronik Sürücü, Akü Yoğunluk ve Hidrolik Bakımı',
                    duration: '2 - 3 Saat',
                    items: [
                        '250 saat bakımındaki tüm kontrollerin eksiksiz uygulanması',
                        'Tüm akü hücrelerinin bome (asit yoğunluğu) ve voltaj düşüm ölçümü',
                        'Ana kontaktör uçlarının (platin) aşınma ve ark kontrolü',
                        'Bilgisayarlı diyagnostik ile sürücü kartı hata geçmişi ve parametre kontrolü',
                        'Hidrolik yağ seviyesi ve dönüş filtresinin kontrolü / değişimi',
                        'Asansör zincir gerginlik ayarı ve çatal aşınma kontrolü',
                        'DC motorlarda kömür (fırça) boyu ve kollektör yüzey kontrolü',
                        'Şasi kaçak akım (izolasyon) ölçümü ve kablo tesisatı kontrolü'
                    ]
                },
                '1000': {
                    heading: '1000 Saat Detaylı Redüktör, Hidrolik ve Motor Bakımı',
                    duration: '3.5 - 4.5 Saat',
                    items: [
                        '500 saat bakımındaki tüm elektronik ve akü testlerinin uygulanması',
                        'Yürüyüş redüktör / diferansiyel dişli kutusu yağının değiştirilmesi',
                        'Hidrolik dönüş ve havalandırma filtrelerinin yenilenmesi',
                        'Yürüyüş, pompa ve direksiyon motorlarının basınçlı kuru hava ile temizliği',
                        'Fren hidrolik yağının yenilenmesi ve balata kalınlık kontrolü',
                        'Asansör rulmanları ve tilt burçlarının boşluk/aşınma kontrolü',
                        'Güç kabloları ve elektronik kart soketlerinin termal kontrolü',
                        'Akü deşarj kapasite testi ve dengeleme (equalizing) şarj kontrolü'
                    ]
                },
                '2000': {
                    heading: '2000 Saat Kapsamlı Elektrikli Forklift Ağır Bakımı',
                    duration: '6 - 8 Saat',
                    items: [
                        '1000 saat bakımındaki tüm redüktör ve filtre işlemlerinin uygulanması',
                        'Hidrolik sistem yağının komple yenilenmesi ve valf basınç ayarı',
                        'Yürüyüş ve pompa motoru rulmanlarının değişimi ve rotor bakımı',
                        'Sürücü kartı (IGBT) altında yer alan termal macunların yenilenmesi',
                        'Tekerlek porya rulmanlarının sökülerek temizlenmesi ve greslenmesi',
                        'Asansör zincirleri, hortum makaraları ve hidrolik hortumların yenilenmesi',
                        'Traksiyoner akü hücrelerinin kapasite raporu ve sülfat giderme işlemi',
                        'Tam yük altında elektronik akım çekiş ve kaldırma hızı testi'
                    ]
                }
            }
        };

        let activePowertrain = 'ic';
        let activeHour = '250';

        function renderMaintenanceModule() {
            const data = maintenanceDatabase[activePowertrain][activeHour];
            const powertrainLabel = maintenanceDatabase[activePowertrain].label;

            document.getElementById('maint-badge-title').textContent = `${powertrainLabel} — ${activeHour} SAAT PERİYODİK BAKIM PROTOKOLÜ`;
            document.getElementById('maint-main-heading').textContent = data.heading;
            document.getElementById('maint-duration-spec').textContent = data.duration;

            const container = document.getElementById('checklist-items');
            if (!container) return;
            container.innerHTML = data.items.map((item, idx) => `
                <div class="flex items-start gap-3 p-3.5 rounded-xl theme-card border theme-border">
                    <span class="font-mono text-xs font-bold px-2 py-0.5 rounded theme-elevated border theme-border theme-accent-text shrink-0 mt-0.5">
                        0${idx + 1}
                    </span>
                    <span class="text-xs sm:text-sm font-medium theme-text leading-snug">
                        ${item}
                    </span>
                </div>
            `).join('');
        }

        function switchPowertrain(type) {
            activePowertrain = type;
            const icBtn = document.getElementById('powertrain-ic-btn');
            const evBtn = document.getElementById('powertrain-ev-btn');

            if (type === 'ic') {
                icBtn.className = 'px-4 py-2.5 rounded-lg text-xs font-bold uppercase tracking-wider theme-btn-primary shadow-sm transition-all cursor-pointer';
                evBtn.className = 'px-4 py-2.5 rounded-lg text-xs font-bold uppercase tracking-wider theme-text-sec transition-all cursor-pointer';
            } else {
                evBtn.className = 'px-4 py-2.5 rounded-lg text-xs font-bold uppercase tracking-wider theme-btn-primary shadow-sm transition-all cursor-pointer';
                icBtn.className = 'px-4 py-2.5 rounded-lg text-xs font-bold uppercase tracking-wider theme-text-sec transition-all cursor-pointer';
            }
            renderMaintenanceModule();
        }

        function selectMaintenanceHour(hour) {
            activeHour = hour;
            document.querySelectorAll('.maint-hour-btn').forEach(btn => {
                const btnHour = btn.getAttribute('data-hour');
                const titleSpan = btn.querySelector('span:first-child');
                if (btnHour === hour) {
                    btn.className = 'maint-hour-btn p-4 rounded-xl border-2 theme-border theme-surface text-left transition-all cursor-pointer';
                    titleSpan.className = 'font-mono font-extrabold text-xl sm:text-2xl theme-accent-text';
                } else {
                    btn.className = 'maint-hour-btn p-4 rounded-xl border theme-border theme-body text-left transition-all cursor-pointer';
                    titleSpan.className = 'font-mono font-extrabold text-xl sm:text-2xl theme-text';
                }
            });
            renderMaintenanceModule();
        }

        function scheduleSelectedMaintenance() {
            const powertrainLabel = maintenanceDatabase[activePowertrain].label;
            const selectEl = document.getElementById('dispatch-category');
            const machineSelect = document.getElementById('dispatch-machine-select');
            const noteInput = document.getElementById('dispatch-brand-input');

            if (selectEl) {
                selectEl.value = '250 / 500 / 1000 / 2000 Saat Periyodik Bakım Fiyat Teklifi';
            }
            if (machineSelect) {
                machineSelect.value = activePowertrain === 'ev'
                    ? 'Akülü (Elektrikli) Forklift'
                    : 'Dizel Forklift';
            }
            if (noteInput && !noteInput.value.trim()) {
                noteInput.value = `${powertrainLabel} — ${activeHour} Saat Periyodik Bakım Teklifi`;
            }
            switchFormMode('quote', true);
            focusUnifiedForm();
        }

        /* -------------------------------------------------------------------
           6. S.S.S. AKORDEON ETKİLEŞİMİ
        -------------------------------------------------------------------- */
        document.querySelectorAll('.faq-trigger').forEach(trigger => {
            trigger.addEventListener('click', () => {
                const content = trigger.nextElementSibling;
                const icon = trigger.querySelector('.faq-icon');
                const isOpen = !content.classList.contains('hidden');

                document.querySelectorAll('.faq-content').forEach(c => c.classList.add('hidden'));
                document.querySelectorAll('.faq-icon').forEach(i => i.textContent = '+');
                document.querySelectorAll('.faq-trigger').forEach(t => t.setAttribute('aria-expanded', 'false'));

                if (!isOpen) {
                    content.classList.remove('hidden');
                    icon.textContent = '−';
                    trigger.setAttribute('aria-expanded', 'true');
                }
            });
        });

        /* -------------------------------------------------------------------
           7. ÇEREZ BİLDİRİM ÇUBUĞU (analitik etkin olduğunda görünür)
        -------------------------------------------------------------------- */
        (function() {
            const cookieBar = document.getElementById('cookie-notice-bar');
            if (!cookieBar) return;
            // Analitik yapılandırılmadıysa çubuk hiç gösterilmez
            if (!window.ASN_TAG_ENABLED) return;

            let cookieConsent = null;
            try { cookieConsent = localStorage.getItem('asn_cookie_ok'); } catch (e) {}
            if (cookieConsent === '1' || cookieConsent === '0') return;

            cookieBar.classList.remove('hidden');

            function rememberCookieConsent(value) {
                try { localStorage.setItem('asn_cookie_ok', value); } catch (e) {}
                cookieBar.classList.add('hidden');
            }

            const cookieAcceptBtn = document.getElementById('cookie-accept-btn');
            const cookieDeclineBtn = document.getElementById('cookie-decline-btn');

            if (cookieAcceptBtn) cookieAcceptBtn.addEventListener('click', function() {
                rememberCookieConsent('1');
                if (typeof window.ASN_LOAD_TAGS === 'function') window.ASN_LOAD_TAGS();
            });
            if (cookieDeclineBtn) cookieDeclineBtn.addEventListener('click', function() {
                rememberCookieConsent('0');
            });
        })();

        /* -------------------------------------------------------------------
           8. GA4 DÖNÜŞÜM OLAYLARI
           Hangi kanalın iş getirdiğini ölçmek için: tel_click, wa_click,
           form_submit. Onay verilmediyse gtag tanımlı olabilir ama consent
           "denied" olduğu için Google veri toplamaz; yine de gönderim yapmayız.
        -------------------------------------------------------------------- */
        (function() {
            function analyticsAllowed() {
                try { return localStorage.getItem('asn_cookie_ok') === '1'; } catch (e) { return false; }
            }
            function track(eventName, params) {
                if (!analyticsAllowed()) return;
                if (typeof window.gtag !== 'function') return;
                try { window.gtag('event', eventName, params || {}); } catch (e) {}
            }

            // Telefon tıklamaları
            document.querySelectorAll('a[href^="tel:"]').forEach(function(a) {
                a.addEventListener('click', function() {
                    track('tel_click', {
                        phone: a.getAttribute('href').replace('tel:', ''),
                        location: a.closest('footer') ? 'footer' : (a.closest('header') ? 'header' : 'body')
                    });
                });
            });

            // WhatsApp tıklamaları
            document.querySelectorAll('a[href*="wa.me"]').forEach(function(a) {
                a.addEventListener('click', function() {
                    var ctx = 'body';
                    if (a.closest('footer')) ctx = 'footer';
                    else if (a.closest('header')) ctx = 'header';
                    else if (a.closest('form')) ctx = 'form';
                    track('wa_click', { location: ctx });
                });
            });

            // E-posta tıklamaları
            document.querySelectorAll('a[href^="mailto:"]').forEach(function(a) {
                a.addEventListener('click', function() {
                    track('email_click', {
                        location: a.closest('footer') ? 'footer' : (a.closest('header') ? 'header' : 'body')
                    });
                });
            });

            // Form gönderimi başarılı olduğunda olay (form submit dinleyicisinden)
            window.ASN_TRACK_FORM = function(params) {
                track('generate_lead', params || {});
            };
        })();
