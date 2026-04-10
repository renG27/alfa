# -*- coding: utf-8 -*-
from odoo import api, fields, models


class AlfaInvestorFunding(models.Model):
    _name = 'alfa.investor.funding'
    _description = 'Alfa Investor Funding'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'name'
    _order = 'tgl_transfer desc'

    name = fields.Char(
        string='Referensi',
        readonly=True,
        copy=False,
        default='New',
        tracking=True,
    )
    order_id = fields.Many2one(
        'alfa.order',
        string='Kontrak / PO',
        required=True,
        tracking=True,
    )
    customer_id = fields.Many2one(
        'alfa.customer',
        related='order_id.customer_id',
        store=True,
        readonly=True,
        string='Customer',
    )
    investor_id = fields.Many2one(
        'alfa.investor',
        string='Investor',
        required=True,
        tracking=True,
    )
    nominal = fields.Float(
        string='Nominal (Rp)',
        required=True,
        digits=(16, 2),
        tracking=True,
    )
    tgl_transfer = fields.Date(
        string='Tanggal Transfer',
        default=fields.Date.today,
        required=True,
        tracking=True,
    )
    rekening_pemasukan = fields.Char(
        string='Rekening Pemasukan',
        tracking=True,
    )
    bukti_transfer = fields.Binary(string='Bukti Transfer')
    bukti_transfer_filename = fields.Char(string='Nama File')
    tgl_jatuh_tempo = fields.Date(
        string='Jatuh Tempo',
        required=True,
        tracking=True,
    )
    state = fields.Selection(
        [
            ('draft', 'Draft'),
            ('confirmed', 'Confirmed'),
            ('returned', 'Returned'),
        ],
        string='Status',
        default='draft',
        tracking=True,
        copy=False,
    )
    keterangan = fields.Text(string='Keterangan')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('alfa.investor.funding') or 'New'
        return super().create(vals_list)

    def action_confirm(self):
        self.write({'state': 'confirmed'})

    def action_returned(self):
        self.write({'state': 'returned'})

    def action_draft(self):
        self.write({'state': 'draft'})
