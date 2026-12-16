# Intent Brief: Merge Task Product Lines into Product Catalog

**Status**: Confirmed
**Date**: 2026-12-16

## Problem & Value
The "Products" tab on tasks (feature 017) lives in its own very small module, separate from the Product Catalog it opens. Keeping one tiny module for it adds maintenance and install overhead. Merging it into the Product Catalog module keeps everything about products in one place and reduces the number of modules to maintain.

## Actors & Roles
| Actor | Can | Cannot |
|---|---|---|
| Internal users | Use the Products tab on tasks exactly as today | n/a |
| Portal users | n/a | Access product lines (unchanged) |
| Administrator | Install or upgrade the system; old module is absent | n/a |

## Scope
- **Must-have**: Everything else in the system behaves exactly as before; Product-lines feature moves into the Product Catalog module; the old module is removed completely (code and installation); spec 017 is kept as history and the new spec points back to it; project documentation (CLAUDE.md) is updated.
- **Out**: Any change to the behavior, labels or permissions of the Products tab; any change to any other part of the system.

## Business Flow
1. Administrator installs or upgrades the system.
2. The Product Catalog module now provides the Products tab; the old module is gone.
3. Users open a task and find the Products tab with the same behavior, labels, quantities and units as before.
4. Everything else in the system works as before.

## Business Rules
- BR-1: The Products tab behaves exactly as specified in feature 017 (rules BR-1 to BR-7 there), including permissions and on-screen labels.
- BR-2: The Product Catalog module requires the Project app; it does not require Manufacturing.
- BR-3: After the merge the old module no longer exists in the code and is not installed; no stub is kept.
- BR-4: The Catalog may now hold the product-lines model, the task-form tab and its access rights; project documentation reflects this.
- BR-5: Apart from the Products tab moving modules, all existing behavior of the system is unchanged.
- BR-6: Spec 017 remains as the record of the original feature; spec 019 refers back to it.

## Information & Outputs
No new user-facing information. Output is the same Products tab, now provided by the Catalog module, plus updated documentation.

## Exceptions & Edge Cases
- Database where the old module was never installed (production): the Catalog provides the Products tab.
- Fresh database: installing the Catalog module alone provides the Products tab.
- Database where Project is not installed: Project gets installed as a requirement of the Catalog.

## Success Measures
- A user sees no difference in the Products tab before and after the merge.
- The number of custom modules drops by one.
- No other behavior differs before and after.
- The existing Products tab checks (from feature 017) carry over unchanged and pass after the merge; no new checks are created.

## Assumptions
- Target module is the Product Catalog (user's choice), accepting that it now depends on Project.
- No optional/conditional loading: Catalog simply requires Project.
- No other module is changed by this feature.
- This feature creates no new checks; the existing Products tab checks are reused unchanged.
- The old module was never installed or used in production: no product-line data to carry over, no upgrade path to protect. Development databases that have it are reset or have it uninstalled as a routine step, not a feature requirement.

## Open Questions
None.

## Parked Technical Notes
- Old module name: serichai_project_product; target: serichai_product_catalog (currently depends on product, account, purchase; adds project).
