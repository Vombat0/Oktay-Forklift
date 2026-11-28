#!/usr/bin/env node
/**
 * ASN Özel Forklift Servis — kalite kapısı
 * CONSTRAINTS.md dosyasındaki sayısal kısıtları mekanik olarak doğrular.
 *
 * Kullanım:
 *   node scripts/check.mjs
 *
 * Çıkış kodları: 0 = tümü geçti, 1 = en az bir kural ihlal edildi
 */

import { readFileSync, existsSync, statSync } from 'node:fs';
import { execSync } from 'node:child_process';
import { gzipSync } from 'node:zlib';
import { readdirSync } from 'node:fs';

const KOK = new URL('..', import.meta.url).pathname.replace(/\/$/, '');
const sayfalar = ['index.html', 'hakkinda.html', 'garanti.html', 'kvkk.html', '404.html'];
const sonuclar = [];

function kaydet(ad, gecti, detay) {
  sonuclar.push({ ad, gecti, detay });
}

function oku(dosya) {
  return readFileSync(`${KOK}/${dosya}`, 'utf8');
}

// ─── 1) Yer tutucu taraması ────────────────────────────────────────────────
{
  // GA4 placeholder'ı (G-XXXXXXXXXX) ve form örnek formatları (05XX XXX XX XX)
  // meşru kullanımlardır; bunları dışlayıp gerçek yer tutucuları ararız.
  const desen = /TODO|VERGI-NO|VERGI-DAIRESI|ornek-alan-adi|\[AÇIK ADRES\]|\[DETAY\]|\[SÜRE\]|\[MÜŞTERİ ONAYI\]|\[TEDARİK SÜRESİ\]/g;
  const bulunan = [];
  for (const f of [...sayfalar, 'sitemap.xml', 'robots.txt']) {
    if (!existsSync(`${KOK}/${f}`)) continue;
    const icerik = oku(f);
    const eslesme = icerik.match(desen);
    if (eslesme) bulunan.push(`${f}: ${[...new Set(eslesme)].join(', ')}`);
  }
  kaydet('Yer tutucu yok', bulunan.length === 0, bulunan.join(' | ') || 'temiz');
}

// ─── 2) Erişilebilirlik yapısı ─────────────────────────────────────────────
{
  const hatalar = [];
  for (const f of sayfalar) {
    if (!existsSync(`${KOK}/${f}`)) continue;
    const h = oku(f);
    const h1 = (h.match(/<h1[\s>]/g) || []).length;
    if (h1 !== 1) hatalar.push(`${f}: h1=${h1}`);
    if (!/<main[\s>]/.test(h)) hatalar.push(`${f}: <main> yok`);
    if (!/skip-link/.test(h)) hatalar.push(`${f}: skip-link yok`);
  }
  kaydet('Erişilebilirlik yapısı (1×h1, main, skip-link)', hatalar.length === 0, hatalar.join(' | ') || 'tamam');
}

// ─── 3) URL tutarlılığı: canonical = temiz URL ─────────────────────────────
{
  const hatalar = [];
  for (const f of sayfalar) {
    if (f === '404.html' || !existsSync(`${KOK}/${f}`)) continue;
    const h = oku(f);
    const m = h.match(/<link rel="canonical" href="([^"]+)"/);
    if (!m) { hatalar.push(`${f}: canonical yok`); continue; }
    if (/\.html$/.test(m[1])) hatalar.push(`${f}: canonical .html içeriyor → ${m[1]}`);
  }
  kaydet('Canonical temiz URL', hatalar.length === 0, hatalar.join(' | ') || 'tamam');
}

// ─── 4) Ağırlık bütçeleri ──────────────────────────────────────────────────
{
  const hatalar = [];
  const kontrol = (dosya, maxKB) => {
    if (!existsSync(`${KOK}/${dosya}`)) return;
    const ham = statSync(`${KOK}/${dosya}`).size;
    const gz = gzipSync(readFileSync(`${KOK}/${dosya}`)).length;
    if (ham / 1024 > maxKB.ham) hatalar.push(`${dosya} ham ${(ham / 1024).toFixed(1)}KB > ${maxKB.ham}KB`);
    if (gz / 1024 > maxKB.gz) hatalar.push(`${dosya} gzip ${(gz / 1024).toFixed(1)}KB > ${maxKB.gz}KB`);
  };
  kontrol('index.html', { ham: 250, gz: 50 });
  kontrol('assets/styles.css', { ham: 40, gz: 10 });
  kaydet('Ağırlık bütçesi', hatalar.length === 0, hatalar.join(' | ') || 'tamam');
}

// ─── 5) Inline JS sözdizimi ────────────────────────────────────────────────
{
  const hatalar = [];
  let blokSayisi = 0;
  for (const f of sayfalar) {
    if (!existsSync(`${KOK}/${f}`)) continue;
    const h = oku(f);
    const bloklar = [...h.matchAll(/<script(?![^>]*ld\+json)[^>]*>([\s\S]*?)<\/script>/g)];
    for (const [, govde] of bloklar) {
      if (!govde.trim()) continue;
      blokSayisi++;
      try {
        execSync('node --check --input-type=module', { input: govde, stdio: 'pipe' });
      } catch {
        // --input-type=module script etiketleri için uygun değilse klasik mod dene
        try {
          execSync('node --check /dev/stdin', { input: govde, stdio: 'pipe' });
        } catch {
          hatalar.push(`${f}: sözdizimi hatası`);
        }
      }
    }
  }
  kaydet(`Inline JS sözdizimi (${blokSayisi} blok)`, hatalar.length === 0, hatalar.join(' | ') || 'tamam');
}

// ─── 6) JSON-LD geçerliliği ────────────────────────────────────────────────
{
  const hatalar = [];
  let blokSayisi = 0;
  for (const f of sayfalar) {
    if (!existsSync(`${KOK}/${f}`)) continue;
    const h = oku(f);
    for (const [, govde] of h.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)) {
      blokSayisi++;
      try { JSON.parse(govde); } catch (e) { hatalar.push(`${f}: ${e.message.slice(0, 60)}`); }
    }
  }
  kaydet(`JSON-LD geçerliliği (${blokSayisi} blok)`, hatalar.length === 0, hatalar.join(' | ') || 'tamam');
}

// ─── 7) CSS derleme güncelliği (uyarı niteliğinde) ─────────────────────────
{
  let guncel = true;
  try {
    const cikti = execSync('git status --porcelain src/ assets/styles.css index.html hakkinda.html garanti.html kvkk.html 404.html', { cwd: KOK, encoding: 'utf8' });
    guncel = cikti.trim() === '';
  } catch { /* git yoksa atla */ }
  kaydet('Çalışma ağacı temiz (CSS derlemesi commit edilmiş)', guncel, guncel ? 'temiz' : 'commit edilmemiş değişiklik var');
}

// ─── Rapor ─────────────────────────────────────────────────────────────────
console.log('\n  ASN Özel Forklift Servis — Kalite Kapısı\n  ' + '─'.repeat(58));
let basarisiz = 0;
for (const s of sonuclar) {
  const isaret = s.gecti ? '\x1b[32m✓\x1b[0m' : '\x1b[31m✗\x1b[0m';
  if (!s.gecti) basarisiz++;
  console.log(`  ${isaret} ${s.ad.padEnd(52)} ${s.gecti ? '' : '\n      → ' + s.detay}`);
}
console.log('  ' + '─'.repeat(58));
if (basarisiz === 0) {
  console.log(`  \x1b[32m${sonuclar.length}/${sonuclar.length} kural geçti\x1b[0m\n`);
  process.exit(0);
} else {
  console.log(`  \x1b[31m${basarisiz} kural ihlal edildi\x1b[0m (${sonuclar.length - basarisiz}/${sonuclar.length} geçti)\n`);
  process.exit(1);
}
