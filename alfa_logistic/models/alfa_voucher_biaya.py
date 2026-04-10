# -*- coding: utf-8 -*-
from odoo import api, fields, models


class AlfaVoucherBiaya(models.Model):
    _name = 'alfa.voucher.biaya'
    _description = 'Alfa Voucher Biaya'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'name'
    _order = 'name desc'

    name = fields.Char(
        string='Nomor Voucher',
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
    jenis_biaya_id = fields.Many2one(
        'alfa.ref.biaya',
        string='Jenis Biaya',
        tracking=True,
    )
    nominal = fields.Float(
        string='Nominal (Rp)',
        required=True,
        digits=(16, 2),
        tracking=True,
    )
    nominal_realisasi = fields.Float(
        string='Realisasi (Rp)',
        digits=(16, 2),
        tracking=True,
    )
    selisih = fields.Float(
        string='Selisih',
        compute='_compute_selisih',
        store=True,
        digits=(16, 2),
    )
    tgl_pengajuan = fields.Date(
        string='Tanggal Pengajuan',
        default=fields.Date.today,
        tracking=True,
    )
    tgl_approve = fields.Date(
        string='Tanggal Approve',
        tracking=True,
    )
    tgl_bayar = fields.Date(
        string='Tanggal Bayar',
        tracking=True,
    )
    approved_by = fields.Many2one(
        'res.users',
        string='Disetujui Oleh',
        readonly=True,
        tracking=True,
    )
    bukti_bayar = fields.Binary(string='Bukti Bayar')
    bukti_bayar_filename = fields.Char(string='Nama File')
    keterangan = fields.Text(string='Keterangan')
    state = fields.Selection(
        [
            ('draft', 'Draft'),
            ('submitted', 'Submitted'),
            ('approved', 'Approved'),
            ('paid', 'Paid'),
            ('rejected', 'Rejected'),
        ],
        string='Status',
        default='draft',
        tracking=True,
        copy=False,
    )

    @api.depends('nominal', 'nominal_realisasi')
    def _compute_selisih(self):
        for rec in self:
            rec.selisih = rec.nominal - rec.nominal_realisasi

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('alfa.voucher.biaya') or 'New'
        return super().create(vals_list)

    def action_submit(self):
        self.write({'state': 'submitted'})

    def action_approve(self):
        self.write({
            'state': 'approved',
            'tgl_approve': fields.Date.today(),
            'approved_by': self.env.user.id,
        })

    def action_pay(self):
        self.write({
            'state': 'paid',
            'tgl_bayar': fields.Date.today(),
        })

    def action_reject(self):
        self.write({'state': 'rejected'})

    def action_draft(self):
        self.write({'state': 'draft'})
