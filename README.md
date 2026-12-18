# GiftHero List Order Fixer

Bookmarklet to fix GiftHero wish lists when reordering is unreliable

## Background

I've had a GiftHero wishlist for years, with lots of items added, removed, and rearranged over time.

GiftHero stores "sequence" integers on items to determine their sort order; when you rearrange an item, it's assigned a sequence number halfway between its new neighbors. I discovered that these sequence numbers are actually based on the Unix timestamp of when you originally added the item to the list—presumably because the default sort order _says_ it's by "most recent" but then GiftHero added list rearranging some time later.

Specifically, each sequence is the Unix timestamp multiplied by 10⁷, which leaves room for millions of in-between values per second. That's actually too big for JavaScript to store exactly—anything above `Number.MAX_SAFE_INTEGER` (about 9 quadrillion) gets rounded to an even number—but it's still plenty of room for normal rearranging. The real problem comes when several items end up with the **same** sequence number; on my list, about a dozen items shared the exact same value. Every move near that pile-up splits the same shrinking gap in half until there's no room left, and GiftHero can't tell which of those items should come first.

This bookmarklet uses the GiftHero API to update all of the list items' sequence numbers to match their current order while eliminating those problematic collisions.

## Install

Open `index.html` and drag the button to your bookmarks bar. Or create a bookmark by hand and paste the contents of `bookmarklet.txt` as its URL.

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

## Development

Edit `fix-order.js`, then run `python3 build.py` to regenerate `bookmarklet.txt` and update the bookmarklet link in `index.html`. Leave out `//` comments and end every statement with a semicolon, because the build joins the script into a single line. You can edit everything else in `index.html` by hand; the build only touches the link's `href`.
