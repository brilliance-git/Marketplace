#!/usr/bin/env python3
"""Minimal eBay Sell API client for the list-item skill (stdlib only).

Credentials come from environment variables (set them in the cloud environment's
settings, never in the repo):
  EBAY_CLIENT_ID      App ID (Client ID) from developer.ebay.com
  EBAY_CLIENT_SECRET  Cert ID (Client Secret)
  EBAY_REFRESH_TOKEN  User refresh token (valid ~18 months)
  EBAY_ENV            "production" (default) or "sandbox"

Commands:
  check                          verify credentials work
  setup                          list business policies, create the inventory location
  categories "<query>"           suggest eBay categories for an item
  aspects <category_id>          required/recommended item specifics for a category
  upload-image <file> [...]      upload photos to eBay Picture Services, print URLs
  post <listing.json> [--draft]  create inventory item + offer and publish (or leave as draft)
"""
import base64
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid

ENV = os.environ.get("EBAY_ENV", "production").lower()
API = "https://api.sandbox.ebay.com" if ENV == "sandbox" else "https://api.ebay.com"
APIM = "https://apim.sandbox.ebay.com" if ENV == "sandbox" else "https://apim.ebay.com"
MARKETPLACE = "EBAY_US"
SCOPES = " ".join([
    "https://api.ebay.com/oauth/api_scope",
    "https://api.ebay.com/oauth/api_scope/sell.inventory",
    "https://api.ebay.com/oauth/api_scope/sell.account",
])
LOCATION_KEY = "mpls-55410"
LOCATION = {
    "location": {"address": {"city": "Minneapolis", "stateOrProvince": "MN",
                             "postalCode": "55410", "country": "US"}},
    "name": "Minneapolis 55410",
    "merchantLocationStatus": "ENABLED",
    "locationTypes": ["WAREHOUSE"],
}

_token = None


def die(msg):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def access_token():
    global _token
    if _token:
        return _token
    cid, secret, refresh = (os.environ.get(k) for k in
                            ("EBAY_CLIENT_ID", "EBAY_CLIENT_SECRET", "EBAY_REFRESH_TOKEN"))
    if not (cid and secret and refresh):
        die("eBay is not connected. Set EBAY_CLIENT_ID, EBAY_CLIENT_SECRET and "
            "EBAY_REFRESH_TOKEN in the environment settings (see EBAY_SETUP.md).")
    basic = base64.b64encode(f"{cid}:{secret}".encode()).decode()
    body = urllib.parse.urlencode({"grant_type": "refresh_token",
                                   "refresh_token": refresh, "scope": SCOPES}).encode()
    req = urllib.request.Request(f"{API}/identity/v1/oauth2/token", data=body, method="POST",
                                 headers={"Authorization": f"Basic {basic}",
                                          "Content-Type": "application/x-www-form-urlencoded"})
    status, _, data = _send(req)
    if status != 200:
        die(f"token refresh failed ({status}): {data}")
    _token = data["access_token"]
    return _token


def _send(req):
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            raw = r.read()
            return r.status, dict(r.headers), (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as e:
        raw = e.read()
        try:
            return e.code, dict(e.headers), json.loads(raw)
        except ValueError:
            return e.code, dict(e.headers), raw.decode(errors="replace")


def call(method, path, body=None, base=API, ok=(200, 201, 204)):
    headers = {"Authorization": f"Bearer {access_token()}",
               "Content-Language": "en-US", "Accept": "application/json",
               "X-EBAY-C-MARKETPLACE-ID": MARKETPLACE}
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(base + path, data=data, method=method, headers=headers)
    status, hdrs, resp = _send(req)
    if status not in ok:
        die(f"{method} {path} -> {status}: {json.dumps(resp, indent=2) if isinstance(resp, dict) else resp}")
    return status, hdrs, resp


def cmd_check():
    call("GET", f"/sell/account/v1/privilege")
    print(f"OK: connected to eBay ({ENV}).")


def cmd_setup():
    for kind in ("fulfillment", "return", "payment"):
        _, _, r = call("GET", f"/sell/account/v1/{kind}_policy?marketplace_id={MARKETPLACE}")
        items = r.get(f"{kind}Policies", [])
        print(f"\n{kind.upper()} POLICIES ({len(items)}):")
        for p in items:
            print(f"  {p[kind + 'PolicyId']}  {p.get('name')}")
        if not items:
            print("  (none) Create one at https://www.ebay.com/bp/manage, or opt in to "
                  "business policies first.")
    status, _, _ = call("GET", f"/sell/inventory/v1/location/{LOCATION_KEY}", ok=(200, 404))
    if status == 404:
        call("POST", f"/sell/inventory/v1/location/{LOCATION_KEY}", LOCATION)
        print(f"\nCreated inventory location '{LOCATION_KEY}'.")
    else:
        print(f"\nInventory location '{LOCATION_KEY}' already exists.")
    print("\nCopy the policy IDs into seller-profile.md under 'eBay account settings'.")


def cmd_categories(query):
    _, _, tree = call("GET", f"/commerce/taxonomy/v1/get_default_category_tree_id?marketplace_id={MARKETPLACE}")
    tid = tree["categoryTreeId"]
    q = urllib.parse.quote(query)
    _, _, r = call("GET", f"/commerce/taxonomy/v1/category_tree/{tid}/get_category_suggestions?q={q}")
    for s in r.get("categorySuggestions", [])[:8]:
        c = s["category"]
        path = " > ".join(a["categoryName"] for a in reversed(s.get("categoryTreeNodeAncestors", [])))
        print(f"{c['categoryId']:>8}  {path} > {c['categoryName']}")


def cmd_aspects(cat_id):
    _, _, tree = call("GET", f"/commerce/taxonomy/v1/get_default_category_tree_id?marketplace_id={MARKETPLACE}")
    _, _, r = call("GET", f"/commerce/taxonomy/v1/category_tree/{tree['categoryTreeId']}"
                          f"/get_item_aspects_for_category?category_id={cat_id}")
    for a in r.get("aspects", []):
        c = a.get("aspectConstraint", {})
        tag = "REQUIRED" if c.get("aspectRequired") else c.get("aspectUsage", "").lower()
        if tag in ("REQUIRED", "recommended"):
            vals = [v["localizedValue"] for v in a.get("aspectValues", [])[:12]]
            print(f"[{tag}] {a['localizedAspectName']}" + (f"  e.g. {', '.join(vals)}" if vals else ""))


def upload_image(path):
    boundary = uuid.uuid4().hex
    ctype = mimetypes.guess_type(path)[0] or "image/jpeg"
    with open(path, "rb") as f:
        content = f.read()
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"image\"; "
            f"filename=\"{os.path.basename(path)}\"\r\nContent-Type: {ctype}\r\n\r\n").encode() \
        + content + f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request(f"{APIM}/commerce/media/v1_beta/image/create_image_from_file",
                                 data=body, method="POST",
                                 headers={"Authorization": f"Bearer {access_token()}",
                                          "Content-Type": f"multipart/form-data; boundary={boundary}"})
    status, hdrs, resp = _send(req)
    if status not in (200, 201):
        die(f"image upload failed for {path} ({status}): {resp}")
    if isinstance(resp, dict) and resp.get("imageUrl"):
        return resp["imageUrl"]
    loc = hdrs.get("Location") or hdrs.get("location")
    _, _, info = call("GET", urllib.parse.urlparse(loc).path, base=APIM)
    return info["imageUrl"]


def cmd_upload(paths):
    for p in paths:
        print(upload_image(p))


def cmd_post(listing_path, draft=False):
    with open(listing_path) as f:
        L = json.load(f)
    base_dir = os.path.dirname(os.path.abspath(listing_path))
    sku = L["sku"]

    urls = L.get("image_urls") or []
    if not urls:
        for p in L.get("photos", []):
            p = p if os.path.isabs(p) else os.path.join(base_dir, p)
            urls.append(upload_image(p))
            print(f"uploaded {os.path.basename(p)}")
        L["image_urls"] = urls
        with open(listing_path, "w") as f:
            json.dump(L, f, indent=2)
    if not urls:
        die("listing has no photos")

    item = {
        "availability": {"shipToLocationAvailability": {"quantity": L.get("quantity", 1)}},
        "condition": L["condition"],
        "product": {"title": L["title"][:80], "description": L["description_html"],
                    "aspects": L.get("aspects", {}), "imageUrls": urls[:24]},
    }
    if L.get("condition_description"):
        item["conditionDescription"] = L["condition_description"][:1000]
    if L.get("package"):
        item["packageWeightAndSize"] = L["package"]
    for k in ("brand", "mpn", "upc"):
        if L.get(k):
            item["product"][k] = L[k] if k != "upc" else [L[k]]
    call("PUT", f"/sell/inventory/v1/inventory_item/{urllib.parse.quote(sku)}", item)
    print(f"inventory item {sku} saved")

    pol = L["policies"]
    offer = {
        "sku": sku, "marketplaceId": MARKETPLACE, "categoryId": str(L["category_id"]),
        "availableQuantity": L.get("quantity", 1),
        "merchantLocationKey": L.get("merchant_location_key", LOCATION_KEY),
        "listingDescription": L["description_html"],
        "listingPolicies": {"fulfillmentPolicyId": pol["fulfillment"],
                            "returnPolicyId": pol["return"],
                            "paymentPolicyId": pol["payment"]},
    }
    if L["format"] == "AUCTION":
        offer["format"] = "AUCTION"
        offer["listingDuration"] = L.get("duration", "DAYS_7")
        ps = {"auctionStartPrice": money(L["start_price"])}
        if L.get("reserve_price"):
            ps["auctionReservePrice"] = money(L["reserve_price"])
        if L.get("buy_it_now_price"):
            ps["price"] = money(L["buy_it_now_price"])
        offer["pricingSummary"] = ps
    else:
        offer["format"] = "FIXED_PRICE"
        offer["listingDuration"] = "GTC"
        offer["pricingSummary"] = {"price": money(L["price"])}
        if L.get("best_offer", True):
            bo = {"bestOfferType": "BEST_OFFER"}
            if L.get("auto_decline_below"):
                bo["autoDeclinePrice"] = money(L["auto_decline_below"])
            if L.get("auto_accept_at"):
                bo["autoAcceptPrice"] = money(L["auto_accept_at"])
            offer["listingPolicies"]["bestOfferTerms"] = bo

    offer_id = L.get("offer_id")
    if offer_id:
        call("PUT", f"/sell/inventory/v1/offer/{offer_id}", offer)
    else:
        _, _, r = call("POST", "/sell/inventory/v1/offer", offer)
        offer_id = r["offerId"]
        L["offer_id"] = offer_id
        with open(listing_path, "w") as f:
            json.dump(L, f, indent=2)
    print(f"offer {offer_id} saved")

    if draft:
        print("Left as unpublished draft (not live).")
        return
    _, _, r = call("POST", f"/sell/inventory/v1/offer/{offer_id}/publish")
    lid = r["listingId"]
    url = f"https://www.{'sandbox.' if ENV == 'sandbox' else ''}ebay.com/itm/{lid}"
    L["listing_id"], L["listing_url"] = lid, url
    with open(listing_path, "w") as f:
        json.dump(L, f, indent=2)
    print(f"LIVE: {url}")


def money(v):
    return {"value": f"{float(v):.2f}", "currency": "USD"}


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        print(__doc__)
        return
    cmd, args = argv[1], argv[2:]
    if cmd == "check":
        cmd_check()
    elif cmd == "setup":
        cmd_setup()
    elif cmd == "categories" and args:
        cmd_categories(" ".join(args))
    elif cmd == "aspects" and args:
        cmd_aspects(args[0])
    elif cmd == "upload-image" and args:
        cmd_upload(args)
    elif cmd == "post" and args:
        cmd_post(args[0], draft="--draft" in args)
    else:
        print(__doc__)
        sys.exit(2)


if __name__ == "__main__":
    main(sys.argv)
