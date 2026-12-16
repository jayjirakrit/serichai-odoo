from lxml import etree
from psycopg2 import IntegrityError

from odoo import Command
from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.tests import Form, TransactionCase, tagged
from odoo.tools import mute_logger

CATALOG_VIEW = 'serichai_product_catalog.product_catalog_view_form'


class ProductLineCommon(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Line = cls.env['project.task.product.line']
        Users = cls.env['res.users'].with_context(no_reset_password=True)
        group_user = cls.env.ref('base.group_user')
        cls.editor = Users.create({
            'name': 'PL Editor', 'login': 'pl_editor',
            'group_ids': [(6, 0, [
                group_user.id, cls.env.ref('project.group_project_user').id])],
        })
        cls.viewer = Users.create({
            'name': 'PL Viewer', 'login': 'pl_viewer',
            'group_ids': [(6, 0, [group_user.id])],
        })
        cls.portal = Users.create({
            'name': 'PL Portal', 'login': 'pl_portal',
            'group_ids': [(6, 0, [cls.env.ref('base.group_portal').id])],
        })
        cls.project = cls.env['project.project'].create({'name': 'PL Project'})
        cls.task = cls.env['project.task'].create({
            'name': 'PL Task', 'project_id': cls.project.id})
        cls.uom_dozen = cls.env.ref('uom.product_uom_dozen')
        cls.goods = cls.env['product.product'].create({
            'name': 'PL Goods', 'type': 'consu', 'uom_id': cls.uom_dozen.id})
        cls.goods2 = cls.env['product.product'].create({
            'name': 'PL Goods 2', 'type': 'consu'})
        cls.service = cls.env['product.product'].create({
            'name': 'PL Service', 'type': 'service'})
        cls.archived = cls.env['product.product'].create({
            'name': 'PL Archived', 'type': 'consu', 'active': False})


@tagged('post_install', '-at_install')
class TestProductLineModel(ProductLineCommon):

    def _line(self, **vals):
        vals.setdefault('task_id', self.task.id)
        vals.setdefault('product_id', self.goods.id)
        return self.Line.create(vals)

    def test_defaults_and_unit(self):
        """TC-001, TC-002, TC-012: no lines by default, quantity 1, unit is the product's."""
        empty = self.env['project.task'].create({'name': 'Empty', 'project_id': self.project.id})
        self.assertFalse(empty.product_line_ids)
        line = self._line()
        self.assertEqual(line.quantity, 1.0)
        self.assertEqual(line.product_uom_id, self.uom_dozen)
        unit = self.env.ref('uom.product_uom_unit')
        self.goods.uom_id = unit
        self.env.invalidate_all()
        self.assertEqual(line.product_uom_id, unit)
        # related readonly field: a write cannot change the product's unit
        line.write({'product_uom_id': self.uom_dozen.id})
        self.env.invalidate_all()
        self.assertEqual(line.product_uom_id, unit)

    def test_quantity_rules(self):
        """TC-005, TC-007, TC-008, TC-017: zero and decimals accepted, negative refused."""
        self.assertEqual(self._line(quantity=0).quantity, 0.0)
        self.assertEqual(self._line(quantity=2.5).quantity, 2.5)
        with self.assertRaises(IntegrityError), mute_logger('odoo.sql_db'), \
                self.cr.savepoint():
            self._line(quantity=-1)
        line = self._line(quantity=2)
        with self.assertRaises(IntegrityError), mute_logger('odoo.sql_db'), \
                self.cr.savepoint():
            line.write({'quantity': -0.5})
        self.env.invalidate_all()
        self.assertEqual(line.quantity, 2.0)

    def test_product_rules(self):
        """TC-009, TC-010, TC-011, TC-016: only active goods when set; archived later is kept."""
        with self.assertRaises(ValidationError) as cm:
            self._line(product_id=self.service.id)
        self.assertIn(self.service.display_name, str(cm.exception))
        with self.assertRaises(ValidationError):
            self._line(product_id=self.archived.id)
        line = self._line()
        with self.assertRaises(ValidationError):
            line.write({'product_id': self.service.id})
        # archiving the product later keeps the line, and editing it still works
        self.goods.active = False
        self.env.invalidate_all()
        self.assertEqual(self.task.product_line_ids, line)
        line.write({'quantity': 3})
        self.assertEqual(line.quantity, 3.0)

    def test_lines_lifecycle(self):
        """TC-003, TC-004, TC-006, TC-014, TC-015: duplicates allowed, edit, remove, cascade."""
        first, second = self._line(), self._line()
        self.assertEqual(self.task.product_line_ids, first | second)
        first.write({'quantity': 5})
        self.env.invalidate_all()
        self.assertEqual(first.quantity, 5.0)
        second.unlink()
        self.assertEqual(self.task.product_line_ids, first)
        self.task.unlink()
        self.assertFalse(first.exists())


@tagged('post_install', '-at_install')
class TestProductLineOpen(ProductLineCommon):

    def setUp(self):
        super().setUp()
        self.line = self.Line.create({
            'task_id': self.task.id, 'product_id': self.goods.id})

    def test_opens_catalog(self):
        """TC-030, TC-031, TC-034: any internal user opens the Catalog form, even if archived."""
        action = self.line.with_user(self.viewer).action_open_catalog()
        self.assertEqual(action['type'], 'ir.actions.act_window')
        self.assertEqual(action['res_model'], 'product.template')
        self.assertEqual(action['res_id'], self.goods.product_tmpl_id.id)
        self.assertEqual(action['views'], [(self.env.ref(CATALOG_VIEW).id, 'form')])
        self.goods.active = False
        self.assertEqual(
            self.line.action_open_catalog()['res_id'], self.goods.product_tmpl_id.id)

    def test_no_catalog_access(self):
        """TC-032: a user who cannot read the template gets a clear error."""
        self.env['ir.rule'].create({
            'name': 'test hide template',
            'model_id': self.env.ref('product.model_product_template').id,
            'domain_force': "[('id', '=', 0)]",
            'groups': [Command.link(self.env.ref('base.group_user').id)],
        })
        with self.assertRaises(UserError) as cm:
            self.line.with_user(self.viewer).action_open_catalog()
        self.assertIn("You do not have access to this product's Catalog page.",
                      str(cm.exception))

    def test_no_cost_exposed(self):
        """TC-033, TC-035: no cost data on the line, in the action or for a plain user."""
        for name in self.Line._fields:
            for word in ('standard_price', 'seller', 'cost', 'margin'):
                self.assertNotIn(word, name)
        action = self.line.with_user(self.viewer).action_open_catalog()
        self.assertFalse(action.get('context'))
        for word in ('cost', 'standard_price', 'margin', 'seller'):
            self.assertNotIn(word, repr(action))
        template = self.goods.product_tmpl_id.with_user(self.viewer)
        with self.assertRaises(AccessError):
            template.catalog_cost_incl_tax


@tagged('post_install', '-at_install')
class TestProductLineView(ProductLineCommon):

    def test_tab_layout(self):
        """TC-040, TC-041, TC-043: tab after Description, only the required columns, goods picker."""
        view = self.env['project.task'].with_user(self.editor).get_view(
            self.env.ref('project.view_task_form2').id, 'form')
        pages = etree.fromstring(view['arch']).xpath("//page[@name='product_line_page']")
        self.assertEqual(len(pages), 1)
        page = pages[0]
        self.assertFalse(page.get('invisible'))
        self.assertEqual(page.getprevious().get('name'), 'description_page')
        lst = page.xpath(".//field[@name='product_line_ids']/list")[0]
        self.assertEqual([(c.tag, c.get('name')) for c in lst], [
            ('field', 'product_id'), ('field', 'quantity'),
            ('field', 'product_uom_id'), ('button', 'action_open_catalog')])
        domain = lst.xpath("field[@name='product_id']")[0].get('domain')
        self.assertIn("('type', '=', 'consu')", domain.replace('"', "'"))

    def test_form_row_defaults(self):
        """TC-042: a new row starts at quantity 1 with the product's unit."""
        with Form(self.task.with_user(self.editor)) as form:
            self.assertEqual(len(form.product_line_ids), 0)
            with form.product_line_ids.new() as row:
                row.product_id = self.goods
                self.assertEqual(row.quantity, 1.0)
                self.assertEqual(row.product_uom_id, self.goods.uom_id)


@tagged('post_install', '-at_install')
class TestProductLineSecurity(ProductLineCommon):
    # Plain model ACL only: internal users full CRUD, portal none.

    def test_tc_020_internal_user_full_crud(self):
        Line = self.Line.with_user(self.viewer)
        line = Line.create({
            'task_id': self.task.id, 'product_id': self.goods.id, 'quantity': 1})
        self.assertEqual(line.read(['quantity'])[0]['quantity'], 1.0)
        line.write({'quantity': 4})
        self.assertEqual(line.quantity, 4.0)
        line.unlink()
        self.assertFalse(line.exists())

    def test_tc_021_portal_refused(self):
        line = self.Line.create({
            'task_id': self.task.id, 'product_id': self.goods.id})
        with self.assertRaises(AccessError):
            self.Line.with_user(self.portal).create({
                'task_id': self.task.id, 'product_id': self.goods.id})
        with self.assertRaises(AccessError):
            line.with_user(self.portal).read(['quantity'])
