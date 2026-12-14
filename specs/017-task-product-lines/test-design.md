# Test Design: Task Product Lines

Spec: `spec.md` · Design: `design.md` · Contracts: `contracts/*.md`

## 1. Strategy

| Area | Framework / gate | Levels | Coverage target | Location & naming |
|------|------------------|--------|-----------------|-------------------|
| backend | Odoo `TransactionCase` (`@tagged('post_install', '-at_install')`); gate `cd odoo && ../.venv/bin/python3 odoo-bin --addons-path=addons,../muk_web_theme,../serichai-odoo -d serichai-test-012 -u serichai_project_product --test-enable --test-tags /serichai_project_product --stop-after-init` (`-i` first run) | unit (model), integration (ACL, action, view via `Form`) | 100% of new Python lines in `models/`; 100% of spec items mapped (matrix §3); every P1 scenario, behavioural FR and contract error has a TC | `serichai_project_product/tests/test_product_line_<layer>.py`, methods `test_tc_0NN_<slug>` |
| frontend | none | none | not applicable: no files under `static/` | none |

Negative security test is mandatory (constitution IV): TC-021 (portal refused). Security is the plain model ACL only: lines do NOT follow the task's permissions (explicitly out of scope, spec Assumptions).

## 2. Layers

| Area | Layer | Source files | Level | Fakes | Test file pattern | Follow |
|------|-------|--------------|-------|-------|-------------------|--------|
| backend | model (data rules) | `models/project_task_product_line.py` | unit | nothing (real DB, rollback) | `tests/test_product_line_model.py` | `serichai_project_mo/tests/test_create_mo_from_task.py` |
| backend | security (model ACL) | `security/ir.model.access.csv` | integration | users are real; "viewer" = internal user (`base.group_user` only); portal user | `tests/test_product_line_security.py` | `serichai_project_access/tests/test_access_enforcement.py` |
| backend | action (Catalog open) | `action_open_catalog` | integration | blocked product = test `ir.rule` on `product.template` | `tests/test_product_line_open.py` | `serichai_product_catalog/tests/test_product_catalog.py` |
| backend | view (task form) | `views/project_task_views.xml` | integration | `Form` / `get_view`; no browser | `tests/test_product_line_view.py` | `serichai_product_catalog/tests/test_product_catalog.py` |
| frontend | none | n/a | n/a | n/a | n/a | n/a |

## 3. Coverage matrix

| Spec item | Priority | TC-IDs | Layer | Area |
|-----------|----------|--------|-------|------|
| US1.AS1 | P1 | TC-001, TC-040 | model, view | backend |
| US1.AS2 | P1 | TC-002, TC-042 | model, view | backend |
| US1.AS3 | P1 | TC-003, TC-004, TC-015 | model | backend |
| US1.AS4 | P1 | TC-005, TC-017 | model | backend |
| US1.AS5 | P1 | TC-006 | model | backend |
| US2.AS1 | P2 | TC-030, TC-041 | action, view | backend |
| US2.AS2 | P2 | none (Not tested in code, §7) | | |
| US3.AS1 | P2 | TC-020, TC-021 | security | backend |
| US3.AS2 | P2 | TC-031 | action | backend |
| EC-1 | P2 | TC-011, TC-034 | model, action | backend |
| EC-2 | P2 | TC-032 | action | backend |
| EC-3 | P2 | TC-007 | model | backend |
| EC-4 | P2 | TC-008 | model | backend |
| EC-5 | P2 | TC-001, TC-040 | model, view | backend |
| FR-001 | P1 | TC-040 | view | backend |
| FR-002 | P1 | TC-041, TC-002 | view, model | backend |
| FR-003 | P1 | TC-012, TC-002 | model | backend |
| FR-004 | P1 | TC-002, TC-005, TC-007, TC-008 | model | backend |
| FR-005 | P1 | TC-009, TC-010, TC-016, TC-043 | model, view | backend |
| FR-006 | P1 | TC-020, TC-021 | security | backend |
| FR-007 | P1 | TC-003, TC-015 | model | backend |
| FR-008 | P1 | TC-006 | model | backend |
| FR-009 | P2 | TC-030, TC-041 | action, view | backend |
| FR-010 | P2 | TC-031 | action | backend |
| FR-011 | P2 | TC-011 | model | backend |
| FR-012 | P2 | TC-032 | action | backend |
| FR-013 | P1 | TC-013 | model | backend |
| NFR-001 | P2 | TC-033, TC-035 | action | backend |
| SC-001 | | none (§7) | | |
| SC-002 | | TC-041 (button present) + walkthrough | view | backend |
| SC-004 | P1 | TC-015 | model | backend |
| task-product-line-api#negative_qty | | TC-005, TC-017 | model | backend |
| task-product-line-api#not_goods | | TC-009, TC-010, TC-016 | model | backend |
| task-product-line-api#no_access (portal) | | TC-021 | security | backend |
| task-product-line-api#uom_readonly | | TC-012 | model | backend |
| catalog-open-action-api#open_no_access | | TC-032 | action | backend |
| task-product-tab-api (page, columns, button) | | TC-040, TC-041 | view | backend |
| Entity: task delete cascades | | TC-014 | model | backend |

## 4. Test cases

> **Consolidation (after review):** all tests now live in one file, `tests/test_product_line.py` (fixture class `ProductLineCommon` inside it; the per-area file names and `tests/common.py` mentioned below are historical). the 29 TC scenarios below are kept as the requirement list, but the code groups them into 11 tests to avoid redundancy. Each test's docstring lists the TC-IDs it covers. Model: `test_defaults_and_unit` (001,002,012), `test_quantity_rules` (005,007,008,017), `test_product_rules` (009,010,011,016), `test_lines_lifecycle` (003,004,006,014,015). Open: `test_opens_catalog` (030,031,034), `test_no_catalog_access` (032), `test_no_cost_exposed` (033,035). View: `test_tab_layout` (040,041,043), `test_form_row_defaults` (042). Security: TC-020, TC-021. TC-013 (independent of Finish Goods) was dropped: no code path links them.


### 4.1 backend

#### 4.1.1 model

##### `serichai_project_product/tests/test_product_line_model.py` — tests `models/project_task_product_line.py` — US1

| TC | Spec | Scenario | Given | When | Then | Priority |
|----|------|----------|-------|------|------|----------|
| TC-001 | US1.AS1, EC-5 | Task without lines | A new task | Read `product_line_ids` | Empty recordset | Must |
| TC-002 | US1.AS2, FR-002, FR-003, FR-004 | Add line with defaults | A task, a goods product with unit Dozens | Create a line with `task_id`, `product_id` only | `quantity == 1.0`, `product_uom_id == product.uom_id` | Must |
| TC-003 | US1.AS3, FR-007 | Change quantity | A saved line qty 1 | Write `quantity = 5`, invalidate cache, re-read | Line qty 5 on the task | Must |
| TC-004 | US1.AS3 | Remove line | A saved line | `unlink()` | Task has no lines | Must |
| TC-005 | US1.AS4, FR-004, #negative_qty | Negative on create | A task and product | Create with `quantity=-1` | `IntegrityError`, no line stored | Must |
| TC-006 | US1.AS5, FR-008 | Same product twice | A line for product P | Create a second line for P on the same task | Both lines exist (2 lines, same product) | Must |
| TC-007 | EC-3, FR-004 | Quantity 0 | A task and product | Create with `quantity=0` | Line stored with 0.0 | Should |
| TC-008 | EC-4, FR-004 | Decimal quantity | A task and product | Create with `quantity=2.5` | Stored 2.5 | Should |
| TC-009 | FR-005, #not_goods | Service refused | A service product | Create a line with it | `ValidationError` naming the product | Must |
| TC-010 | FR-005, #not_goods | Archived refused | An archived goods product | Create a line with it | `ValidationError` | Must |
| TC-011 | EC-1, FR-011 | Archived later | A saved line | Archive its product, re-read | Line still on the task with the same `product_id` | Must |
| TC-012 | FR-003, #uom_readonly | Unit follows product | A line | Change the product's `uom_id`; try writing `product_uom_id` | Line unit equals the new product unit; the write is ignored | Should |
| TC-013 | FR-013 | Independent of Finish Goods | A task | Create lines | No MOs, `finish_goods_ids` unchanged (checked only if the field exists) | Must |
| TC-014 | Entity | Task delete | A task with 2 lines | Delete the task | Both lines gone | Should |
| TC-015 | SC-004, US1.AS3 | Lines survive reload | A task with 3 lines | `invalidate_all()`, re-read | 3 of 3 lines | Must |
| TC-016 | FR-005, #not_goods | Service via write | A line with goods | Write `product_id` to a service | `ValidationError` | Must |
| TC-017 | US1.AS4, #negative_qty | Negative on write | A saved line | Write `quantity=-0.5` | `IntegrityError`, old value kept | Must |

#### 4.1.2 security

##### `serichai_project_product/tests/test_product_line_security.py` — tests `security/ir.model.access.csv` — US3

Security is the plain model ACL: `base.group_user` full CRUD, portal none. Lines do not follow the task's permissions (out of scope, spec Assumptions).

| TC | Spec | Scenario | Given | When | Then | Priority |
|----|------|----------|-------|------|------|----------|
| TC-020 | FR-006, US3.AS1 | Internal user full CRUD | An internal user (`base.group_user` only) | Create, read, write, unlink a line as that user | All succeed | Must |
| TC-021 | FR-006, US3.AS1, #no_access | Portal refused | A portal user | `create` and `read` a line | `AccessError` both times | Must |

#### 4.1.3 action

##### `serichai_project_product/tests/test_product_line_open.py` — tests `action_open_catalog` — US2, US3, NFR-001

| TC | Spec | Scenario | Given | When | Then | Priority |
|----|------|----------|-------|------|------|----------|
| TC-030 | US2.AS1, FR-009 | Opens Catalog | A line of product P | `action_open_catalog()` | act_window on `product.template`, `res_id == P.product_tmpl_id`, view id = `product_catalog_view_form` | Must |
| TC-031 | US3.AS2, FR-010 | Internal user opens | An internal user without project rights | Same call as the viewer | Same action returned | Must |
| TC-032 | EC-2, FR-012, #open_no_access | No Catalog access | A test rule hides the template from user U | U calls the method | `UserError` with the message, no action | Must |
| TC-033 | NFR-001 | No cost via Catalog | Viewer without Purchase group | Open action, then read `catalog_cost_incl_tax` on the template | Action has no cost keys or context; the read raises `AccessError` | Must |
| TC-034 | EC-1 | Archived product | Line whose product is archived | `action_open_catalog()` | Action returned | Should |
| TC-035 | NFR-001 | No cost fields on line | The line model | Inspect `_fields` | None of `standard_price`, `seller_ids`, cost/margin fields | Should |

#### 4.1.4 view

##### `serichai_project_product/tests/test_product_line_view.py` — tests `views/project_task_views.xml` — US1

| TC | Spec | Scenario | Given | When | Then | Priority |
|----|------|----------|-------|------|------|----------|
| TC-040 | FR-001, US1.AS1, EC-5 | Tab present, empty | Task form view as a Project User | `get_view`; open `Form(task)` | Page `product_line_page` in the arch; `product_line_ids` empty | Must |
| TC-041 | FR-002 | Only the required columns | Arch of the list | Parse fields and buttons | `product_id`, `quantity`, `product_uom_id` and one `action_open_catalog` button; nothing else | Must |
| TC-042 | US1.AS2 | Defaults in the form | `Form(task)` | Add a row, pick a goods product | `quantity == 1.0`, unit shown | Must |
| TC-043 | FR-005 | Picker domain | Arch of `product_id` | Read its `domain` | Contains `('type', '=', 'consu')` | Should |

## 5. Unit test implementation per layer

### 5.1 backend · model — TC-005

Follows: `serichai_project_mo/tests/test_create_mo_from_task.py`

```python
# TC-005: negative quantity refused (US1.AS4)
@tagged('post_install', '-at_install')
class TestProductLineModel(ProductLineCommon):

    def test_tc_005_negative_quantity_refused(self):
        with self.assertRaises(IntegrityError), mute_logger('odoo.sql_db'), \
                self.cr.savepoint():
            self.Line.create({
                'task_id': self.task.id,
                'product_id': self.goods.id,
                'quantity': -1,
            })
        self.assertFalse(self.task.product_line_ids)
```

**Shape**: `ProductLineCommon` (`tests/common.py`) builds `task`, `goods`, `service`, users in `setUpClass`. Savepoint isolates the failed INSERT; ID in method name.

### 5.2 backend · security — TC-021

Follows: `serichai_project_access/tests/test_access_enforcement.py`

```python
# TC-021: portal user is refused (FR-006)
def test_tc_021_portal_refused(self):
    with self.assertRaises(AccessError):
        self.Line.with_user(self.portal).create({
            'task_id': self.task.id, 'product_id': self.goods.id})
```

**Shape**: the real user is switched with `with_user`, never `sudo()`.

### 5.3 backend · action — TC-032

Follows: `serichai_product_catalog/tests/test_product_catalog.py`

```python
# TC-032: no Catalog access gives a clear message (EC-2, FR-012)
def test_tc_032_no_catalog_access(self):
    self.env['ir.rule'].create({
        'name': 'test hide template',
        'model_id': self.env.ref('product.model_product_template').id,
        'domain_force': "[('id', '=', 0)]",
        'groups': [Command.link(self.env.ref('base.group_user').id)],
    })
    line = self.Line.create({'task_id': self.task.id, 'product_id': self.goods.id})
    with self.assertRaises(UserError):
        line.with_user(self.viewer).action_open_catalog()
```

**Shape**: the rule is real and rolled back with the test; assertion on exception type plus, in the full test, on the message text.

### 5.4 backend · view — TC-042

Follows: `serichai_product_catalog/tests/test_product_catalog.py`

```python
# TC-042: new row starts at quantity 1 and shows the product unit (US1.AS2)
def test_tc_042_form_defaults(self):
    with Form(self.task) as form:
        with form.product_line_ids.new() as row:
            row.product_id = self.goods
            self.assertEqual(row.quantity, 1.0)
            self.assertEqual(row.product_uom_id, self.goods.uom_id)
```

**Shape**: `odoo.tests.Form` on the task as Project User; no browser, no JS.

## 6. Test data & mocking

| Data set | Description | Source | Used by |
|----------|-------------|--------|---------|
| task | One `project.task` in a test project | `tests/common.py` `setUpClass` | all |
| goods / service | `product.product` `type='consu'` / `'service'`, goods with a non-default unit | `tests/common.py` | TC-002, TC-009, TC-016 |
| archived goods | Goods product with `active=False` | `tests/common.py` | TC-010 |
| editor | `base.group_user` + `project.group_project_user` | `tests/common.py` | TC-040..TC-043 |
| viewer | internal user, `base.group_user` only | `tests/common.py` | TC-020, TC-031, TC-033 |
| portal user | `base.group_portal` | `tests/common.py` | TC-021 |
| lock rules | `ir.rule` on `product.template`, created in the test | inline | TC-032 |

| Dependency | Strategy | Layers | Rationale |
|------------|----------|--------|-----------|
| PostgreSQL / ORM | real, transaction rollback | all | the behaviour under test is ORM and SQL |
| Access rules | real users and a test-created `ir.rule` (Catalog access only) | security, action | no mock of `check_access`; unit under test |
| `serichai_product_catalog` | real (hard dependency) | action, view | target view must exist |
| Browser / JS | not used | view | no JavaScript in the feature |

## 7. Not tested in code

| Spec item | Reason | Covered by |
|-----------|--------|------------|
| US2.AS2 (Back returns to the task) | Breadcrumb/browser history is web-client behaviour; no JS of ours | quickstart step 4 |
| SC-001 (30 seconds) | Human timing | quickstart steps 1-2 |
| SC-002 (one click) | UI interaction count; button presence covered by TC-041 | quickstart step 4 |
| Thai translations | Static `th.po` text | quickstart review of labels |
| Row-text click behaviour (edit vs open) | Web-client list behaviour, decision R2 | quickstart step 4 |

## 8. Open questions

None. The row button was accepted at GATE 2 (no JavaScript, no frontend layer or tour test).
