# -*- coding: utf-8 -*-
from odoo import api, fields, models


class AlfaInvestor(models.Model):
    _name = 'alfa.investor'
    _description = 'Alfa Investor'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'name'
    _order = 'code asc'

    code = fields.Char(
        string='Kode Investor',
        readonly=True,
        copy=False,
        default='New',
        tracking=True,
    )
    name = fields.Char(
        string='Nama Investor',
        required=True,
        tracking=True,
    )
    user_id = fields.Many2one(
        'res.users',
        string='User Login',
        tracking=True,
        help='Relasi ke user Odoo untuk akses portal investor.',
    )
    phone = fields.Char(string='Telepon', tracking=True)
    email = fields.Char(string='Email', tracking=True)
    rekening = fields.Char(string='No. Rekening', tracking=True)
    nama_bank = fields.Char(string='Nama Bank', tracking=True)
    active = fields.Boolean(default=True)

    # Smart button counts
    funding_count = fields.Integer(
        string='Fundings',
        compute='_compute_funding_count',
    )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('code', 'New') == 'New':
                vals['code'] = self.env['ir.sequence'].next_by_code('alfa.investor') or 'New'
        return super().create(vals_list)

    def _compute_funding_count(self):
        for rec in self:
            rec.funding_count = self.env['alfa.investor.funding'].search_count(
                [('investor_id', '=', rec.id)]
            )

    def action_view_fundings(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Investor Funding',
            'res_model': 'alfa.investor.funding',
            'view_mode': 'list,form',
            'domain': [('investor_id', '=', self.id)],
            'context': {'default_investor_id': self.id},
        }

    def name_get(self):
        result = []
        for rec in self:
            name = f'[{rec.code}] {rec.name}' if rec.code and rec.code != 'New' else rec.name
            result.append((rec.id, name))
        return result
