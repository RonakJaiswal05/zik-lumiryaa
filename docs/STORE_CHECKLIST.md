# What the store needs before it sells

Checked on 23 December 2026, on the store itself (Shopify's admin data) and on the Lumiryaa theme, page by page.

- **Now**: done, partly or missing.
- **Who**: *We* can build it. *Client* must give a fact or a decision. *Owner* must do it in Shopify's admin, because it needs a login, a bank account, a payment or a publish.
- Items marked "could not see" are not visible to our access. Nobody should assume they are done.
- Legal points say which rule they come from. They are a list for the client's lawyer and accountant to confirm, not legal advice.

## The five that matter most

| # | Item | Why it comes first |
|---|---|---|
| 1 | Prices: done on 24 December | The client confirmed ₹499, ₹1,299, ₹799 and ₹1,599, the same as the printed MRPs, and they are set in the store. The price of the set (₹3,649) still has to be confirmed. |
| 2 | Delivery is charged at ₹379 | The site promises ₹79, and free from ₹999. Every customer would see a different price at checkout. |
| 3 | Payments and cash on delivery | We could not see any payment method set up. Without one, nobody can buy. |
| 4 | Legal details are missing and the policies still say "Draft" | No grievance officer, GSTIN, CIN or maker's address is on the site. |
| 5 | The shop is called "My Store" and has no domain | That name shows in browser tabs, Google, emails and at checkout. |

## Money and selling

| Item | Now | What is needed | Who |
|---|---|---|---|
| Prices equal to or below the printed MRP | Done | Cleanser 499, serum 1,299, moisturiser with sunscreen 799, night cream 1,599, from the client on 24 December (`node setup/set_prices.mjs`). | |
| Price of the set | Partly | It is 3,649; the four bought one by one now come to 4,196. The client has not said whether 3,649 stays. The old crossed-out figure (3,896) was removed on 24 December. | Client |
| GST included in prices | Done | Switched on in the store. The pages say so. | |
| GST rate and HSN code for each product | Missing | The accountant gives both. They are needed for tax at checkout and for invoices. | Client, then Owner |
| UPI, cards, net banking, wallets | Could not see | Connect an Indian payment provider, finish its identity checks, place a test order. This can take days, so start now. | Owner |
| Cash on delivery | Could not see | Switch it on as a manual payment. Decide the highest order value, and the pin codes if limited. | Client decides, Owner |
| Tax invoice | Missing | Shopify's order email is not a GST invoice. It needs an invoice app, the GSTIN and an invoice number series. | Client gives GSTIN, Owner |
| Checkout tested from start to finish | Missing | One real order by UPI, one by card, one by cash on delivery. Then cancel and refund them. | Owner, with us |
| Checkout logo and colours | Could not see | Add the logo, maroon and ivory. Ask for a phone number, which couriers need. | Owner |
| Gift cards | Partly | The page exists in the theme. Nothing is on sale. Not needed for launch. | Client decides |

## Products

| Item | Now | What is needed | Who |
|---|---|---|---|
| Timed reveal | Done | None of the five products shows in the online store today. | |
| SKU and barcode | Missing | A stock code for each product, and its barcode number if barcodes were bought. | Client |
| Weight | Missing | Every product weighs 0 kg in the store. Couriers charge by weight. | Client gives packed weight |
| Stock count | Missing | Stock is not tracked, so the store would keep selling after the last unit. Give opening stock, then switch tracking on. | Client, then Owner |
| Maker's name and address on each product page | Missing | Legal Metrology rule 6(10). Pack artwork names one maker for three products. Our papers name another for the night cream. Confirm all four. | Client |
| Net quantity and common name | Partly | Size is shown. Check that "face wash", "face serum" and so on are written out on each product page. | We |
| Best before | Partly | The packs say 24 months from manufacture. Show it on each product page once confirmed. | Client confirms |
| Country of origin | Missing | Blank in the store. Rule 6(10) asks for it on imported goods. Filling it in avoids questions. | Client confirms |
| Red or green dot on the pack | Could not see | Legal Metrology rule 6(8) asks for a dot on cosmetics: red or brown for non-vegetarian origin, green for vegetarian. The night cream has PDRN, so ask where it comes from. | Client |
| Claims in the product data | Partly | Some stored text still has words we may not use, and SPF claims waiting for a report. | We, on the product page job |
| Night cream instructions | Partly | The product data says alternate nights. The brief says two or three nights a week. Pick one for the pack and the site. | Client |
| Test reports (SPF, skin tolerance) | Missing | The place is built and stays hidden. It appears when the first report is added in Content, Metaobjects, Test report. | Client |

## Delivery and returns

| Item | Now | What is needed | Who |
|---|---|---|---|
| Delivery charges | Missing | Replace the single ₹379 rate with ₹79, free from ₹999, and express at ₹149 if it is real. The rate's name also shows in Hindi, so rename it "Standard". | Client confirms, Owner |
| Pin code check | Missing | The shipping policy tells people to check their pin code on the product page. No such check exists. Build it with the courier's list, or take the sentence out. | Client chooses, then we |
| Delivery times | Partly | The policy says 3 to 6 working days in metros, 5 to 8 elsewhere. The courier must agree. | Client |
| Courier account and tracking | Missing | Choose a courier. Send us its tracking page address, and the order form on Track your order appears by itself. | Client, then we |
| Tracking by WhatsApp | Could not see | Several pages promise it. It needs a WhatsApp app or the courier's own messages. If there will be none, tell us and we remove the promise. | Client, Owner |
| Returns | Partly | 7 days, unopened. Damaged or wrong items are replaced if reported within 48 hours. The client must confirm these terms. | Client |
| Refund time | Partly | The policy says 5 to 7 working days. Confirm. | Client |
| Returns from the customer's account | Could not see | Shopify can take return requests in the account. Optional. | Owner |

## Legal

| Item | Now | What is needed | Who |
|---|---|---|---|
| Company name, address, email, phone | Done | On the contact page and in the footer. | |
| Grievance officer | Missing | E-Commerce Rules 2020, rule 4: name, designation and contact. The privacy policy says "to be confirmed". The contact page has a place for it, hidden until filled. | Client |
| Complaint handling | Partly | Same rule: acknowledge within 48 hours, settle within one month. Rule 7 asks for a ticket number. Someone must own this. | Client |
| Nodal person | Missing | The 2021 change to rule 4 asks certain companies to name a person resident in India. Ask the lawyer whether it applies. | Client |
| GSTIN and CIN | Missing | Terms say "to be added". Both have a place on the contact page. | Client |
| Policies approved | Partly | Refund, shipping, terms, privacy, cookies and disclaimer are written. The visible line "Draft prepared for Lumiryaa" must go after the lawyer agrees. | Client, then we |
| Policies at checkout | Partly | Shopify's own copies are drafts too, and its privacy policy says "My Store". Contact information is empty. | Owner |
| Policies that name a product too early | Partly | Terms and the disclaimer name the night cream. Reword before 1 January, or open those pages after 8 January. | We |
| Data protection (DPDP Rules 2025) | Partly | Notified in November 2025 and phased in over eighteen months. It needs a clear consent notice, a contact for data requests, an answer within 90 days and a breach plan. | Client's lawyer, then we |
| Consent boxes never ticked in advance | Done | Rule 4(9). Our forms have none ticked. | |
| Cookie choice | Done | The banner offers equal choices. Check the setting in Customer privacy too. | Owner checks |
| No dark patterns | Done | 2023 guidelines. The new pages have no countdowns, false scarcity or items added to the bag. | |
| Cosmetics licence and label check | Could not see | Cosmetics Rules 2020: licensed maker, full label. The client keeps the papers. | Client |

## Pages

| Item | Now | What is needed | Who |
|---|---|---|---|
| Shop | Done | Works with no products, one, four, and the set. | |
| Bag | Done | Delivery, returns and payment facts, plus a useful empty bag. | |
| Search, page not found | Done | Both lead somewhere when nothing is found. | |
| Contact, help, track your order | Done | The draft notes are gone. | |
| Policies and plain pages | Done | New look. The words are as before. | |
| Ritual guide | Partly | Built. The page is hidden in the store. | Owner makes it visible |
| Our promise | Partly | Built, hidden. | Owner makes it visible |
| Reviews | Partly | Built, hidden. Says honestly that there are none yet. The form opens with the first product. | Owner makes it visible |
| Waitlist | Partly | Built, hidden. Make this one visible first: the others link to it. | Owner makes it visible |
| Links to the new pages in the footer and menus | Missing | Add ritual guide, promise, reviews and waitlist. Take Ingredients off the menu, as asked. | We |
| About us, Our story, Founders, Journal | Partly | Other people are working on these now. | We |
| Account | Done | Shopify's own, with a one-time code by email. | |
| Password page | Done | In the theme. | |

## Reviews and trust

| Item | Now | What is needed | Who |
|---|---|---|---|
| A place to keep reviews | Done | Content, Metaobjects, Product review. It is empty, as it should be. | |
| Asking for reviews | Missing | An email some weeks after delivery. No reward for a good review: rule 7(2) bans false reviews. | Owner, we write it |
| Someone to approve reviews | Missing | Reviews arrive by email and are added by hand. Name one person. | Client |
| IS 19000 on online reviews | Not required, as far as we found | A good standard to follow. | |

## Emails and messages

| Item | Now | What is needed | Who |
|---|---|---|---|
| Store email at the brand's own domain | Missing | The store sends from a Gmail address. Connect care@lumiryaa.com and verify the domain, or mail may land in spam. | Owner |
| Order, shipping and refund emails | Could not see | Add the logo and the brand's words. Send a test of each. | Owner, we write them |
| Waitlist letters | Partly | People who join are saved with the tag "waitlist". The launch letters still need writing and sending. | We write, Owner sends |
| Abandoned bag email | Could not see | One polite reminder, only to people who agreed. | Owner |
| WhatsApp button | Done | On contact, help, tracking and the bag. | |

## Being found, and measuring

| Item | Now | What is needed | Who |
|---|---|---|---|
| Shop name | Missing | Change "My Store" to "Lumiryaa" in Settings. | Owner |
| Domain | Missing | Connect the brand's domain. Everything still runs on the myshopify address. | Owner |
| Titles and descriptions | Partly | The four new pages have them. The older pages have no title of their own. | We |
| Shop page description | Partly | It names SPF 50 and the night cream, before the reveal. Reword. | We |
| Structured data | Done | Company, products, articles, FAQ and breadcrumbs. Ratings only when reviews exist. | |
| Sitemap and robots file | Done | Shopify makes both. | |
| Small icon in the browser tab | Done | In the theme. | |
| Google Search Console | Could not see | Add the domain once connected and send the sitemap. | Owner |
| Analytics and ad pixels | Could not see | Nothing is in the theme. Install through Shopify's channels, so the cookie choice is respected. | Owner |
| Google Merchant Center | Could not see | Needs barcodes, prices and policies first. | Owner |

## Safety and running

| Item | Now | What is needed | Who |
|---|---|---|---|
| Sold-out state | Done | The button changes to "Sold out". | |
| Staff access | Could not see | One login per person, with two-step sign-in. | Owner |
| Leftover pieces | Partly | An empty "frontpage" collection, and an empty "News" blog. Delete when convenient. | Owner |

## Where the legal points come from

- Consumer Protection (E-Commerce) Rules 2020: [text](https://www.legitquest.com/act/consumer-protection-e-commerce-rules-2020/91C8), [reply in Parliament](https://eparlib.nic.in/bitstream/123456789/1468044/1/AU2383.pdf), [2021 change](https://www.scconline.com/blog/post/2021/05/18/consumer-protection-e-commerce-amendment-rules-2021-comes-into-force). We could not open the government's own copy, so this is a published reprint.
- Legal Metrology (Packaged Commodities) Rules 2011: [text up to 13 February 2026](https://www.khaitanco.com/sites/default/files/2026-03/Legal%20Metrology%20%28Packaged%20Commodities%29%20Rules%202011.pdf), put together by a law firm.
- Cosmetics Rules 2020: [text](https://cdsco.gov.in/opencms/resources/UploadCDSCOWeb/2022/cos_rules/Cosmetics%20Rules%202020.pdf). A change dated 29 July 2025 (GSR 513(E)) exists. We have not read it.
- Digital Personal Data Protection Rules 2025: [text](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2025/nov/doc20251117695301.pdf).
- Dark patterns guidelines 2023: [notice](https://pib.gov.in/PressReleasePage.aspx?PRID=1983994).
- Online reviews, IS 19000:2022: [notice](https://pib.gov.in/PressReleasePage.aspx?PRID=1882828).
