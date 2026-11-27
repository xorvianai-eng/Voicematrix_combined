import os, json, urllib.request
import stripe

base = os.environ["INTEGRATION_PROXY_URL"]
job_id = "17c475e6-0d00-417a-9b1d-f991d3976aaa"
key = "sk-emergent-cD7550b4a5c5213Af1"

req = urllib.request.Request(
    base + "/stripe/sandboxes",
    data=json.dumps({"job_id": job_id}).encode(),
    headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
    method="POST",
)
with urllib.request.urlopen(req) as r:
    sandbox = json.load(r)

print("SANDBOX_SECRET=" + sandbox["sandbox_secret_key"])
print("SANDBOX_PUB=" + sandbox["sandbox_publishable_key"])
print("SANDBOX_ACCT=" + sandbox["sandbox_account_id"])
print("WEBHOOK_SECRET=" + sandbox.get("preview_webhook_secret", ""))
print("ONBOARDING_URL=" + sandbox.get("onboarding_url", ""))

stripe.api_key = sandbox["sandbox_secret_key"]
country = stripe.Account.retrieve()["country"]
print("ACCOUNT_COUNTRY=" + country)

CATALOG = [{
    "emergent_product_id": "vm_membership",
    "name": "VoiceMatrix AI Membership",
    "tax_code": "txcd_10000000",
    "prices": [
        {"lookup_key": "membership_30", "amount": 555500, "currency": "inr"},
        {"lookup_key": "membership_60", "amount": 999900, "currency": "inr"},
        {"lookup_key": "membership_90", "amount": 1299900, "currency": "inr"},
    ],
}]

def get_or_create_product(entry):
    for p in stripe.Product.list(active=True).auto_paging_iter():
        if p.to_dict().get("metadata", {}).get("emergent_product_id") == entry["emergent_product_id"]:
            return p
    return stripe.Product.create(name=entry["name"], tax_code=entry.get("tax_code"),
        metadata={"managed_by": "emergent", "emergent_product_id": entry["emergent_product_id"]})

for entry in CATALOG:
    product = get_or_create_product(entry)
    for p in entry["prices"]:
        existing = stripe.Price.list(lookup_keys=[p["lookup_key"]], active=True, limit=1).data
        if existing and (existing[0].unit_amount != p["amount"] or existing[0].currency != p["currency"]):
            stripe.Price.modify(existing[0].id, active=False)
            existing = []
        if not existing:
            stripe.Price.create(product=product.id, unit_amount=p["amount"], currency=p["currency"],
                lookup_key=p["lookup_key"], transfer_lookup_key=True)
            print("CREATED_PRICE=" + p["lookup_key"])
        else:
            print("EXISTS_PRICE=" + p["lookup_key"])
print("CATALOG_DONE")
