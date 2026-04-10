# -*- coding: utf-8 -*-
from odoo import api, fields, models


class AlfaCustomer(models.Model):
    _name = 'alfa.customer'
    _description = 'Alfa Customer'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'name'
    _order = 'code asc'

    code = fields.Char(
        string='Kode Customer',
        readonly=True,
        copy=False,
        default='New',
        tracking=True,
    )
    name = fields.Char(
        string='Nama Customer',
        required=True,
        tracking=True,
    )
    npwp = fields.Char(
        string='NPWP',
        tracking=True,
    )
    street = fields.Char(
        string='Alamat',
        tracking=True,
    )
    contact_person = fields.Char(
        string='Contact Person',
        tracking=True,
    )
    email_invoice = fields.Char(
        string='Email Invoice',
        tracking=True,
    )
    phone_invoice = fields.Char(
        string='Telepon Invoice',
        tracking=True,
    )
    active = fields.Boolean(default=True)

    # Smart button counts
    order_count = fields.Integer(
        string='Orders',
        compute='_compute_order_count',
    )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('code', 'New') == 'New':
                vals['code'] = self.env['ir.sequence'].next_by_code('alfa.customer') or 'New'
        return super().create(vals_list)

    def _compute_order_count(self):
        for rec in self:
            rec.order_count = self.env['alfa.order'].search_count([('customer_id', '=', rec.id)])

    def action_view_orders(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Orders',
            'res_model': 'alfa.order',
            'view_mode': 'list,form',
            'domain': [('customer_id', '=', self.id)],
            'context': {'default_customer_id': self.id},
        }

    def name_get(self):
        result = []
        for rec in self:
            name = f'[{rec.code}] {rec.name}' if rec.code and rec.code != 'New' else rec.name
            result.append((rec.id, name))
        return result
