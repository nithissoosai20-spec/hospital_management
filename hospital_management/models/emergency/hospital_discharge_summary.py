from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class HospitalDischargeSummary(models.Model):
    _name = 'hospital.discharge.summary'
    _description = 'Discharge Summary'
    _order = 'discharge_date desc, id desc'

    name = fields.Char(
        string='Discharge No.',
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _('New'),
        index=True
    )
    emergency_id = fields.Many2one('hospital.emergency.treatment', string='Emergency Record', readonly=True)
    patient_id = fields.Many2one('hospital.patient', string='Patient')
    patient_name = fields.Char(string='Patient Name', required=True)
    age = fields.Integer(string='Age')
    gender = fields.Selection([
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other')
    ], string='Gender', default='male')
    phone = fields.Char(string='Phone Number')

    admission_date = fields.Datetime(string='Admission Date')
    discharge_date = fields.Datetime(string='Discharge Date', default=fields.Datetime.now)
    doctor_id = fields.Many2one('hospital.user', string='Attending Doctor', domain=[('role_id.name', 'ilike', 'Doctor')])

    chief_complaint = fields.Text(string='Chief Complaint')
    diagnosis = fields.Text(string='Final Diagnosis')
    treatment_given = fields.Text(string='Treatment & Procedures Given')

    condition_at_discharge = fields.Selection([
        ('stable', 'Stable'),
        ('improved', 'Improved'),
        ('critical', 'Critical'),
        ('referred', 'Referred to Higher Center')
    ], string='Condition at Discharge', default='stable')
    medications_on_discharge = fields.Text(string='Discharge Medications')
    follow_up_date = fields.Date(string='Follow-up Date')
    follow_up_instructions = fields.Text(string='Follow-up Instructions')

    state = fields.Selection([
        ('draft', 'Draft'),
        ('completed', 'Discharged')
    ], string='Status', default='draft', copy=False)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('name') or vals['name'] == _('New'):
                vals['name'] = _('DS/') + str(self.env['hospital.discharge.summary'].search_count([]) + 1).zfill(4)
        return super().create(vals_list)

    def action_complete_discharge(self):
        for rec in self:
            if not rec.patient_name or not rec.patient_name.strip():
                raise ValidationError(_("Please enter Patient Name before completing discharge."))
            rec.state = 'completed'
            if rec.emergency_id:
                rec.emergency_id.state = 'discharged'

    def action_close(self):
        action = self.env['ir.actions.act_window']._for_xml_id('hospital_management.action_hospital_emergency_treatment')
        action['target'] = 'main'
        return action
