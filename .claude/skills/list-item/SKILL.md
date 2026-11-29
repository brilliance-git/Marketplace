---
name: list-item
description: Turn photos of an item into a ready-to-sell listing. Identifies the item, researches sold comps to price it, recommends eBay or Facebook Marketplace (and fixed price vs. auction), drafts the title and description, waits for the user's approval, then posts to eBay via the API or hands over a copy-paste package for Facebook Marketplace. Use when the user shares photos of something they want to sell, or says "list this", "price this", "sell this", or invokes /list-item.
---

# List an item for sale

Always read `seller-profile.md` (repo root) first. It holds the user's location, pricing style, fee assumptions, platform rules, boilerplate and eBay policy IDs. It overrides anything in this file.

Work through the steps in order. **Never post or publish anything before the user explicitly approves the draft in step 6.**

## 1. Intake
- Collect every photo the user provided plus any notes (condition, flaws, what's included, "pickup only", etc.).
- Create a folder `listings/YYYY-MM-DD-<short-slug>/` and save the photos into `photos/` inside it as `01.jpg`, `02.jpg`, … in the best display order (clear full front shot first, then sides/back, labels/model numbers, flaws last). If a photo is only visible in the conversation and isn't a file on disk, carry on with the analysis. eBay posting needs the files, so in step 7 ask the user to upload them to the repo's `inbox/` folder on GitHub (github.com → the repo → `inbox` → Add file → Upload files), then `git pull` and move them in.

## 2. Identify
From the photos and notes, determine: what it is, brand, model/part number, variant (size, color, capacity, edition, year), condition, visible flaws, and included accessories.
- Zoom in on labels, tags, serial plates, and markings. Quote exact model numbers you can read.
- If something that materially changes the price is uncertain (e.g. 64GB vs 256GB, original vs reproduction, working vs untested), **ask the user** with one short list of questions before pricing. Don't guess on value-critical details.
- Map the condition to eBay condition IDs: `NEW`, `NEW_OTHER` (open box), `USED_EXCELLENT`, `USED_VERY_GOOD`, `USED_GOOD`, `USED_ACCEPTABLE`, `FOR_PARTS_OR_NOT_WORKING`. Some categories only allow some values; `aspects` may reveal constraints.

## 3. Price (sold comps, not asking prices)
- Search for **recently sold/completed** prices for the same item and condition (last ~90 days). Use WebSearch, and try the eBay sold-listings page via web-fetch:
  `https://www.ebay.com/sch/i.html?_nkw=<url-encoded query>&LH_Sold=1&LH_Complete=1`
  Also useful: PriceCharting (games/cards/media), WorthPoint snippets, Reverb (music gear), StockX/GOAT (sneakers), Facebook/Craigslist local asks for bulky items (asking prices: discount ~15–25%).
- Collect 3–6 comps with price, condition, date and link. Drop outliers and explain why (bundle, broken, different model).
- Produce:
  - **List price**: what the profile's pricing style says to ask
  - **Floor**: lowest acceptable offer (profile default ~80% of list)
  - **Quick-sale price**: what moves it within a few days
  - **Confidence**: high / medium / low, with a one-line reason
- **Auction check** (per the profile's auction rules): recommend a 7-day auction with a start price (and reserve if > $150) when value is uncertain or collector demand is strong; otherwise fixed price + Best Offer.
- If comps can't be found at all, say so plainly and give a reasoned estimate marked low-confidence. Never invent comps.

## 4. Pick the platform
Apply the profile's platform rules. Estimate shipping (weight/size → USPS Ground Advantage / UPS Ground ballpark from 55410) and compute expected **net to the user** for each platform:
- eBay net ≈ price − (fee % × (price + shipping charged)) − per-order fee − shipping cost (if free shipping)
- Facebook local net ≈ price (no fee)
Recommend one, with the numbers and a one-line reason.

## 5. Draft the listing

**eBay**
- Title: ≤ 80 characters, keyword-first: Brand + Model + key specs + variant + condition hint. No ALL CAPS spam, no "L@@K".
- Category: run `python3 .claude/skills/list-item/scripts/ebay.py categories "<item>"` when eBay is connected; otherwise propose the category path by name.
- Item specifics: run `... ebay.py aspects <category_id>` and fill every REQUIRED and as many recommended aspects as the photos support.
- Description (simple HTML: `<p>`, `<ul>`, `<b>`): what it is, condition with honest flaw callouts, what's included / not included, measurements if relevant, then the profile's eBay footer.
- Shipping: package weight + dimensions estimate (pounds/inches).

**Facebook Marketplace**
- Title: plain and searchable (Brand + item + key detail), ≤ ~100 characters.
- Price, Category (FB's category names), Condition (New / Used – Like New / Used – Good / Used – Fair).
- Description: short, friendly, plain text, key details as a few lines, flaws stated, then the profile's Facebook footer.
- Photo order (by filename).

Write the draft to the item folder:
- `listing.md`: human-readable draft (everything above + pricing rationale + comps)
- `listing.json` (eBay only): follow `listing.template.json` in this skill folder; fill policies from the profile.

## 6. Review (hard stop)
Show the user the full draft in chat: recommended platform + why, price/format, net estimate, title, description, category, condition, item specifics, shipping, comps. Then ask: **"Approve, or tell me what to change?"**
Apply any edits and show the changed parts again. Proceed only on a clear approval ("approve", "post it", "looks good, go").

## 7. Post

**eBay**
1. `python3 .claude/skills/list-item/scripts/ebay.py check`. If eBay isn't connected, stop: point the user to `EBAY_SETUP.md`, and offer to save the listing as ready-to-post (status `ready` in the log) so it can be posted once connected. Offer a Facebook-style paste package for eBay's web form as a fallback.
2. If policy IDs in the profile are still `TBD`, run `ebay.py setup`, show the output, and ask the user which policies to use; write them into the profile.
3. `python3 .claude/skills/list-item/scripts/ebay.py post listings/<folder>/listing.json`. This uploads photos, creates the item + offer, and publishes. Report the live link.
   If publish fails, show the error, fix the JSON (common causes: missing required aspect, invalid condition for category, title > 80 chars), and retry. The script reuses the saved offer ID.

**Facebook Marketplace**: produce the **paste package** as one clean block, in the order FB's form asks:
```
PHOTOS (upload in this order): 01.jpg, 02.jpg, …
TITLE: …
PRICE: $…
CATEGORY: …
CONDITION: …
DESCRIPTION:
…
AVAILABILITY: List as single item
LOCATION: Minneapolis, MN 55410
DELIVERY: Local pickup (+ Shipping if the item is shippable)
```
Add 2–3 tips if useful (e.g. "boost not needed", "relist/renew after 7 days if no bites, drop 10%").
Also save it as `listings/<folder>/facebook.txt`.

## 8. Log and save
- Append a row to `listings/log.csv`: `date,slug,item,platform,format,list_price,floor,status,url` (status: `draft`, `ready`, `live`, `sold`, `withdrawn`).
- Commit the item folder and log, and push to the session's working branch (the container is ephemeral; unsaved work is lost).
- When the user later says something sold, update the log row (status `sold`, add sale price in the url column note or a new column if they want). Use past sold prices in the log as extra comps for similar items.

## Batch mode
If the photos clearly show multiple different items, confirm the grouping with the user, then run steps 2–5 per item and present all drafts together in step 6 (approve each individually).
