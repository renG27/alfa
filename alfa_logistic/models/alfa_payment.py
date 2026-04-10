# -*- coding: utf-8 -*-
from odoo import api, fields, models


class AlfaPayment(models.Model):
    _name = 'alfa.payment'
    _description = 'Alfa Payment (Buku Piutang Detail)'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'name'
    _order = 'tgl_bayar desc'

    name = fields.Char(
        string='Referensi',
        readonly=True,
        copy=False,
        default='New',
        tracking=True,
    )
    invoice_id = fields.Many2one(
        'alfa.invoice',
        string='Invoice',
        required=True,
        ondelete='cascade',
        tracking=True,
    )
    customer_id = fields.Many2one(
        'alfa.customer',
        related='invoice_id.customer_id',
        store=True,
        readonly=True,
        string='Customer',
    )
    job_order_id = fields.Many2one(
        'alfa.job.order',
        related='invoice_id.job_order_id',
        store=True,
        readonly=True,
        string='Job Order',
    )
    tgl_bayar = fields.Date(
        string='Tanggal Bayar',
        default=fields.Date.today,
        required=True,
        tracking=True,
    )
    nominal_bayar = fields.Float(
        string='Nominal Bayar (Rp)',
        required=True,
        digits=(16, 2),
        tracking=True,
    )
    bukti_bayar = fields.Binary(string='Bukti Bayar')
    bukti_bayar_filename = fields.Char(string='Nama File')
    rekening_tujuan = fields.Char(string='Rekening Tujuan', tracking=True)
    keterangan = fields.Text(string='Keterangan')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('alfa.payment') or 'New'
        return super().create(vals_list)

    def write(self, vals):
        res = super().write(vals)
        # Auto update invoice payment state after payment
        for rec in self:
            if rec.invoice_id:
                rec.invoice_id.action_update_payment_state()
        return res
