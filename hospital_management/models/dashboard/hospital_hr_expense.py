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
    x_total_amount = fields.Float(string='Total (₹)')

    @api.onchange('x_total_amount')
    def _onchange_x_total_amount(self):
        for rec in self:
            rec.total_amount_currency = rec.x_total_amount
            rec.total_amount = rec.x_total_amount

    @api.model_create_multi
    def create(self, vals_list):
        default_product = self.env['product.product'].sudo().search([('can_be_expensed', '=', True)], limit=1)
        for vals in vals_list:
            if not vals.get('product_id') and default_product:
                vals['product_id'] = default_product.id
            if 'x_total_amount' in vals and vals['x_total_amount']:
                vals.setdefault('total_amount_currency', vals['x_total_amount'])
                vals.setdefault('total_amount', vals['x_total_amount'])
        return super().create(vals_list)

    def write(self, vals):
        if 'x_total_amount' in vals:
            vals = dict(vals)
            vals['total_amount_currency'] = vals['x_total_amount']
            vals['total_amount'] = vals['x_total_amount']
        return super().write(vals)


class HrExpenseSplit(models.TransientModel):
    _inherit = 'hr.expense.split'

    x_category_text = fields.Char(string='Category')

    def _get_values(self):
        vals = super()._get_values()
        vals['x_category_text'] = self.x_category_text or self.expense_id.x_category_text
        return vals
