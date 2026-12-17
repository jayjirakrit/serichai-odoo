import os
import re
import time
import unittest

from lxml import etree
from PIL import Image

from odoo.exceptions import AccessError
from odoo.tests import TransactionCase, new_test_user, tagged
from odoo.tools import file_open
from odoo.tools.image import image_to_base64
from odoo.tools.safe_eval import safe_eval

CATALOG = 'serichai_product_catalog'
LOG_TEXT = 'Internal Notes updated'
PNG = ('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR4nGNgYGD4DwABBAEA'
       'wS2OUAAAAABJRU5ErkJggg==')


@tagged('post_install', '-at_install')
class TestProductCatalog(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        Users = cls.env['res.users'].with_context(no_reset_password=True)
        cls.plain_user = Users.create({
            'name': 'Catalog Plain', 'login': 'catalog_plain',
            'group_ids': [(6, 0, [cls.env.ref('base.group_user').id])],
        })
        cls.manager_user = Users.create({
            'name': 'Catalog Manager', 'login': 'catalog_manager',
            'group_ids': [(6, 0, [
                cls.env.ref('base.group_user').id,
                cls.env.ref('product.group_product_manager').id])],
        })
        cls.product = cls.env['product.template'].create({
            'name': 'Catalog Widget Alpha',
            'default_code': 'CAT-REF-001',
            'barcode': '9990001112223',
        })
        cls.bare_product = cls.env['product.template'].create({
            'name': 'Catalog Bare Product', 'list_price': 0.0,
        })

    # -- helpers ---------------------------------------------------------
    def _view(self, user, xmlid, view_type):
        view = self.env.ref(f'{CATALOG}.{xmlid}')
        res = self.env['product.template'].with_user(user).get_view(
            view_id=view.id, view_type=view_type)
        return res['arch']

    def _search_domain(self, term):
        arch = self._view(self.plain_user, 'product_catalog_view_search',
                          'search')
        node = etree.fromstring(arch).xpath("//field[@name='name']")[0]
        return safe_eval(node.get('filter_domain'), {'self': term})

    def _form_arch(self, user):
        return self._view(user, 'product_catalog_view_form', 'form')

    def test_search_by_name_reference_barcode(self):
        Product = self.env['product.template'].with_user(self.plain_user)
        for term in ('widget alpha', 'cat-ref-001', '9990001112223'):
            found = Product.search(self._search_domain(term))
            self.assertIn(self.product, found, term)
        self.product.active = False
        found = Product.search(self._search_domain('widget alpha'))
        self.assertNotIn(self.product, found)

    def test_action_views_load_for_internal_user(self):
        action = self.env.ref(f'{CATALOG}.product_catalog_action')
        modes = {v.view_mode: v.view_id for v in action.view_ids}
        self.assertEqual(set(modes), {'kanban', 'list', 'form'})
        self.assertEqual(action.search_view_id,
                         self.env.ref(f'{CATALOG}.product_catalog_view_search'))
        menu = self.env.ref(f'{CATALOG}.product_catalog_menu')
        self.assertIn(self.env.ref('base.group_user'), menu.group_ids)
        for xmlid, vtype in (('product_catalog_view_kanban', 'kanban'),
                             ('product_catalog_view_list', 'list'),
                             ('product_catalog_view_form', 'form')):
            arch = self._view(self.plain_user, xmlid, vtype)
            self.assertNotIn('standard_price', arch)
            self.assertNotIn('seller_ids', arch)

    def test_bare_product_renders(self):
        spec = {'name': {}, 'default_code': {}, 'list_price': {},
                'image_1024': {}, 'description': {}}
        res = self.bare_product.with_user(self.plain_user).web_read(spec)
        self.assertEqual(res[0]['name'], 'Catalog Bare Product')

    def test_form_view_has_spec_first_tab(self):
        arch = etree.fromstring(self._form_arch(self.plain_user))
        pages = arch.xpath('//notebook/page')
        self.assertEqual(pages[0].get('name'), 'specification')

    def test_open_standard_form_returns_record_action(self):
        action = self.product.action_open_standard_form()
        self.assertEqual(action['res_id'], self.product.id)
        self.assertEqual(action['res_model'], 'product.template')
        self.assertEqual(action['view_mode'], 'form')
        with self.assertRaises(ValueError):
            (self.product | self.bare_product).action_open_standard_form()

    def test_manager_can_write_description(self):
        self.product.with_user(self.manager_user).write(
            {'description': '<p>Spec</p>'})
        self.assertEqual(self.product.description, '<p>Spec</p>')

    def test_plain_user_cannot_write_description(self):
        with self.assertRaises(AccessError):
            self.product.with_user(self.plain_user).write(
                {'description': '<p>x</p>'})

    def test_get_view_description_editable_per_role(self):
        def desc_nodes(user):
            arch = etree.fromstring(self._form_arch(user))
            return arch.xpath("//field[@name='description']")
        plain = desc_nodes(self.plain_user)
        self.assertEqual(len(plain), 1)
        self.assertIn(plain[0].get('readonly'), ('1', 'True', 'true'))
        manager = desc_nodes(self.manager_user)
        self.assertEqual(len(manager), 1)
        self.assertNotIn(manager[0].get('readonly'), ('1', 'True', 'true'))

    def test_manager_can_update_photo_plain_user_cannot(self):
        photo = image_to_base64(Image.new('RGB', (4, 4), 'red'), 'PNG')
        self.product.with_user(self.manager_user).write({'image_1920': photo})
        self.assertTrue(self.product.image_1920)
        with self.assertRaises(AccessError):
            self.product.with_user(self.plain_user).write(
                {'image_1920': photo})

    def test_get_view_photo_editable_per_role(self):
        manager = etree.fromstring(self._form_arch(self.manager_user))
        nodes = manager.xpath("//field[@name='image_1920'][@widget='image']")
        self.assertEqual(len(nodes), 1)
        self.assertNotIn(nodes[0].get('readonly'), ('1', 'True', 'true'))
        plain = etree.fromstring(self._form_arch(self.plain_user))
        # No editable photo widget; only the readonly download node.
        self.assertFalse(
            plain.xpath("//field[@name='image_1920'][@widget='image']"))
        download = plain.xpath("//field[@name='image_1920'][@widget='binary']")
        self.assertEqual(len(download), 1)
        self.assertIn(download[0].get('readonly'), ('1', 'True', 'true'))
        node = plain.xpath("//field[@name='image_1024']")[0]
        self.assertIn(node.get('readonly'), ('1', 'True', 'true'))

    def test_list_export_disabled(self):
        arch = etree.fromstring(
            self._view(self.plain_user, 'product_catalog_view_list', 'list'))
        self.assertEqual(arch.get('export_xlsx'), '0')

    def test_scss_has_no_hardcoded_colors(self):
        with file_open(f'{CATALOG}/static/src/scss/catalog.scss') as f:
            text = f.read()
        text = re.sub(r'/\*.*?\*/', '', text, flags=re.S)
        text = re.sub(r'//[^\n]*', '', text)
        self.assertFalse(re.findall(r'#[0-9a-fA-F]{3,8}\b', text))
        self.assertFalse(re.findall(r'\bhsla?\(', text))
        self.assertFalse(re.findall(r'\brgba?\(\s*\d', text))
        self.assertNotIn('.text-primary', text)
        # This Odoo build has no `bs-` prefix: `--bs-*` variables are undefined.
        self.assertNotIn('--bs-', text)

    def test_bare_product_reads_catalog_fields(self):
        bare = self.bare_product.with_user(self.plain_user)
        data = bare.read(['default_code', 'categ_id', 'image_1024'])[0]
        self.assertFalse(data['default_code'])

    def test_catalog_is_browse_only(self):
        for xmlid, vtype in (('product_catalog_view_kanban', 'kanban'),
                             ('product_catalog_view_list', 'list')):
            root = etree.fromstring(self._view(self.manager_user, xmlid, vtype))
            self.assertEqual(root.get('create'), '0', xmlid)
            self.assertEqual(root.get('delete'), '0', xmlid)
        form = etree.fromstring(self._form_arch(self.plain_user))
        self.assertEqual(form.get('delete'), '0')
        self.assertEqual(form.get('create'), '0')
        # Non-managers get no editable control: every field is readonly.
        editable = [
            f.get('name') for f in form.xpath('//field[not(@invisible)]')
            if f.get('readonly') not in ('1', 'True', 'true')
            and not f.get('name').endswith('_uom_name')
            and f.get('widget') != 'many2many_tags'
            and not f.xpath('ancestor::list|ancestor::kanban')]
        self.assertEqual(editable, [])

    # Opt-in timing check: set CATALOG_PERF=1 (not part of the default gate)
    @unittest.skipUnless(os.environ.get('CATALOG_PERF'),
                         'set CATALOG_PERF=1 to run the 5,000-product timing')
    def test_perf_5000_products(self):
        Tmpl = self.env['product.template']
        Categ = self.env['product.category']
        parent = Categ.create({'name': 'Perf Parent'})
        child = Categ.create({'name': 'Perf Child', 'parent_id': parent.id})
        Tmpl.create([{
            'categ_id': (child if i % 2 else parent).id,
            'name': f'Perf Item {i:05d}',
            'default_code': f'PERF-{i:05d}',
            'barcode': f'88{i:011d}',
        } for i in range(5000)])
        self.env.flush_all()
        Product = Tmpl.with_user(self.plain_user)
        timings = {}
        for label, term in (('name', 'item 04321'), ('reference', 'perf-04321'),
                            ('barcode', '8800000004321')):
            t0 = time.perf_counter()
            found = Product.search(self._search_domain(term))
            timings[label] = time.perf_counter() - t0
            self.assertTrue(found, label)
            self.assertLess(timings[label], 2.0, label)
        spec = {'name': {}, 'default_code': {}, 'list_price': {},
                'image_512': {}}
        # Category change and search each under 1 second (server side)
        cases = {
            'categ_child_of': [('categ_id', 'child_of', parent.id)],
            'search_name': self._search_domain('item 04321'),
            'search_reference': self._search_domain('perf-04321'),
            'search_barcode': self._search_domain('8800000004321'),
        }
        for label, domain in cases.items():
            t0 = time.perf_counter()
            res = Product.web_search_read(domain, spec, limit=80)
            timings[label + '_wsr'] = time.perf_counter() - t0
            self.assertTrue(res['records'], label)
            self.assertLess(timings[label + '_wsr'], 1.0, label)
        t0 = time.perf_counter()
        page = Product.search([], limit=80)
        page.web_read(spec)
        timings['kanban_page_80'] = time.perf_counter() - t0
        self.assertEqual(len(page), 80)
        self.assertLess(timings['kanban_page_80'], 3.0)
        print('CATALOG_PERF timings (s):', timings)


@tagged('post_install', '-at_install')
class TestCatalogAccess(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        Users = cls.env['res.users'].with_context(no_reset_password=True)
        user = cls.env.ref('base.group_user')
        cls.plain_user = Users.create({
            'name': 'Access Plain', 'login': 'access_plain',
            'group_ids': [(6, 0, [user.id])]})
        cls.manager_user = Users.create({
            'name': 'Access Manager', 'login': 'access_manager',
            'group_ids': [(6, 0, [
                user.id, cls.env.ref('product.group_product_manager').id])]})
        cls.portal_user = Users.create({
            'name': 'Access Portal', 'login': 'access_portal',
            'group_ids': [(6, 0, [cls.env.ref('base.group_portal').id])]})
        cls.product = cls.env['product.template'].create({'name': 'Acc P'})

    def _visible(self, user):
        # sudo() keeps env.user, so group filtering is still the user's;
        # it only lets a portal user (no read access on menus) be asked.
        return self.env['ir.ui.menu'].with_user(user).sudo()._visible_menu_ids()

    def test_every_internal_user_sees_products_entry(self):
        products = self.env.ref(f'{CATALOG}.product_catalog_menu_products')
        for user in (self.plain_user, self.manager_user):
            self.assertIn(products.id, self._visible(user), user.login)

    def test_portal_user_sees_no_catalog_menu(self):
        visible = self._visible(self.portal_user)
        for xmlid in ('product_catalog_menu', 'product_catalog_menu_products'):
            menu = self.env.ref(f'{CATALOG}.{xmlid}')
            self.assertNotIn(menu.id, visible, xmlid)

    def test_plain_user_reads_but_cannot_change_products(self):
        action = self.env.ref('product.product_template_action')
        Product = self.env['product.template'].with_user(self.plain_user)
        domain = safe_eval(action.domain or '[]')
        self.assertIn(self.product, Product.search(domain))
        with self.assertRaises(AccessError):
            Product.create({'name': 'Nope'})
        with self.assertRaises(AccessError):
            self.product.with_user(self.plain_user).write({'name': 'X'})
        with self.assertRaises(AccessError):
            self.product.with_user(self.plain_user).unlink()
        self.assertEqual(self.product.name, 'Acc P')
        self.assertFalse(self.env['product.template'].search(
            [('name', '=', 'Nope')]))

    def test_catalog_action_works_for_plain_user(self):
        action = self.env.ref(f'{CATALOG}.product_catalog_action')
        Product = self.env['product.template'].with_user(self.plain_user)
        domain = safe_eval(action.domain or '[]')
        self.assertIn(self.product, Product.search(domain))


@tagged('post_install', '-at_install')
class TestCatalogNewProduct(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        Users = cls.env['res.users'].with_context(no_reset_password=True)
        user = cls.env.ref('base.group_user')

        def make(login, *extra):
            return Users.create({
                'name': login, 'login': login,
                'group_ids': [(6, 0, [user.id] + [
                    cls.env.ref(x).id for x in extra])]})
        cls.plain_user = make('new_plain')
        cls.manager_user = make('new_manager', 'product.group_product_manager')
        cls.stock_user = (
            make('new_stock', 'stock.group_stock_user')
            if cls.env.ref('stock.group_stock_user', raise_if_not_found=False)
            else None)
        cls.price_zero = cls.env['product.template'].create({
            'name': 'Price Zero', 'list_price': 0.0, 'standard_price': 5.0})
        cls.price_25 = cls.env['product.template'].create({
            'name': 'Price 25', 'list_price': 25.0})

    def test_new_action_creates_standard_product(self):
        action = self.env.ref(f'{CATALOG}.product_catalog_action_new_product')
        self.assertEqual(action.res_model, 'product.template')
        ctx = safe_eval(action.context or '{}')
        product = self.env['product.template'].with_user(
            self.manager_user).with_context(**ctx).create({'name': 'New Std'})
        std = self.env.ref('product.product_template_action')
        domain = safe_eval(std.domain or '[]') + [('id', '=', product.id)]
        self.assertTrue(product.active)
        self.assertEqual(product.type, 'consu')
        self.assertEqual(self.env['product.template'].search(domain), product)

    def test_non_manager_cannot_create(self):
        users = [self.plain_user]
        if self.stock_user:
            users.append(self.stock_user)
        for user in users:
            Product = self.env['product.template'].with_user(user)
            self.assertFalse(Product.has_access('create'), user.login)
            with self.assertRaises(AccessError):
                Product.create({'name': 'x'})
        self.assertFalse(
            self.env['product.template'].search([('name', '=', 'x')]))

    def test_manager_can_create_and_write(self):
        Product = self.env['product.template'].with_user(self.manager_user)
        self.assertTrue(Product.has_access('create'))
        product = Product.create({'name': 'Mgr P'})
        product.write({'name': 'Mgr P2'})
        self.assertEqual(product.name, 'Mgr P2')

    def test_prices_returned_unchanged(self):
        spec = {'list_price': {}}
        for rec, price in ((self.price_zero, 0.0), (self.price_25, 25.0)):
            res = rec.with_user(self.plain_user).web_read(spec)
            self.assertEqual(res[0]['list_price'], price)


@tagged('post_install', '-at_install')
class TestCatalogChangeLog(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.manager = new_test_user(
            cls.env, 'log_manager',
            groups='base.group_user,product.group_product_manager')

    def _product(self, description='<p>Old</p>', **vals):
        return self.env['product.template'].create(
            {'name': 'Log P', 'description': description, **vals})

    def _notes_logs(self, product):
        return product.message_ids.filtered(
            lambda m: m.message_type == 'notification'
            and LOG_TEXT in (m.body or ''))

    def test_change_logs_one_entry_without_text(self):
        product = self._product()
        product.with_user(self.manager).write({'description': '<p>New</p>'})
        entry = self._notes_logs(product)
        self.assertEqual(len(entry), 1)
        self.assertNotIn('Old', entry.body)
        self.assertNotIn('New', entry.body)
        self.assertEqual(entry.author_id, self.manager.partner_id)

    def test_clearing_notes_is_a_change(self):
        product = self._product()
        product.with_user(self.manager).write({'description': False})
        self.assertEqual(len(self._notes_logs(product)), 1)

    def test_unchanged_notes_not_logged(self):
        product = self._product('<p>Same</p>')
        product.with_user(self.manager).write({'description': '<p>Same</p>'})
        self.assertFalse(self._notes_logs(product))

    def test_empty_markup_equals_empty_notes(self):
        product = self._product(False)
        product.with_user(self.manager).write({'description': '<p><br></p>'})
        self.assertFalse(self._notes_logs(product))

    def test_creation_not_logged(self):
        product = self.env['product.template'].with_user(self.manager).create(
            {'name': 'Created P', 'description': '<p>Born</p>'})
        self.assertFalse(self._notes_logs(product))

    def test_batch_write_logs_only_changed_products(self):
        changed, same = self._product(), self._product('<p>New</p>')
        (changed | same).with_user(self.manager).write(
            {'description': '<p>New</p>'})
        self.assertEqual(len(self._notes_logs(changed)), 1)
        self.assertFalse(self._notes_logs(same))

    def test_variant_write_logs_on_template(self):
        product = self._product()
        product.product_variant_id.with_user(self.manager).write(
            {'description': '<p>New</p>'})
        self.assertEqual(len(self._notes_logs(product)), 1)

    def test_entry_is_silent(self):
        product = self._product()
        follower = new_test_user(
            self.env, 'log_follower', groups='base.group_user')
        outsider = self.env['res.partner'].create(
            {'name': 'Outsider', 'email': 'outside@example.com'})
        product.message_subscribe(
            partner_ids=(follower.partner_id | outsider).ids)
        mails = self.env['mail.mail'].search_count([])
        product.with_user(self.manager).write({'description': '<p>New</p>'})
        entry = self._notes_logs(product)
        self.assertEqual(entry.subtype_id, self.env.ref('mail.mt_note'))
        self.assertTrue(entry.is_internal)
        self.assertFalse(entry.partner_ids)
        self.assertFalse(entry.notification_ids)
        self.assertEqual(self.env['mail.mail'].search_count([]), mails)

    def test_document_changes_not_logged(self):
        product = self._product()
        doc = self.env['product.document'].with_user(self.manager).create({
            'name': 'spec.pdf', 'raw': b'%PDF-1.4',
            'res_model': 'product.template', 'res_id': product.id})
        doc.write({'name': 'renamed.pdf'})
        doc.unlink()
        self.assertFalse(self._notes_logs(product))

    def test_photo_filename_keeps_extension(self):
        product = self._product(name='A/B', image_1920=PNG)
        self.assertEqual(product.catalog_photo_filename, 'A-B.png')
        self.assertEqual(
            self.env['product.template'].new({'name': 'X'}).catalog_photo_filename,
            'X.png')
