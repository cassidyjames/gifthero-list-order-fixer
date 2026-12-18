# GiftHero List Order Fixer

Bookmarklet to fix GiftHero wish lists when reordering is unreliable

## Background

I've had a GiftHero wishlist for years, with lots of items added, removed, and reordered over time.

GiftHero stores "sequence" integers on items to determine their sort order; when you reorder an item, it's assigned a sequence number halfway between its new neighbors. I discovered that these sequence numbers are actually based on the Unix timestamp of when you originally added the item to the list—presumably because the default sort order _says_ it's by "most recent" but then GiftHero added list rearranging some time later.

Specifically, each sequence is a Unix timestamp multiplied by 10⁷, presumably to leave room for millions of in-between values per second. Buuut the resulting number is actually bigger than `Number.MAX_SAFE_INTEGER`, which means JavaScript can't store them exactly, so they get rounded. And finally, if multiple items end up with the **same** sequence number, reordering items around those causes a cascading failure where everything starts conflicting, and reordering breaks.

This bookmarklet uses the GiftHero API to reset all of the list items' sequence numbers to match their current order while eliminating those problematic collisions.

## Install

Open `index.html` (or the [live site](https://cassidyjames.com/gifthero-list-order-fixer/)), and drag the button to your bookmarks bar. You may need to show your browser's bookmarks bar (e.g. with Ctrl+Shift+B).

Or just create a bookmark by hand and paste the contents of [bookmarklet.txt](bookmarklet.txt) as its URL.

## Use

1. Open one of your own GiftHero wish lists
2. Click the bookmark
3. Check the summary and confirm

## Undo

Before changing anything, the bookmarklet saves the current sequence to your browser's local storage (under `gifthero-order-backup-<list-id>`). To restore the old order, run this script in the console when viewing the wish list:

```js
{
  const list = location.pathname.match(/^\/list\/([0-9a-f-]{36})/)[1];
  const items = JSON.parse(localStorage.getItem(`gifthero-order-backup-${list}`));
  const xsrf = decodeURIComponent(document.cookie.match(/(?:^|; )XSRF-TOKEN=([^;]+)/)[1]);
  const r = await fetch('/api/v1/items/reorder', {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json', 'Accept': 'application/json', 'X-Requested-With': 'XMLHttpRequest', 'X-XSRF-TOKEN': xsrf },
    body: JSON.stringify({ items }),
  });
  console.log(r.status, await r.text());
}
```

## Caveats

- This uses GiftHero's private API which is undocumented and could change or break at any time

- After adding, removing, and rearranging several items, the bug may appear again; run the bookmarklet again any time to fix it

- Tested in Firefox on a long-running list with <100 items; other browsers and very large lists are untested

- If I make changes to this bookmarklet, you'll need to update yours, too: either delete your current one and drag the new one to the bookmarks bar again, or edit yours to match the button's new link (or the contents of [bookmarklet.txt](bookmarklet.txt))

## Development

1. Edit `fix-order.js` as needed; leave out `//` comments and end every statement with a semicolon since the script will be squished into a single line

2. Edit `index.html` as needed; the build step will inject the latest bookmarklet into the link

3. Run `python3 build.py` to regenerate and inject the bookmarklet
