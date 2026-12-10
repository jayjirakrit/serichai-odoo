# Test Design: Executive-Friendly Project Summary Email

Spec: `spec.md` · Design: `design.md` · Contracts: `contracts/*.md`

## 1. Strategy

All files are under `serichai-odoo/serichai_project_ai/tests/`. `test_weekly_summary.py` (entirely commented out) is
deleted; its still-valid rules are re-tested here. No real AI or mail server. Each test class is
`@tagged('post_install', '-at_install', 'serichai_project_ai')`.

| Area | Framework / gate | Levels | Coverage target | Location & naming |
|------|------------------|--------|-----------------|-------------------|
| backend | Odoo `TransactionCase`; gate in `plan.md` (renamed database) | unit, integration, security | >=90% of new/changed lines; every branch of the overview rules | `tests/test_summary_<topic>.py`, `test_tcNNN_<what>` |
| frontend | none | none | not applicable: no `**/static/**` file | none |

## 2. Layers

| Area | Layer | Source files | Level | Fakes | Test file pattern | Follow |
|------|-------|--------------|-------|-------|-------------------|--------|
| backend | overview rules | `models/project_project.py` | unit | clock (`freeze_time`) | `test_summary_content.py` | 015 `tests/common.py` fixtures |
| backend | email template and upgrade | `data/mail_template_data.xml`, `migrations/` | integration | hand-built payload for the AI case only | `test_summary_email.py` | 015 `test_tc018` (kept in git history) |
| backend | delivery | `models/project_project.py`, `models/project_task.py` | integration, security | clock only; SMTP never opened | `test_summary_delivery.py` | 015 manual-send cases |
| backend | project form | `views/project_project_views.xml` | integration, security | none | `test_summary_form.py` | 015 `test_tc003` |

`tests/common.py` (`WeeklySummaryCase`) is kept and gains `_send(project=None)` (calls
`_send_weekly_summary_one` and returns the queued mail). `tests/__init__.py` imports the four new files.

## 3. Coverage matrix

| Spec item | Priority | TC-IDs | Layer | Area |
|-----------|----------|--------|-------|------|
| US1.AS1 | P1 | TC-030 | email | backend |
| US1.AS2, FR-017 | P1 | TC-031 | email | backend |
| US1.AS3, FR-008 | P1 | TC-003, TC-033 | overview, email | backend |
| US1.AS4, FR-009 | P1 | TC-004 | overview | backend |
| US1.AS5, FR-010, SC-003 | P1 | TC-006, TC-034 | overview, email | backend |
| US1.AS6, FR-011 | P1 | TC-002, TC-034 | overview, email | backend |
| US1.AS7, FR-014 | P1 | TC-036 | email | backend |
| US1.AS8, EC-1 | P1 | TC-007, TC-035 | overview, email | backend |
| FR-006 | Must | TC-030, TC-032, TC-038 | email | backend |
| FR-007, SC-004 | Must | TC-001, TC-030 | overview, email | backend |
| FR-012, EC-7 | Must | TC-010 | overview | backend |
| FR-013, FR-016, EC-8, SC-006 | Must | TC-037 | email | backend |
| FR-015 | Must | TC-020, TC-030 | delivery, email | backend |
| EC-2 | Must | TC-008 | overview | backend |
| EC-3, EC-6 | Must | TC-005 | overview | backend |
| EC-5, Bangkok time (Constraints) | Must | TC-002, TC-009 | overview | backend |
| US2.AS1, FR-001, SC-001 | P2 | TC-020, TC-021 | delivery | backend |
| US2.AS2 | P2 | TC-021 | delivery | backend |
| US2.AS3, FR-002 | P2 | TC-022 | delivery | backend |
| US2.AS4 | P2 | TC-023 | delivery | backend |
| FR-002, EC-9 | Must | TC-024, TC-025, TC-026 | delivery | backend |
| US3.AS1, FR-003, SC-005 | P3 | TC-040 | form | backend |
| US3.AS2, US3.AS3 | P3 | TC-041 | form | backend |
| US3.AS4, FR-004 | Must | TC-042 | form | backend |
| US3.AS5, FR-005 | Must | TC-038 | email | backend |
| contract: returns 0 / error cases | Must | TC-024, TC-025, TC-032 | delivery, email | backend |

## 4. Test cases

Frozen clock unless stated: `2026-12-09 18:00 UTC` = 10/12/2026 01:00 in Bangkok. "Due D" = deadline at 05:00 UTC on D.

### 4.1 backend

#### 4.1.1 overview rules

##### `tests/test_summary_content.py` — tests `models/project_project.py` — US1

| TC | Spec | Scenario | Given | When | Then | Priority |
|----|------|----------|-------|------|------|----------|
| TC-001 | FR-007, SC-004 | Key numbers | overdue, due soon, high, plain, done, cancelled, folded-stage and archived tasks | overview for today | `total/overdue/due_soon/high` equal the hand count of open tasks only | Must |
| TC-002 | US1.AS6, EC-5 | Date boundaries | due -5, -1, 0, +7, +8 days | overview | -5 gives `days_overdue` 5; 0 and +7 are due soon, not overdue; +8 is neither | Must |
| TC-003 | US1.AS3 | Stage rows | two stages with equal names and different sequence, one empty stage | overview | one row per stage record with tasks, in sequence order, correct `total/overdue/high` | Must |
| TC-004 | US1.AS4 | Order | overdue (two dates), due soon, high due +20, high undated, two same-date tasks one high | overview | overdue oldest first, then soon nearest first, then other high by date, undated last; same date high first | Must |
| TC-005 | EC-3, EC-6 | Undated and double match | undated normal, undated high, overdue high | overview | undated normal not listed; overdue high listed once and counted in `overdue` and `high`; undated never overdue | Must |
| TC-006 | US1.AS5 | Cap | 14 overdue tasks | overview | 10 items (oldest), `more` = 4 | Must |
| TC-007 | EC-1 | Nothing urgent | open tasks, none overdue, soon or high | overview | `attention == []`, `more == 0`, counts and stages filled | Must |
| TC-008 | EC-2 | No stage | one task without stage, overdue | overview | last row `ไม่มีขั้นตอน`; same label on the attention item | Must |
| TC-009 | Constraints | Bangkok date | deadline `2026-12-09 17:30 UTC` (10/12 Bangkok) and `16:30 UTC` (09/12 Bangkok), env without tz | `_send` | first counts as due soon, second as 1 day overdue; header date `10/12/2026` | Must |
| TC-010 | FR-012, EC-7 | Over 200 tasks | 205 open overdue tasks in 2 stages | overview and `_ai_get_task_summary` | numbers and rows total 205, `more` 195; the tool still returns 200 with `total` 205 | Must |

Priority value coverage: TC-001 uses `1`, `2`, `3` as high and `0` as not.

#### 4.1.2 email template and upgrade

##### `tests/test_summary_email.py` — tests `data/mail_template_data.xml`, `migrations/19.0.1.1.0/post-migration.py` — US1

| TC | Spec | Scenario | Given | When | Then | Priority |
|----|------|----------|-------|------|------|----------|
| TC-030 | US1.AS1, FR-006, FR-015 | Section order | tasks of every kind | `_send` | name, date, note, 4 labels with their numbers, stage table, `งานที่ต้องติดตาม`, link appear in this order; subject unchanged | Must |
| TC-031 | US1.AS2, FR-017 | AI unavailable | override in place | `_send` | contains the new note; not `จึงแสดงเฉพาะรายการงาน`; no status banner; numbers, stages, list present | Must |
| TC-032 | FR-006, contract | AI present and no context | payload with `ai` set; then no context | `_render_field('body_html')` | banner and AI text before the numbers, no note, numbers present; without context nothing rendered and no error | Must |
| TC-033 | US1.AS3 | Stage table | two stages and a no-stage task | `_send` | one row per stage in order with the three counts | Must |
| TC-034 | US1.AS5, AS6 | Attention lines | 14 qualifying, one 5 days overdue | `_send` | 10 blocks; shows name, stage, `05/12/2026`, `เกินกำหนด 5 วัน`; `และอีก 4 งาน`; no `อัปเดตล่าสุด` | Must |
| TC-035 | US1.AS8 | Nothing urgent | only non-urgent open tasks | `_send` | `ไม่มีงานเร่งด่วน`; no `และอีก` | Must |
| TC-036 | US1.AS7, FR-014 | Link | `web.base.url` set to `https://erp.example.com` | `_send` | one absolute href `/mail/view?model=project.project&amp;res_id=<id>` on that host | Must |
| TC-037 | FR-013, FR-016, SC-006 | No leaks | markers in description and `confidential_description`; a non-urgent task; a name `<script>x</script>` that is urgent | `_send` | markers and the non-urgent name absent; script name escaped | Must |
| TC-038 | FR-005, FR-006 | Upgrade | template body replaced by `OLD`; project switched on with recipients | run `migrate(cr, '19.0.1.0.0')` | same template id, new body; switch and recipients unchanged | Must |

#### 4.1.3 delivery

##### `tests/test_summary_delivery.py` — tests `models/project_project.py` — US2

| TC | Spec | Scenario | Given | When | Then | Priority |
|----|------|----------|-------|------|------|----------|
| TC-020 | US2.AS1, FR-001 | One mail, weekly and manual | 3 eligible recipients, an open task | cron; then manual send | each queues exactly 1 mail, 3 addresses in `email_to`, no `recipient_ids`, return/message count 3 | Must |
| TC-021 | US2.AS1, AS2 | Outgoing pipeline | queued mail | `_prepare_outgoing_list`, `_build_email__`, `_prepare_smtp_to_list` | one entry; `To` header and envelope list all 3 | Must |
| TC-022 | US2.AS3 | Ineligible and duplicates | archived, no-email, unparsable-email, portal-turned users, two users sharing an address in different case | `_send` | only eligible addresses; shared one once | Must |
| TC-023 | US2.AS4 | Two projects | two switched-on projects, different recipients | cron | one mail each with its own To | Must |
| TC-024 | EC-9 | No recipient | empty list; then only unparsable address | `_send` | returns 0, no mail; manual send shows warning | Must |
| TC-025 | EC-9 | No open task | only done and folded-stage tasks | `_send` | returns 0, no mail | Must |
| TC-026 | FR-002 | Rules kept | switched off, archived, folded project stage; non-admin presses button; admin on a switched-off project | cron / action | no cron mail; `AccessError` for non-admin; manual send still works | Must |

#### 4.1.4 project form

##### `tests/test_summary_form.py` — tests `views/project_project_views.xml` — US3

| TC | Spec | Scenario | Given | When | Then | Priority |
|----|------|----------|-------|------|------|----------|
| TC-040 | US3.AS1 | Main form | administrator | `get_view(edit_project)` | both fields follow `date` in the same group, outside the notebook; no page `weekly_summary` | Must |
| TC-041 | US3.AS2, AS3 | Visibility rule | administrator | `Form(project, view=edit_project)` | recipients node has `invisible="not weekly_summary_enabled"`; after switching on a recipient can be added and saved; switching off keeps the stored list | Should |
| TC-042 | US3.AS4, FR-004 | Non-admin | Project Manager | get view; read; write both fields | fields absent from the arch; `AccessError` on read and write | Must |

## 5. Unit test implementation per layer

### 5.1 backend · overview rules — TC-002

Follows: 015 fixtures

```python
def test_tc002_date_boundaries(self):
    for days in (-5, -1, 0, 7, 8):
        self._task(f'd{days}', date_deadline=datetime(2026, 12, 10, 5) + timedelta(days=days))
    project = self.project.with_context(tz='Asia/Bangkok')
    overview = project._weekly_summary_overview(date(2026, 12, 10))
    self.assertEqual((overview['total'], overview['overdue'], overview['due_soon']), (5, 2, 2))
    self.assertEqual(
        [(i['name'], i['days_overdue']) for i in overview['attention']],
        [('d-5', 5), ('d-1', 1), ('d0', 0), ('d7', 0)])
```

**Shape**: explicit `today` argument, so no clock fake is needed; assert on the returned dict.

### 5.2 backend · email template — TC-032

Follows: 015 `test_tc018`

```python
def test_tc032_ai_layout_and_no_context(self):
    template = self.env.ref('serichai_project_ai.mail_template_weekly_summary')
    payload = {
        'today': '10/12/2026', 'note': None, 'total': 7, 'overdue': 0, 'due_soon': 0, 'high': 0,
        'stages': [], 'attention': [], 'more': 0,
        'ai': {'status': 'at_risk', 'status_label': 'AI-LABEL', 'text': 'AI-TEXT'}}
    body = template.with_context(weekly_summary=payload)._render_field(
        'body_html', self.project.ids)[self.project.id]
    self.assertLess(body.index('AI-TEXT'), body.index('งานที่ยังไม่เสร็จ'))
    self.assertNotIn('ไม่สามารถวิเคราะห์ด้วย AI', body)
    empty = template._render_field('body_html', self.project.ids)[self.project.id]
    self.assertNotIn('งานที่ยังไม่เสร็จ', empty)
```

**Shape**: payload injected through context; independent of the AI override.

### 5.3 backend · delivery — TC-021

Follows: new pattern (outgoing pipeline without SMTP)

```python
def test_tc021_one_message_to_all(self):
    self._task('open')
    mail = self._send()
    (email,) = mail._prepare_outgoing_list()
    server = self.env['ir.mail_server']
    message = server._build_email__(
        email_from='erp@example.com', email_to=email['email_to'],
        subject=email['subject'], body=email['body'], subtype='html')
    addresses = {'a@example.com', 'b@example.com'}
    smtp_to = server.with_context(
        send_validated_to=email['email_to_normalized'])._prepare_smtp_to_list(message, None)
    self.assertEqual(set(smtp_to), addresses)
    self.assertTrue(all(a in message['To'] for a in addresses))
```

**Shape**: real core methods, nothing patched. The fixture has two recipients; TC-020 covers three.

### 5.4 backend · project form — TC-040

Follows: 015 `test_tc003`

```python
def test_tc040_fields_on_main_form(self):
    admin = self.env.ref('base.user_admin')
    view = self.env.ref('project.edit_project')
    arch = etree.fromstring(self.env['project.project'].with_user(admin).get_view(view.id)['arch'])
    (date_node,) = arch.xpath("//field[@name='date']")
    switch = date_node.getnext()
    self.assertEqual(switch.get('name'), 'weekly_summary_enabled')
    self.assertEqual(switch.getnext().get('name'), 'weekly_summary_user_ids')
    self.assertFalse(arch.xpath("//notebook//field[@name='weekly_summary_enabled']"))
    self.assertFalse(arch.xpath("//page[@name='weekly_summary']"))
```

**Shape**: parses the combined arch with `lxml.etree`.

## 6. Test data & mocking

| Data set | Description | Source | Used by |
|----------|-------------|--------|---------|
| base | project `Alpha`, stages, users (eligible, archived, portal, PM), `_task` helper | `tests/common.py` | all |
| third recipient, shared / unparsable / empty email users | extra users | created in the delivery test | TC-020, TC-022 |
| dated tasks | deadlines relative to 2026-12-10 | inline | TC-001..010, TC-030..037 |
| migration module | `load_script(file_path('serichai_project_ai/migrations/19.0.1.1.0/post-migration.py'), 'post_016')` | `odoo.modules.module` | TC-038 |

| Dependency | Strategy | Layers | Rationale |
|------------|----------|--------|-----------|
| clock | `freeze_time` (not needed when `today` is passed in) | email, delivery, TC-009 | deterministic "today" |
| AI connection | not called (override); AI layout via payload | email | override must stay untouched |
| SMTP | never opened; Odoo test mode also blocks sending | delivery | no external effect |
| ORM, QWeb, mail queue | real | all | unit under test |

## 7. Not tested in code

| Spec item | Reason | Covered by |
|-----------|--------|------------|
| EC-4 (one address bounces) | needs a real relay; partial refusal is `smtplib`/relay behaviour | quickstart §4 |
| US2.AS2 in a mail client, To header kept by Brevo | external | quickstart §4 |
| US1.AS7 sign-in and access redirect | core `/mail/view` controller | quickstart §4 |
| NFR-001 | visual | quickstart §4 |
| SC-002 | needs executives | none (business check after release) |
| old-module rename SQL | one-off operator step outside the module | quickstart §1 |

## 8. Open questions

1. None beyond design.md §7 (TC-001 follows its answer on "high priority").
