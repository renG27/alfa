# -*- coding: utf-8 -*-
from odoo import api, fields, models


class AlfaInvoice(models.Model):
    _name = 'alfa.invoice'
    _description = 'Alfa Invoice'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'name'
    _order = 'name desc'

    name = fields.Char(
        string='Nomor Invoice',
        readonly=True,
        copy=False,
        default='New',
        tracking=True,
    )
    job_order_id = fields.Many2one(
        'alfa.job.order',
        string='Job Order',
        required=True,
        tracking=True,
    )
    customer_id = fields.Many2one(
        'alfa.customer',
        related='job_order_id.customer_id',
        store=True,
        readonly=True,
        string='Customer',
    )
    order_id = fields.Many2one(
        'alfa.order',
        related='job_order_id.order_id',
        store=True,
        readonly=True,
        string='Kontrak / PO',
    )
    nominal = fields.Float(
        string='Nominal (Rp)',
        required=True,
        digits=(16, 2),
        tracking=True,
    )
    tgl_kirim_invoice = fields.Date(
        string='Tanggal Kirim Invoice',
        tracking=True,
    )
    tgl_terima_sj = fields.Date(
        string='Tanggal Terima SJ',
        tracking=True,
    )
    tgl_kirim_sj = fields.Date(
        string='Tanggal Kirim SJ',
        tracking=True,
    )
    tgl_jatuh_tempo = fields.Date(
        string='Jatuh Tempo',
        tracking=True,
    )
    state = fields.Selection(
        [
            ('draft', 'Draft'),
            ('sent', 'Sent'),
            ('unpaid', 'Unpaid'),
            ('partial', 'Partial'),
            ('paid', 'Paid'),
            ('cancel', 'Cancelled'),
        ],
        string='Status',
        default='draft',
        tracking=True,
        copy=False,
    )
    # Payment info
    payment_ids = fields.One2many(
        'alfa.payment',
        'invoice_id',
        string='Pembayaran',
    )
    total_bayar = fields.Float(
        string='Total Dibayar',
        compute='_compute_total_bayar',
        store=True,
        digits=(16, 2),
    )
    sisa_bayar = fields.Float(
        string='Sisa Tagihan',
        compute='_compute_total_bayar',
        store=True,
        digits=(16, 2),
    )
    keterangan = fields.Text(string='Keterangan')
    file_invoice = fields.Binary(string='File Invoice')
    file_invoice_filename = fields.Char(string='Nama File Invoice')

    @api.depends('payment_ids.nominal_bayar', 'nominal')
    def _compute_total_bayar(self):
        for rec in self:
            total = sum(rec.payment_ids.mapped('nominal_bayar'))
            rec.total_bayar = total
            rec.sisa_bayar = rec.nominal - total

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                job_order_id = vals.get('job_order_id')
                if job_order_id:
                    job_order = self.env['alfa.job.order'].browse(job_order_id)
                    # Count existing invoices for this job order
                    count = self.search_count([('job_order_id', '=', job_order_id)])
                    suffix = str(count + 1).zfill(2)
                    vals['name'] = f'INV/{job_order.name}-{suffix}'
        return super().create(vals_list)

    def action_send(self):
        self.write({'state': 'sent'})

    def action_set_unpaid(self):
        self.write({'state': 'unpaid'})

    def action_set_paid(self):
        self.write({'state': 'paid'})

    def action_cancel(self):
        self.write({'state': 'cancel'})

    def action_draft(self):
        self.write({'state': 'draft'})

    def action_update_payment_state(self):
        """Auto-update state based on payments."""
        for rec in self:
            if rec.total_bayar <= 0:
                continue
            elif rec.sisa_bayar <= 0:
                rec.state = 'paid'
            else:
                rec.state = 'partial'
