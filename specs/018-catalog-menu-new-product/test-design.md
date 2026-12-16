# Test Design: Catalog Menu, New Product Button and Zero-Price Hiding

Spec: `spec.md` · Design: `design.md` · Contracts: `contracts/catalog-menu-ui.md`

## 1. Strategy

Automated tests cover **business logic only**: who may see and use what given their permissions, that the New path
yields a normal standard product, that prices and cost data are not altered, and regression of feature 012. Whether a
menu entry, button, attribute or view node exists, how it looks and how the browser behaves are checked in the
quickstart walkthrough, not by TCs.

| Area | Framework / gate | Levels | Coverage target | Location & naming |
|------|------------------|--------|-----------------|-------------------|
| backend | Odoo `TransactionCase`, `@tagged('post_install', '-at_install')`; gate `cd odoo && ../.venv/bin/python3 odoo-bin --addons-path=addons,../muk_web_theme,../serichai-odoo -d serichai-test-012 -u serichai_product_catalog --test-enable --test-tags /serichai_product_catalog --stop-after-init` | integration (real users, real ACL, real ORM) | Every behavioural FR (003, 004, 005, 007, 008, 010) and P1 scenario; positive and negative per role | `serichai_product_catalog/tests/test_catalog_<concern>.py`, methods `test_<behaviour>` with `# TC-nnn` |
| frontend | none | none | N/A: no `static/` change, no JavaScript | none |

## 2. Layers

| Area | Layer | Source files | Level | Fakes | Test file pattern | Follow |
|------|-------|--------------|-------|-------|-------------------|--------|
| backend | Access (menu visibility, create/write refusal, no new permission) | `views/product_template_views.xml` (menus), core ACL | integration | none; real DB and users | `tests/test_catalog_access.py` | `tests/test_product_catalog.py` (users in `setUpClass`) |
| backend | New-product path and price data | action `product_catalog_action_new_product`, `product.template` | integration | none | `tests/test_catalog_new_product.py` | `tests/test_product_catalog.py` |
| backend | Regression of 012 | existing catalog views/menu | integration | none | `tests/test_product_catalog.py` (edited) | existing |

## 3. Coverage matrix

| Spec item | Priority | TC-IDs | Layer | Area |
|-----------|----------|--------|-------|------|
| US1.AS1, FR-001 (who sees Products) | P1 | TC-001, TC-002 | Access | backend |
| US1.AS3, EC-1, FR-003 | P1 | TC-003, TC-004 | Access | backend |
| FR-010 (no new permission) | P1 | TC-005 | Access | backend |
| US2.AS2, FR-005 | P2 | TC-010 | New-product path and price data | backend |
| US2.AS4, EC-4, FR-004, SC-003 | P2 | TC-011 | New-product path and price data | backend |
| US2.AS1, FR-004 | P2 | TC-012 | New-product path and price data | backend |
| US3.AS4, US3.AS5, FR-007, FR-008 | P2 | TC-020 | New-product path and price data | backend |
| FR-010 (cost, margin unchanged) | P1 | TC-021 | New-product path and price data | backend |
| Regression of 012 | P1 | TC-030, TC-031 | Regression | backend |
| US1.AS2, FR-002, SC-004 | P1 | none (walkthrough step 3) | n/a | backend |
| US2.AS3, SC-002 | P2 | none (walkthrough step 5) | n/a | backend |
| US3.AS1-AS3, EC-2, EC-3, FR-006, FR-009, SC-001 | P2 | none (walkthrough step 6) | n/a | backend |

## 4. Test cases

### 4.1 backend

#### 4.1.1 Access

##### `serichai_product_catalog/tests/test_catalog_access.py` — tests menu groups and core ACL — US1

| TC | Spec | Scenario | Given | When | Then | Priority |
|----|------|----------|-------|------|------|----------|
| TC-001 | US1.AS1, FR-003 | Every internal user can reach Products | users: plain internal, purchase user, product manager | `_visible_menu_ids()` as each | the Products menu id is visible to all three | Must |
| TC-002 | FR-003 | Non-employees cannot | a portal user | `_visible_menu_ids()` | neither the Catalog parent nor Products is visible | Must |
| TC-003 | US1.AS3, EC-1 | Plain user can read, not change, in Products | plain internal user; the Products action's `res_model`, `domain` and `context` | search with the action's domain; then `create`, `write` on an existing product, `unlink` | search returns existing products; each write call raises `AccessError`; no product created or changed | Must |
| TC-004 | US1.AS3, EC-1 | Catalog still works for the plain user | plain internal user | search the Catalog action domain | returns the Catalog product; no AccessError | Must |
| TC-005 | FR-010 | No new permission | installed module | list `ir.model.data` of this module for `res.groups`, `ir.model.access`, `ir.rule` | no such records | Must |

#### 4.1.2 New-product path and price data

##### `serichai_product_catalog/tests/test_catalog_new_product.py` — tests the New path and price data — US2, US3

| TC | Spec | Scenario | Given | When | Then | Priority |
|----|------|----------|-------|------|------|----------|
| TC-010 | US2.AS2, FR-005 | New yields a normal standard product | product manager; the New action's `res_model` and `context` | create a product named "New Std" with the action context | product is active, type `consu`, and is found by the standard Products action domain (same record the standard screen lists) | Must |
| TC-011 | US2.AS4, EC-4, FR-004, SC-003 | Non-managers cannot create | plain, purchase and (when installed) stock users | `has_access('create')`, then `create({'name': 'x'})` | `False` / `AccessError`; no product "x" stored | Must |
| TC-012 | US2.AS1, FR-004 | Managers can create | product manager | `has_access('create')`, `create`, then `write` the name | allowed; the record is saved with the new name | Must |
| TC-020 | US3.AS4, AS5, FR-007, FR-008 | Prices are not altered | `price_zero` (0.0), `price_25` (25.0) | `web_read` the catalog form spec (`list_price`, `catalog_price_incl_tax`) as plain user | `list_price` 0.0 and 25.0 returned unchanged (the Sales figures still show 0); hiding is display-only | Should |
| TC-021 | FR-010 | Cost, margin, tax-incl. unchanged | `price_zero`; purchase user and plain user | purchase user `web_read` `standard_price`, `catalog_cost_incl_tax`, `catalog_margin`; plain user reads the same cost fields | purchase user: values equal the stored cost, and margin equals the price minus the cost (a zero price gives a negative margin, as today); plain user: `catalog_cost_incl_tax` and `catalog_margin` raise `AccessError` | Must |

#### 4.1.3 Regression

##### `serichai_product_catalog/tests/test_product_catalog.py` — tests feature 012 behaviour

| TC | Spec | Scenario | Given | When | Then | Priority |
|----|------|----------|-------|------|------|----------|
| TC-030 | FR-001, regression | 012 assertions adapted to the child menu | installed module | run `test_action_views_load_for_internal_user` and `test_standard_product_views_untouched` after editing | pass: the Catalog child menu opens `product_catalog_action`; no catalog view modifies a stock view | Must |
| TC-031 | FR-010, regression | Rest of the 012 suite unchanged | installed module | run the whole module test class | all pre-existing tests pass (search, role-specific fields, cost denial, browse-only, performance) | Must |

## 5. Unit test implementation per layer

### 5.1 backend · Access — TC-001, TC-003

Follows: `tests/test_product_catalog.py` (users in `setUpClass`, `CATALOG` constant)

```python
# TC-001 / TC-003: who sees and who can change
from odoo.exceptions import AccessError
from odoo.tests import TransactionCase, tagged

CATALOG = 'serichai_product_catalog'


@tagged('post_install', '-at_install')
class TestCatalogAccess(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        Users = cls.env['res.users'].with_context(no_reset_password=True)
        cls.plain_user = Users.create({
            'name': 'Access Plain', 'login': 'access_plain',
            'group_ids': [(6, 0, [cls.env.ref('base.group_user').id])]})
        cls.product = cls.env['product.template'].create({'name': 'Acc P'})

    def test_internal_user_sees_products_entry(self):  # TC-001
        visible = self.env['ir.ui.menu'].with_user(
            self.plain_user)._visible_menu_ids()
        products = self.env.ref(f'{CATALOG}.product_catalog_menu_products')
        self.assertIn(products.id, visible)

    def test_plain_user_reads_but_cannot_change(self):  # TC-003
        Product = self.env['product.template'].with_user(self.plain_user)
        self.assertIn(self.product, Product.search([]))
        with self.assertRaises(AccessError):
            Product.create({'name': 'Nope'})
        with self.assertRaises(AccessError):
            self.product.with_user(self.plain_user).write({'name': 'X'})
```

**Shape**: real users and ACL, no fakes; assertions on visible ids and `AccessError`; `# TC-nnn` in the method line.

### 5.2 backend · New-product path and price data — TC-010, TC-011

Follows: `tests/test_product_catalog.py` (manager and purchase users)

```python
# TC-010 / TC-011: New creates a standard product, only for managers
def test_new_action_creates_standard_product(self):  # TC-010
    action = self.env.ref(f'{CATALOG}.product_catalog_action_new_product')
    ctx = safe_eval(action.context or '{}')
    product = self.env['product.template'].with_user(
        self.manager_user).with_context(**ctx).create({'name': 'New Std'})
    std = self.env.ref('product.product_template_action')
    domain = safe_eval(std.domain or '[]') + [('id', '=', product.id)]
    self.assertTrue(product.active)
    self.assertEqual(self.env['product.template'].search(domain), product)

def test_non_manager_cannot_create(self):  # TC-011
    for user in (self.plain_user, self.purchase_user):
        Product = self.env['product.template'].with_user(user)
        self.assertFalse(Product.has_access('create'), user.login)
        with self.assertRaises(AccessError):
            Product.create({'name': 'x'})
    self.assertFalse(self.env['product.template'].search([('name', '=', 'x')]))
```

**Shape**: the action record supplies `res_model` and `context`, so the test follows the data the button opens;
`self.plain_user`, `self.purchase_user`, `self.manager_user` are copied from the 012 `setUpClass` (same group sets).

## 6. Test data & mocking

| Data set | Description | Source | Used by |
|----------|-------------|--------|---------|
| users | `plain_user` (internal), `purchase_user` (+`purchase.group_purchase_user`), `manager_user` (+`product.group_product_manager`), `portal_user` | `setUpClass`, `res.users.create` with `group_ids` | TC-001..005, 010..012, 020, 021 |
| products | `price_zero` (0.0, standard_price 5.0), `price_25` (25.0), one existing product | `product.template.create` in `setUpClass` | TC-003, 020, 021 |

| Dependency | Strategy | Layers | Rationale |
|------------|----------|--------|-----------|
| Database, ORM, menus, ACL | real (TransactionCase, rolled back) | all | the feature is permission and data logic; faking it would test nothing |
| Web client rendering | not exercised | all | stock Odoo code; walkthrough only |
| Network, mail | none used | all | n/a |

## 7. Not tested in code

Covered by the quickstart walkthrough instead (visual or wiring checks, not business logic):

| Spec item | Reason | Covered by |
|-----------|--------|------------|
| FR-001 menu shape (two entries, parent action cleared on upgrade) | wiring of menu records | quickstart steps 2, 3 |
| US1.AS2, FR-002, SC-004 (Products identical to the standard screen) | the menu points at the standard action; no logic of ours | quickstart step 3 |
| US2.AS1, US2.AS4, EC-4 (New button shown or hidden, in cards and list) | node presence/render; the permission itself is TC-011/012 | quickstart steps 4, 5 |
| US2.AS3 (stay in the form after save), SC-002 | browser behaviour of the stock form; two-click measure | quickstart step 5 |
| US3.AS1-AS3, FR-006, EC-2 (zero price not displayed) | rendering of view nodes; data unchanged is TC-020 | quickstart step 6 |
| EC-3, FR-009 (alignment) | visual | quickstart step 6 |
| SC-001 (100% hidden) | visual sample check | quickstart step 6 |
| Thai labels | i18n file content | quickstart step 7 |
| Cost visible in standard Products for plain users (research R8) | accepted exposure, standard behaviour | quickstart step 3 |

## 8. Open questions

None.
