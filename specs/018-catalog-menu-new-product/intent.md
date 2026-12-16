# Intent Brief: Catalog Menu, New Product Button and Zero-Price Hiding

**Status**: Confirmed
**Date**: 2026-12-14

## Problem & Value
Staff using the Product Catalog cannot reach the usual product list from the same menu, cannot add a product from the catalog, and see "0" prices on products that simply have no price yet, which looks like an error. Value: one place to browse, add and manage products, and cleaner cards/lists.

## Actors & Roles
| Actor | Can | Cannot |
|---|---|---|
| Any internal employee | Browse the Catalog (cards, list, product page); open the **Products** menu (original product list) | See the New button; gain any permission beyond the standard rules |
| Product manager (can already edit products) | See and use the **New** button in the Catalog | — |

## Scope
- In (must-have):
  - Under the top-level Catalog menu, two entries: **Catalog** (current cards/list) and **Products** (the original product list, unchanged).
  - A **New** button in the Catalog for product managers, opening the original (standard) new-product form.
  - Hide the sales price when it is 0 on the Catalog cards, Catalog list and the header of the Catalog product page.
- Out: changes to the Sales/Purchase tabs; changes to the standard product list or form; new permissions; hiding cost, tax-included price or margin.

## Business Flow
1. User opens Catalog menu → sees two entries: Catalog and Products.
2. Product manager clicks **New** in Catalog → original new-product form opens → saves product.
3. Browsing the Catalog: a product with price 0 shows no price (blank), not "0.00".

## Business Rules
- BR-1: The Products entry shows the original product list exactly as in the standard product screen.
- BR-2: Products entry is visible to all internal employees; what they see or change inside it is decided by the existing standard rules (no new permission).
- BR-3: The New button is visible only to product managers; other users do not see it.
- BR-4: The New button opens the original standard product form.
- BR-5: A product with sales price 0 shows no price on Catalog cards, Catalog list and the Catalog product-page header.
- BR-6: The Sales and Purchase tabs of the product page keep showing prices, including 0.
- BR-7: A product with a price above 0 is displayed as before.

## Information & Outputs
Same product data as today; only visibility of the zero price changes.

## Exceptions & Edge Cases
- Ordinary employee without product-management rights: Products entry still shown; the standard rules limit what they can see or change inside it.
- Price 0 on a product that has no price yet vs. a deliberately free product: both are blank in the Catalog (accepted).
- Empty price area must not break card/list alignment.

## Success Measures
- 100% of zero-price products show no price on cards, list and page header; 0% show "0.00" there.
- A product manager can add a product in two clicks from the Catalog; a non-manager sees no New button.
- Everyone who opens the Products entry sees exactly the standard list.

## Assumptions
- Menu labels: "Catalog" and "Products" (user's words).
- Products entry shown to all internal employees (decided at design review); New limited to product managers.
- After saving a new product, the user stays in the standard form (confirmed).
- "Hide" means blank, not a replacement text; only the sales price is affected.

## Open Questions
None. (Resolved: after saving a product created via New, the user stays in the standard form.)

## Parked Technical Notes
- Addon: serichai_product_catalog; its kanban/list/form currently use `create="0"`.
