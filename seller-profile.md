# Seller Profile

The `list-item` skill reads this file on every run. Edit anything here and the skill follows it.

## Location & logistics
- **Location:** Minneapolis, MN 55410 (south Minneapolis / Lake Harriet area)
- **Shipping:** Yes, happily ships anywhere in the US.
- **Local pickup:** Yes (Facebook Marketplace). Public meetup or porch pickup.
- **Default handling time:** 2 business days
- **Default package origin ZIP:** 55410

## Pricing style
- **Goal:** Balanced. Price to sell within ~2 weeks, not rock-bottom and not a lottery ticket.
- **Offers:** Accept offers on eBay fixed-price listings. Auto-decline below the floor price.
- **Floor:** By default ~80% of list price unless the item says otherwise.
- **Auctions:** Suggest a 7-day auction when the value is uncertain or there's strong collector demand (vintage, collectibles, rare variants, sports/trading cards, items with few recent comps but clear demand). Otherwise use fixed price ("Buy It Now"), 30-day Good 'Til Cancelled.
- **Auction start:** Usually ~60–70% of expected sale price, or $0.99 start only for high-demand items with many watchers in the comps. Suggest a reserve only for items above $150.

## Fee assumptions (update if eBay/Facebook change them)
- **eBay:** ~13.6% final value fee on total (item + shipping) + $0.40 per order. Some categories differ (e.g. sneakers $150+, trading cards, guitars).
- **Facebook Marketplace, local pickup:** $0 fee.
- **Facebook Marketplace, shipped:** ~10% (min $0.80). Assume local pickup by default.

## Platform rules
Recommend **eBay** when most of these are true:
- Ships easily (fits in a box, under ~20 lb, not fragile glass/furniture)
- Branded, collectible, niche, vintage, electronics, parts, media, clothing with a good brand
- Expected net after fees + shipping is $25 or more
- National demand clearly beats Minneapolis local demand

Recommend **Facebook Marketplace** when any of these are true:
- Bulky or heavy: furniture, appliances, large decor, exercise equipment, bikes, patio items
- Expected value under ~$25 (eBay fees + shipping eat it)
- Strong local demand (kids' gear, household basics, tools, seasonal items like snowblowers in fall)
- Fragile and hard to pack

If it's close, show the expected net for both and recommend one.

## Voice & boilerplate
- **Tone:** Friendly, honest, concise. Lead with what it is and its condition. Call out flaws plainly; that prevents returns.
- **eBay footer:**
  > Ships within 2 business days from Minneapolis, MN, carefully packed. Please see all photos, which are part of the description. Feel free to message with any questions!
- **Facebook footer:**
  > Pickup in south Minneapolis (55410). Happy to ship as well. If you're seeing this, it's still available!

## eBay account settings
Fill these in once eBay is connected (run `python3 .claude/skills/list-item/scripts/ebay.py setup`).
- **Marketplace:** EBAY_US
- **Merchant location key:** `mpls-55410`
- **Fulfillment (shipping) policy ID:** _TBD_
- **Return policy ID:** _TBD_
- **Payment policy ID:** _TBD_
- **Default returns:** 30-day returns, buyer pays return shipping (set in the eBay return policy)
