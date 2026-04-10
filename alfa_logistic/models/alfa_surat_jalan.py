# -*- coding: utf-8 -*-
from odoo import api, fields, models


class AlfaSuratJalan(models.Model):
    _name = 'alfa.surat.jalan'
    _description = 'Alfa Surat Jalan'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'name'
    _order = 'name desc'

    name = fields.Char(
        string='Nomor Surat Jalan',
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
    lokasi_muat_id = fields.Many2one(
        'alfa.ref.lokasi',
        related='job_order_id.lokasi_muat_id',
        store=True,
        readonly=True,
        string='Lokasi Muat',
    )
    lokasi_tujuan_id = fields.Many2one(
        'alfa.ref.lokasi',
        related='job_order_id.lokasi_tujuan_id',
        store=True,
        readonly=True,
        string='Lokasi Tujuan',
    )
    driver_name = fields.Char(
        string='Nama Supir',
        required=True,
        tracking=True,
    )
    nopol = fields.Char(
        string='No. Polisi',
        required=True,
        tracking=True,
    )
    jenis_trucking_id = fields.Many2one(
        'alfa.ref.trucking',
        string='Jenis Trucking',
        related='job_order_id.jenis_trucking_id',
        store=True,
        readonly=True,
    )
    jenis_barang = fields.Char(
        string='Jenis Barang',
        related='job_order_id.jenis_barang',
        store=True,
        readonly=True,
    )
    tgl_berangkat = fields.Date(
        string='Tanggal Berangkat',
        required=True,
        tracking=True,
    )
    tgl_tiba = fields.Date(
        string='Tanggal Tiba',
        tracking=True,
    )
    status = fields.Selection(
        [
            ('draft', 'Draft'),
            ('jalan', 'Dalam Perjalanan'),
            ('sampai', 'Sudah Sampai'),
            ('kembali', 'Kembali'),
        ],
        string='Status',
        default='draft',
        tracking=True,
        copy=False,
    )
    keterangan = fields.Text(string='Keterangan')
    file_sj = fields.Binary(string='File SJ')
    file_sj_filename = fields.Char(string='Nama File SJ')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                job_order_id = vals.get('job_order_id')
                if job_order_id:
                    job_order = self.env['alfa.job.order'].browse(job_order_id)
                    count = self.search_count([('job_order_id', '=', job_order_id)])
                    suffix = str(count + 1).zfill(2)
                    vals['name'] = f'SJ/{job_order.name}-{suffix}'
        return super().create(vals_list)

    def action_set_jalan(self):
        self.write({'status': 'jalan'})
        # Update Job Order to On Progress
        for rec in self:
            if rec.job_order_id.state == 'confirmed':
                rec.job_order_id.action_on_progress()

    def action_set_sampai(self):
        self.write({
            'status': 'sampai',
            'tgl_tiba': fields.Date.today(),
        })

    def action_set_kembali(self):
        self.write({'status': 'kembali'})

    def action_draft(self):
        self.write({'status': 'draft'})
