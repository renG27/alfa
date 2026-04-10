# -*- coding: utf-8 -*-
from odoo import api, fields, models
from odoo.exceptions import ValidationError
from datetime import timedelta


class AlfaJobOrder(models.Model):
    _name = 'alfa.job.order'
    _description = 'Alfa Job Order'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'name'
    _order = 'name desc'

    name = fields.Char(
        string='Kode Job Order',
        readonly=True,
        copy=False,
        default='New',
        tracking=True,
    )
    order_id = fields.Many2one(
        'alfa.order',
        string='Kontrak / PO',
        required=True,
        domain=[('state', '=', 'running')],
        tracking=True,
    )
    customer_id = fields.Many2one(
        'alfa.customer',
        string='Customer',
        related='order_id.customer_id',
        store=True,
        readonly=True,
    )
    order_type = fields.Selection(
        related='order_id.order_type',
        store=True,
        readonly=True,
    )
    tgl_rencana_muat = fields.Date(
        string='Rencana Muat',
        tracking=True,
    )
    tgl_muat = fields.Date(
        string='Tanggal Muat',
        tracking=True,
    )
    jenis_trucking_id = fields.Many2one(
        'alfa.ref.trucking',
        string='Jenis Trucking',
        tracking=True,
    )
    lokasi_muat_id = fields.Many2one(
        'alfa.ref.lokasi',
        string='Lokasi Muat',
        tracking=True,
    )
    lokasi_tujuan_id = fields.Many2one(
        'alfa.ref.lokasi',
        string='Lokasi Tujuan',
        tracking=True,
    )
    durasi = fields.Integer(
        string='Durasi (Hari)',
        default=1,
        tracking=True,
    )
    estimasi_tgl_tujuan = fields.Date(
        string='Estimasi Tiba',
        compute='_compute_estimasi_tgl_tujuan',
        store=True,
        readonly=False,
        tracking=True,
    )
    jenis_barang = fields.Char(string='Jenis Barang', tracking=True)
    surat_jalan_file = fields.Binary(string='File Surat Jalan')
    surat_jalan_filename = fields.Char(string='Nama File SJ')
    state = fields.Selection(
        [
            ('draft', 'Draft'),
            ('confirmed', 'Confirmed'),
            ('on_progress', 'On Progress'),
            ('done', 'Done'),
            ('cancel', 'Cancelled'),
        ],
        string='Status',
        default='draft',
        tracking=True,
        copy=False,
    )
    keterangan = fields.Text(string='Keterangan')

    # Smart button counts
    surat_jalan_count = fields.Integer(
        string='Surat Jalan',
        compute='_compute_surat_jalan_count',
    )
    invoice_count = fields.Integer(
        string='Invoice',
        compute='_compute_invoice_count',
    )
    voucher_count = fields.Integer(
        string='Voucher Biaya',
        compute='_compute_voucher_count',
    )

    @api.depends('tgl_muat', 'durasi')
    def _compute_estimasi_tgl_tujuan(self):
        for rec in self:
            if rec.tgl_muat and rec.durasi:
                rec.estimasi_tgl_tujuan = rec.tgl_muat + timedelta(days=rec.durasi)
            else:
                rec.estimasi_tgl_tujuan = False

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                order_id = vals.get('order_id')
                if order_id:
                    order = self.env['alfa.order'].browse(order_id)
                    customer_code = order.customer_id.code or 'CUST'
                    order_name = order.name or 'ORD'
                    vals['name'] = f'{order_name}/{customer_code}'
        return super().create(vals_list)

    def _compute_surat_jalan_count(self):
        for rec in self:
            rec.surat_jalan_count = self.env['alfa.surat.jalan'].search_count(
                [('job_order_id', '=', rec.id)]
            )

    def _compute_invoice_count(self):
        for rec in self:
            rec.invoice_count = self.env['alfa.invoice'].search_count(
                [('job_order_id', '=', rec.id)]
            )

    def _compute_voucher_count(self):
        for rec in self:
            rec.voucher_count = self.env['alfa.voucher.biaya'].search_count(
                [('job_order_id', '=', rec.id)]
            )

    def action_confirm(self):
        self.write({'state': 'confirmed'})

    def action_on_progress(self):
        self.write({'state': 'on_progress'})

    def action_done(self):
        self.write({'state': 'done'})

    def action_cancel(self):
        self.write({'state': 'cancel'})

    def action_draft(self):
        self.write({'state': 'draft'})

    def action_view_surat_jalan(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Surat Jalan',
            'res_model': 'alfa.surat.jalan',
            'view_mode': 'list,form',
            'domain': [('job_order_id', '=', self.id)],
            'context': {'default_job_order_id': self.id},
        }

    def action_view_invoices(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Invoice',
            'res_model': 'alfa.invoice',
            'view_mode': 'list,form',
            'domain': [('job_order_id', '=', self.id)],
            'context': {'default_job_order_id': self.id},
        }

    def action_view_vouchers(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Voucher Biaya',
            'res_model': 'alfa.voucher.biaya',
            'view_mode': 'list,form',
            'domain': [('job_order_id', '=', self.id)],
            'context': {'default_job_order_id': self.id},
        }
