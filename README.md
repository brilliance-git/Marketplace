# Marketplace

A Claude Code skill that turns photos into listings.

**Usage:** in a Claude Code session on this repo, attach photos of an item and say `/list-item` (or just "list this"). Add any notes you have, e.g. condition, flaws, what's included.

Claude will:
1. Identify the item from the photos (and ask if a value-critical detail is unclear)
2. Price it from recent **sold** comps: list price, floor, quick-sale price
3. Recommend **eBay** or **Facebook Marketplace**, and fixed price vs. auction, with net-after-fees for each
4. Draft the title, description, category, condition, and shipping
5. **Show you the draft for approval**; nothing is posted without your OK
6. Post to eBay via the API, or give you a copy-paste package for Facebook Marketplace
7. Log it in `listings/log.csv` and save everything in `listings/<date>-<item>/`

## Files
- `seller-profile.md`: your location, pricing style, platform rules, boilerplate. **Edit this to change behavior.**
- `.claude/skills/list-item/SKILL.md`: the workflow
- `.claude/skills/list-item/scripts/ebay.py`: eBay Sell API client (no dependencies)
- `EBAY_SETUP.md`: one-time steps to connect eBay
- `inbox/`: drop photos here via GitHub upload if needed
- `listings/`: one folder per item, plus `log.csv`
