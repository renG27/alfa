# -*- coding: utf-8 -*-
from odoo import api, fields, models


class AlfaBiayaModal(models.Model):
    _name = 'alfa.biaya.modal'
    _description = 'Biaya Modal'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'name'
    _order = 'id desc'

    name = fields.Char(
        string='Nama / Keterangan',
        required=True,
        tracking=True,
    )
    customer_id = fields.Many2one(
        'alfa.customer',
        string='Customer',
        required=True,
        tracking=True,
    )
    lokasi_muat_id = fields.Many2one(
        'alfa.ref.lokasi',
        string='Lokasi Muat',
        required=True,
        tracking=True,
    )
    lokasi_tujuan_id = fields.Many2one(
        'alfa.ref.lokasi',
        string='Lokasi Tujuan',
        required=True,
        tracking=True,
    )
    durasi_hari = fields.Integer(
        string='Durasi (Hari)',
        default=1,
        tracking=True,
    )
    jenis_trucking_id = fields.Many2one(
        'alfa.ref.trucking',
        string='Jenis Trucking',
        tracking=True,
    )
    jenis_barang = fields.Char(
        string='Jenis Barang',
        tracking=True,
    )
    total_biaya = fields.Float(
        string='Total Biaya',
        compute='_compute_total_biaya',
        store=True,
        digits=(16, 2),
    )
    detail_ids = fields.One2many(
        'alfa.biaya.modal.line',
        'biaya_modal_id',
        string='Detail Biaya',
    )
    active = fields.Boolean(default=True)
    keterangan = fields.Text(string='Keterangan')

    @api.depends('detail_ids.nilai')
    def _compute_total_biaya(self):
        for rec in self:
            rec.total_biaya = sum(rec.detail_ids.mapped('nilai'))


class AlfaBiayaModalLine(models.Model):
    _name = 'alfa.biaya.modal.line'
    _description = 'Detail Biaya Modal'
    _order = 'sequence asc'

    sequence = fields.Integer(default=10)
    biaya_modal_id = fields.Many2one(
        'alfa.biaya.modal',
        string='Biaya Modal',
        required=True,
        ondelete='cascade',
    )
    jenis_biaya_id = fields.Many2one(
        'alfa.ref.biaya',
        string='Jenis Biaya',
        required=True,
    )
    nilai = fields.Float(
        string='Nilai (Rp)',
        required=True,
        digits=(16, 2),
    )
    keterangan = fields.Char(string='Keterangan')
