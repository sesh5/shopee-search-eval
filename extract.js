// Shopee SG search extractor, v3.3 (2026-12-04: price fix, shop-banner ads, full page URL kept so price filters are recorded).
// Run on a shopee.sg search results page, logged in, after typing the query EXACTLY as in queries.csv.
// Saves one JSON file per query to ~/Downloads (shopee_<keyword>_<time>.json); ingest.py turns those into results.csv.
// Written without seeing the live page (Shopee shows a login wall to logged-out visitors), so CHECK THE TABLE
// it prints on your first run: 10+ rows, titles look right, the Ad column matches what you see on screen.
(async () => {
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  for (let i = 0; i < 8; i++) { window.scrollBy(0, window.innerHeight * 0.8); await sleep(600); }
  window.scrollTo(0, 0);

  const keyword = new URL(location.href).searchParams.get('keyword') || '';
  if (!keyword) { console.error('No ?keyword= in the URL. Run this on a search results page.'); return; }

  // Products above the "Search result for" heading sit in Shopee's sponsored shop banner (marked Ad), not the result grid.
  const heading = [...document.querySelectorAll('div, span, h1, h2')]
    .filter((el) => /^Search result for/i.test((el.innerText || '').trim()))
    .sort((x, y) => x.innerText.length - y.innerText.length)[0];
  const aboveGrid = (el) => !!heading && !!(heading.compareDocumentPosition(el) & Node.DOCUMENT_POSITION_PRECEDING);
  if (!heading) console.warn('Could not find the "Search result for" heading: the shop-banner ads may be tagged organic.');

  const seen = new Set();
  const cards = [];
  for (const a of document.querySelectorAll('a[href]')) {
    const href = a.getAttribute('href') || '';
    const m = href.match(/-i\.(\d+)\.(\d+)/) || href.match(/\/product\/(\d+)\/(\d+)/);
    if (!m) continue;
    const id = `${m[1]}.${m[2]}`;
    if (seen.has(id)) continue;
    // The card is the list item holding the link, or the link itself.
    const card = a.closest('li') || a.closest('[data-sqe="item"]') || a;
    const text = (card.innerText || '').trim();
    if (!/\$/.test(text)) continue; // not a product card
    seen.add(id);
    const raw = text.split('\n').map((s) => s.trim()).filter(Boolean);
    // Shopee renders the dollar sign on its own line ("$" then "21.87"): glue them back together.
    const lines = [];
    for (let i = 0; i < raw.length; i++) {
      if (raw[i] === '$' && i + 1 < raw.length) { lines.push('$' + raw[i + 1]); i++; } else lines.push(raw[i]);
    }
    const isAd = aboveGrid(card) ||
      lines.some((l) => /^(ad|ads|sponsored)$/i.test(l)) ||
      !!card.querySelector('[aria-label*="sponsor" i], [aria-label="Ad" i], [data-sqe="ad"]');
    // A range must have a dollar sign on both ends, so a discount like "-48%" is never read as a price.
    const price = (lines.join(' ').match(/\$[\d,]+(?:\.\d+)?(?:\s*[-–~]\s*\$[\d,]+(?:\.\d+)?)?/) || [''])[0];
    const sold = (text.match(/([\d.,]+\s*k?\+?)\s*sold/i) || ['', ''])[1];
    const rating = lines.find((l) => /^[1-5](\.\d)?$/.test(l)) || '';
    const title = lines.filter((l) => !/\$/.test(l) && !/^(ad|ads|sponsored)$/i.test(l)).sort((x, y) => y.length - x.length)[0] || '';
    cards.push({
      page_position: cards.length + 1,
      block: isAd ? 'sponsored' : 'organic',
      title, price, rating, sold,
      url: new URL(href, location.origin).href.split('?')[0],
      img: (card.querySelector('img') || {}).src || '',
      raw_text: lines.join(' | '),
    });
  }

  // Keep everything on the page up to and including the 10th organic result.
  let organic = 0;
  const kept = [];
  for (const c of cards) {
    kept.push(c);
    if (c.block === 'organic') organic++;
    if (organic >= 10) break;
  }
  let o = 0, s = 0;
  for (const c of kept) c.block_rank = c.block === 'organic' ? ++o : ++s;

  console.table(kept.map(({ page_position, block, title, price, rating, sold }) => ({ page_position, block, title: title.slice(0, 60), price, rating, sold })));
  if (organic < 10) console.warn(`Only ${organic} organic results found. Scroll down and run again.`);
  if (!kept.some((c) => c.block === 'sponsored')) console.warn('No ads detected. If you can see Ad labels on screen, tell Claude: the ad detector needs fixing before you collect more.');

  const payload = { keyword, surface: 'shopee_app_search', captured_at: new Date().toISOString(), page_url: location.href, cards: kept };
  const blob = new Blob([JSON.stringify(payload, null, 1)], { type: 'application/json' });
  const link = document.createElement('a');
  link.href = URL.createObjectURL(blob);
  link.download = `shopee_${keyword.replace(/[^a-z0-9]+/gi, '_').slice(0, 60)}_${Date.now()}.json`;
  document.body.appendChild(link); link.click(); link.remove();
  console.log(`Saved ${kept.length} results for "${keyword}".`);
})();
