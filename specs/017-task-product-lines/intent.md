# Intent Brief: Task Product Lines

**Status**: Confirmed
**Date**: 2026-12-13

## Problem & Value
A task (project.task) represents a contract, but there is no place on it to record which products the contract covers and how many of each. Staff must look elsewhere or ask colleagues. A "Product" tab on the task lists the contract's products with quantity and unit, and each product opens its catalog page in one click.

## Actors & Roles
| Actor | Can | Cannot |
|---|---|---|
| Internal users | Add, change and remove product lines; open a product | n/a |
| Portal users | n/a | Access product lines |
| Any internal user opening a product | See the Catalog page | See cost/supplier data (per Catalog rules) |

## Scope
- **Must-have**: "Product" tab on the task; lines with product, quantity, unit; click a line to open that product's Catalog page; add/edit/remove lines.
- **Out**: creating MOs from these lines (existing "Finish Goods" stays unchanged and separate); prices, cost, totals; Contract MO report and emails; new permission groups.

## Business Flow
1. User opens a task, goes to the Product tab.
2. Adds a line: picks a product, enters quantity (unit shown).
3. Saves; the lines remain on the task.
4. Anyone viewing the task clicks a line and lands on that product's Catalog page; the browser Back returns to the task.

## Business Rules
- BR-1: Each line shows product name, quantity and unit of measure; nothing else.
- BR-2: Quantity may be 0 or more, decimals allowed; negative is not allowed. A new line starts at 1.
- BR-3: Only goods products that are not archived can be chosen.
- BR-4: Clicking a line opens that product's Catalog page (feature 012).
- BR-5: Plain model access only: internal users may add/edit/remove lines (not tied to the task's permissions, out of scope); portal none.
- BR-6: The list is separate from "Finish Goods" and never creates or changes MOs.
- BR-7: No rule limits the same product appearing on several lines.

## Information & Outputs
Per line: product name, quantity, unit. Shown only on the task page.

## Exceptions & Edge Cases
- Product later archived: existing line stays visible.
- User cannot open the Catalog page: show a clear message, not a blank page.
- Task with no lines: tab shows an empty list ready for adding.

## Success Measures
- A user adds a product line and sees it on the task in under 30 seconds.
- Clicking a line reaches the product's Catalog page in one click.
- Portal users cannot access lines.

## Assumptions
- Unit is the product's own unit of measure, shown with the quantity (not typed per line).
- Rules not changed by the user (Q1, Q5, Q6, Q7, default quantity 1) follow the recommendations.

## Open Questions
- Resolved: unit is always the product's own unit of measure.

## Parked Technical Notes
- Reuse the Catalog form (012) as the click target; the existing Finish Goods field is a different many2many.
