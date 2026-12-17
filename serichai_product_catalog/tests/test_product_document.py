import base64

from odoo import Command
from odoo.exceptions import AccessError
from odoo.tests import TransactionCase, new_test_user, tagged

PDF = b'%PDF-1.4'
PNG = base64.b64decode(
    'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR4nGNgYGD4DwABBAEA'
    'gKb6bQAAAABJRU5ErkJggg==')


@tagged('post_install', '-at_install')
class TestCatalogDocumentsAccess(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.manager = new_test_user(
            cls.env, 'docs_manager',
            groups='base.group_user,product.group_product_manager')
        cls.plain_user = new_test_user(
            cls.env, 'docs_plain', groups='base.group_user')
        cls.product = cls.env['product.template'].create({
            'name': 'Docs P', 'description': '<p>Notes</p>',
            'image_1920': base64.b64encode(PNG)})

    def _make_doc(self, name='spec.pdf', raw=PDF):
        return self.env['product.document'].create({
            'name': name, 'raw': raw,
            'res_model': 'product.template', 'res_id': self.product.id})

    def test_internal_user_reads_documents_and_photo(self):
        pdf, img = self._make_doc(), self._make_doc('photo.png', PNG)
        product = self.product.with_user(self.plain_user)
        self.assertEqual(product.product_document_ids, pdf | img)
        self.assertEqual(pdf.with_user(self.plain_user).mimetype,
                         'application/pdf')
        self.assertEqual(base64.b64decode(product.image_1920), PNG)

    def test_internal_user_cannot_add_or_remove_documents(self):
        doc = self._make_doc()
        product = self.product.with_user(self.plain_user)
        with self.assertRaises(AccessError):
            self.env['product.document'].with_user(self.plain_user).create({
                'name': 'nope.pdf', 'raw': PDF,
                'res_model': 'product.template', 'res_id': self.product.id})
        with self.assertRaises(AccessError):
            doc.with_user(self.plain_user).unlink()
        with self.assertRaises(AccessError):
            product.write({'product_document_ids': [Command.delete(doc.id)]})
        self.assertEqual(self.product.product_document_ids, doc)

    def test_internal_user_cannot_change_notes(self):
        with self.assertRaises(AccessError):
            self.product.with_user(self.plain_user).write(
                {'description': '<p>Hacked</p>'})
        self.assertEqual(self.product.description, '<p>Notes</p>')
        self.assertFalse(self.product.message_ids.filtered(
            lambda m: 'Internal Notes updated' in (m.body or '')))

    def test_manager_adds_and_removes_documents(self):
        product = self.product.with_user(self.manager)
        product.write({'product_document_ids': [Command.create({
            'name': 'tab.pdf', 'raw': PDF, 'res_model': 'product.template'})]})
        doc = self.product.product_document_ids
        self.assertEqual(doc.name, 'tab.pdf')
        product.write({'product_document_ids': [Command.delete(doc.id)]})
        self.assertFalse(doc.exists())
