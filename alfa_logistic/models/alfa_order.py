# -*- coding: utf-8 -*-
from odoo import api, fields, models
from odoo.exceptions import ValidationError


class AlfaOrder(models.Model):
    _name = 'alfa.order'
    _description = 'Alfa Order (Kontrak / PO)'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'name'
    _order = 'name desc'

    name = fields.Char(
        string='Nomor',
        readonly=True,
        copy=False,
        default='New',
        tracking=True,
    )
    order_type = fields.Selection(
        [('kontrak', 'Kontrak'), ('po', 'Purchase Order')],
        string='Tipe Order',
        required=True,
        default='kontrak',
        tracking=True,
    )
    customer_id = fields.Many2one(
        'alfa.customer',
        string='Customer',
        required=True,
        tracking=True,
    )
    date_order = fields.Date(
        string='Tanggal Order',
        default=fields.Date.today,
        required=True,
        tracking=True,
    )
    date_start = fields.Date(
        string='Tanggal Mulai',
        tracking=True,
    )
    date_end = fields.Date(
        string='Tanggal Berakhir',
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
    jenis_trucking_id = fields.Many2one(
        'alfa.ref.trucking',
        string='Jenis Trucking',
        tracking=True,
    )
    jenis_barang = fields.Char(string='Jenis Barang', tracking=True)
    nilai_kontrak = fields.Float(
        string='Nilai Kontrak (Rp)',
        digits=(16, 2),
        tracking=True,
    )
    state = fields.Selection(
        [
            ('draft', 'Draft'),
            ('running', 'Running'),
            ('done', 'Done'),
            ('cancel', 'Cancelled'),
        ],
        string='Status',
        default='draft',
        tracking=True,
        copy=False,
    )
    keterangan = fields.Text(string='Keterangan')
    active = fields.Boolean(default=True)

    # Smart button counts
    job_order_count = fields.Integer(
        string='Job Orders',
        compute='_compute_job_order_count',
    )
    funding_count = fields.Integer(
        string='Fundings',
        compute='_compute_funding_count',
    )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                order_type = vals.get('order_type', 'kontrak')
                seq_code = 'alfa.order.kontrak' if order_type == 'kontrak' else 'alfa.order.po'
                vals['name'] = self.env['ir.sequence'].next_by_code(seq_code) or 'New'
        return super().create(vals_list)

    @api.constrains('date_start', 'date_end')
    def _check_dates(self):
        for rec in self:
            if rec.date_start and rec.date_end and rec.date_start > rec.date_end:
                raise ValidationError('Tanggal Berakhir tidak boleh sebelum Tanggal Mulai!')

    def _compute_job_order_count(self):
        for rec in self:
            rec.job_order_count = self.env['alfa.job.order'].search_count(
                [('order_id', '=', rec.id)]
            )

    def _compute_funding_count(self):
        for rec in self:
            rec.funding_count = self.env['alfa.investor.funding'].search_count(
                [('order_id', '=', rec.id)]
            )

    def action_set_running(self):
        self.write({'state': 'running'})

    def action_set_done(self):
        self.write({'state': 'done'})

    def action_set_cancel(self):
        self.write({'state': 'cancel'})

    def action_set_draft(self):
        self.write({'state': 'draft'})

    def action_view_job_orders(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Job Orders',
            'res_model': 'alfa.job.order',
            'view_mode': 'list,form',
            'domain': [('order_id', '=', self.id)],
            'context': {'default_order_id': self.id},
        }

    def action_view_fundings(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Investor Funding',
            'res_model': 'alfa.investor.funding',
            'view_mode': 'list,form',
            'domain': [('order_id', '=', self.id)],
            'context': {'default_order_id': self.id},
        }
