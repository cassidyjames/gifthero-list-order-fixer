(async () => {
  const match = location.pathname.match(/^\/list\/([0-9a-f-]{36})/);
  if (location.hostname !== 'www.gifthero.com' || !match) {
    alert('Open one of your GiftHero wish lists, then click this bookmarklet again.');
    return;
  }
  const list = match[1];

  try {
    const el = document.querySelector('[data-page]');
    const raw = el.tagName === 'SCRIPT' ? el.textContent : el.dataset.page;
    const version = JSON.parse(raw).version;

    const res = await fetch(`/list/${list}/reorder`, {
      headers: { 'X-Inertia': 'true', 'X-Inertia-Version': version, 'X-Requested-With': 'XMLHttpRequest' },
    });
    if (!res.ok) throw new Error(`couldn't load the list (HTTP ${res.status}). Try reloading the page first.`);
    const { props } = await res.json();
    const giftlist = props.giftlist?.data;
    if (!giftlist?.is_owner) throw new Error('you can only fix the order of your own lists.');

    const items = props.items.data;
    const sequences = items.map(i => i.sequence);
    const duplicates = sequences.length - new Set(sequences).size;

    const ok = confirm(
      `Renumber all ${items.length} items in “${giftlist.name}”, keeping the order they're in now?\n\n` +
      `Items sharing a position with another item: ${duplicates}`
    );
    if (!ok) return;

    const backup = Object.fromEntries(items.map(i => [i.uuid, i.sequence]));
    localStorage.setItem(`gifthero-order-backup-${list}`, JSON.stringify(backup));

    const newest = Math.floor(Date.now() / 1000);
    const payload = Object.fromEntries(items.map((i, n) => [i.uuid, (newest - n) * 10000000]));
    const xsrf = decodeURIComponent(document.cookie.match(/(?:^|; )XSRF-TOKEN=([^;]+)/)[1]);
    const put = await fetch('/api/v1/items/reorder', {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
        'Accept': 'application/json',
        'X-Requested-With': 'XMLHttpRequest',
        'X-XSRF-TOKEN': xsrf,
      },
      body: JSON.stringify({ items: payload }),
    });
    const result = await put.json().catch(() => ({}));
    if (!put.ok || !result.success) throw new Error(`GiftHero didn't accept the update (HTTP ${put.status}).`);

    alert(`Done! ${items.length} items renumbered. The page will now reload.`);
    location.reload();
  } catch (error) {
    alert(`Couldn't fix the order: ${error.message}`);
  }
})();
