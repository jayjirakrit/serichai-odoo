from odoo.exceptions import AccessError
from odoo.tests import TransactionCase, tagged
from odoo.tools.safe_eval import safe_eval

CATALOG = 'serichai_product_catalog'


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
        cls.purchase_user = make('new_purchase', 'purchase.group_purchase_user')
        cls.manager_user = make('new_manager', 'product.group_product_manager')
        cls.stock_user = (
            make('new_stock', 'stock.group_stock_user')
            if cls.env.ref('stock.group_stock_user', raise_if_not_found=False)
            else None)
        cls.price_zero = cls.env['product.template'].create({
            'name': 'Price Zero', 'list_price': 0.0, 'standard_price': 5.0})
        cls.price_25 = cls.env['product.template'].create({
            'name': 'Price 25', 'list_price': 25.0})

    def test_new_action_creates_standard_product(self):  # TC-010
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

    def test_non_manager_cannot_create(self):  # TC-011
        users = [self.plain_user, self.purchase_user]
        if self.stock_user:
            users.append(self.stock_user)
        for user in users:
            Product = self.env['product.template'].with_user(user)
            self.assertFalse(Product.has_access('create'), user.login)
            with self.assertRaises(AccessError):
                Product.create({'name': 'x'})
        self.assertFalse(
            self.env['product.template'].search([('name', '=', 'x')]))

    def test_manager_can_create_and_write(self):  # TC-012
        Product = self.env['product.template'].with_user(self.manager_user)
        self.assertTrue(Product.has_access('create'))
        product = Product.create({'name': 'Mgr P'})
        product.write({'name': 'Mgr P2'})
        self.assertEqual(product.name, 'Mgr P2')

    def test_prices_returned_unchanged(self):  # TC-020
        spec = {'list_price': {}, 'catalog_price_incl_tax': {}}
        for rec, price in ((self.price_zero, 0.0), (self.price_25, 25.0)):
            res = rec.with_user(self.plain_user).web_read(spec)
            self.assertEqual(res[0]['list_price'], price)

    def test_cost_and_margin_unchanged(self):  # TC-021
        rec = self.price_zero
        res = rec.with_user(self.purchase_user).web_read({
            'standard_price': {}, 'catalog_cost_incl_tax': {},
            'catalog_margin': {}})[0]
        self.assertEqual(res['standard_price'], 5.0)
        self.assertEqual(res['catalog_margin'], rec.list_price - 5.0)
        self.assertEqual(
            res['catalog_cost_incl_tax'],
            rec.with_user(self.purchase_user).catalog_cost_incl_tax)
        for field in ('catalog_cost_incl_tax', 'catalog_margin'):
            with self.assertRaises(AccessError):
                rec.with_user(self.plain_user).web_read({field: {}})
