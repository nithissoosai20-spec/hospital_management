from odoo import models, fields, api


class HrExpense(models.Model):
    _inherit = 'hr.expense'

    @api.model
    def _default_inr_currency(self):
        return self.env.ref('base.INR', raise_if_not_found=False) or self.env.company.currency_id

    currency_id = fields.Many2one(
        'res.currency',
        default=_default_inr_currency,
    )
    x_category_text = fields.Char(string='Category')
    x_tax_text = fields.Char(string='Included Taxes')
