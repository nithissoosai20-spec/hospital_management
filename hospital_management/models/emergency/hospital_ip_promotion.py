from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class HospitalIpPromotion(models.Model):
    _name = 'hospital.ip.promotion'
    _description = 'IP Promotion (Inpatient Admission)'
    _order = 'promotion_date desc, id desc'

    name = fields.Char(
        string='IP Promotion Code',
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _('New'),
        index=True
    )
    active = fields.Boolean(string='Active', default=True)

    emergency_id = fields.Many2one(
        'hospital.emergency.treatment',
        string='Emergency Record'
    )
    patient_id = fields.Many2one(
        'hospital.patient',
        string='Patient'
    )
    patient_name = fields.Char(string='Patient Name', required=True)
    age = fields.Integer(string='Age')
    gender = fields.Selection([
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other')
    ], string='Gender', default='male')
    phone = fields.Char(string='Phone Number')

    promotion_date = fields.Datetime(
        string='Promotion Date & Time',
        default=fields.Datetime.now
    )
    department_id = fields.Many2one('hospital.department', string='Department')
    doctor_id = fields.Many2one('hospital.user', string='Admitting Doctor', domain=[('role_id.name', 'ilike', 'Doctor')])

    ward_type = fields.Selection([
        ('general', 'General Ward'),
        ('semi_private', 'Semi-Private'),
        ('private', 'Private Room'),
        ('icu', 'ICU'),
        ('nicu', 'NICU')
    ], string='Ward / Room Type', default='general', required=True)
    bed_no = fields.Char(string='Bed / Room No.')

    notes = fields.Text(string='Admission Notes')
    charge_line_ids = fields.One2many(
        'hospital.ip.promotion.line',
        'promotion_id',
        string='Treatment & Charges'
    )
    total_charges = fields.Float(
        string='Total IP Charges',
        compute='_compute_total_charges',
        store=True
    )
    state = fields.Selection([
        ('draft', 'Pending Promotion'),
        ('promoted', 'Admitted to IP'),
        ('cancelled', 'Cancelled')
    ], string='Status', default='draft', copy=False)

    @api.depends('charge_line_ids.subtotal')
    def _compute_total_charges(self):
        for rec in self:
            rec.total_charges = sum(rec.charge_line_ids.mapped('subtotal'))

    @api.onchange('emergency_id')
    def _onchange_emergency_id(self):
        if self.emergency_id:
            self.patient_id = self.emergency_id.patient_id
            self.patient_name = self.emergency_id.patient_name
            self.age = self.emergency_id.age
            self.gender = self.emergency_id.gender or 'male'
            self.phone = self.emergency_id.phone

    @api.onchange('patient_id')
    def _onchange_patient_id(self):
        if self.patient_id:
            self.patient_name = self.patient_id.name
            self.age = self.patient_id.age
            self.gender = self.patient_id.gender or 'male'
            self.phone = self.patient_id.phone

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('name') or vals['name'] == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code('hospital.ip.promotion') or _('IP/' + str(self.env['hospital.ip.promotion'].search_count([]) + 1).zfill(4))
        return super().create(vals_list)

    def action_promote_to_ip(self):
        for rec in self:
            if not rec.patient_name or not rec.patient_name.strip():
                raise ValidationError(_("Please enter Patient Name before promoting to IP."))
            rec.state = 'promoted'
            if rec.emergency_id:
                rec.emergency_id.state = 'admitted'

    def action_cancel(self):
        self.write({'state': 'cancelled'})

    def action_close(self):
        action = self.env['ir.actions.act_window']._for_xml_id('hospital_management.action_hospital_ip_promotion')
        action['target'] = 'main'
        return action


class HospitalIpPromotionLine(models.Model):
    _name = 'hospital.ip.promotion.line'
    _description = 'IP Promotion Treatment & Charge Line'
    _order = 'charge_date desc, id desc'

    promotion_id = fields.Many2one('hospital.ip.promotion', string='IP Promotion', required=True, ondelete='cascade')
    charge_date = fields.Date(string='Date', default=fields.Date.context_today, required=True)
    category = fields.Selection([
        ('bed', 'Bed'),
        ('housekeeping', 'Housekeeping'),
        ('nursing', 'Nursing'),
        ('medicines', 'Medicines'),
        ('entrance', 'Entrance Fee'),
        ('doctor_fees', 'Doctor Fees'),
        ('lab', 'Lab / Diagnostic'),
        ('other', 'Other'),
    ], string='Category', default='bed', required=True)
    description = fields.Char(string='Description', required=True)
    qty = fields.Float(string='Qty / Days', default=1.0)
    unit_price = fields.Float(string='Rate')
    subtotal = fields.Float(string='Amount', compute='_compute_subtotal', store=True)

    @api.depends('qty', 'unit_price')
    def _compute_subtotal(self):
        for line in self:
            line.subtotal = (line.qty or 0.0) * (line.unit_price or 0.0)
