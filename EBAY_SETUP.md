# Connecting eBay (one-time, ~20 minutes)

The skill works without this step. You just get a paste package instead of an automatic post. Do this when you're ready to post to eBay automatically.

## 1. eBay seller account
- Sign in at ebay.com (or create an account) and make sure you can sell (payout bank account set up).
- Turn on **business policies** and create one of each at <https://www.ebay.com/bp/manage>:
  - **Shipping:** e.g. "Standard – calculated", USPS Ground Advantage, 2-day handling, from 55410
  - **Returns:** e.g. 30 days, buyer pays return shipping
  - **Payment:** eBay managed payments (default)

## 2. eBay developer keys (free)
1. Sign up at <https://developer.ebay.com> with the same eBay account.
2. **Application Keys** → create a **Production** keyset. Note the **App ID (Client ID)** and **Cert ID (Client Secret)**. (If it asks about marketplace account deletion notifications, choose the exemption option: you're not storing other users' data.)
3. **User Tokens** → next to the production keyset choose **Get a Token from eBay via Your Application** → *OAuth* → sign in and grant access.
   - Make sure the scopes include `sell.inventory` and `sell.account`.
   - Copy the **Refresh Token** (valid ~18 months), not just the 2-hour access token.

## 3. Put the keys in your Claude cloud environment
Don't paste these into the chat. Instead, in Claude Code on the web open the environment menu in the session's title bar → **Edit** → **Environment variables**, and add:

```
EBAY_CLIENT_ID=<App ID>
EBAY_CLIENT_SECRET=<Cert ID>
EBAY_REFRESH_TOKEN=<Refresh token>
```

Start a new session afterwards so it picks them up. Note: environment variables are visible to every session in that environment, so use a personal environment.

## 4. Finish setup
In a session, say "set up eBay". Claude runs:
```
python3 .claude/skills/list-item/scripts/ebay.py check
python3 .claude/skills/list-item/scripts/ebay.py setup
```
and copies your policy IDs into `seller-profile.md`.

Optional: to practice without real listings, create a **Sandbox** keyset instead and add `EBAY_ENV=sandbox`.
