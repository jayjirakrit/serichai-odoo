from odoo.exceptions import AccessError
from odoo.tests import TransactionCase, tagged
from odoo.tools.safe_eval import safe_eval

CATALOG = 'serichai_product_catalog'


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
        cls.purchase_user = Users.create({
            'name': 'Access Purchase', 'login': 'access_purchase',
            'group_ids': [(6, 0, [
                user.id, cls.env.ref('purchase.group_purchase_user').id])]})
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

    def test_every_internal_user_sees_products_entry(self):  # TC-001
        products = self.env.ref(f'{CATALOG}.product_catalog_menu_products')
        for user in (self.plain_user, self.purchase_user, self.manager_user):
            self.assertIn(products.id, self._visible(user), user.login)

    def test_portal_user_sees_no_catalog_menu(self):  # TC-002
        visible = self._visible(self.portal_user)
        for xmlid in ('product_catalog_menu', 'product_catalog_menu_products'):
            menu = self.env.ref(f'{CATALOG}.{xmlid}')
            self.assertNotIn(menu.id, visible, xmlid)

    def test_plain_user_reads_but_cannot_change_products(self):  # TC-003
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

    def test_catalog_action_works_for_plain_user(self):  # TC-004
        action = self.env.ref(f'{CATALOG}.product_catalog_action')
        Product = self.env['product.template'].with_user(self.plain_user)
        domain = safe_eval(action.domain or '[]')
        self.assertIn(self.product, Product.search(domain))

    def test_module_defines_no_new_permission(self):  # TC-005
        found = self.env['ir.model.data'].search([
            ('module', '=', CATALOG),
            ('model', 'in', ('res.groups', 'ir.model.access', 'ir.rule'))])
        self.assertFalse(found)
