# -*- coding: utf-8 -*-
from odoo import fields, models


class AlfaRefTrucking(models.Model):
    _name = 'alfa.ref.trucking'
    _description = 'Referensi Jenis Trucking'
    _order = 'name asc'

    name = fields.Char(string='Jenis Trucking', required=True)
    kode = fields.Char(string='Kode')
    kapasitas = fields.Char(string='Kapasitas')
    active = fields.Boolean(default=True)
    keterangan = fields.Text(string='Keterangan')


class AlfaRefBiaya(models.Model):
    _name = 'alfa.ref.biaya'
    _description = 'Referensi Jenis Biaya'
    _order = 'name asc'

    name = fields.Char(string='Jenis Biaya', required=True)
    kode = fields.Char(string='Kode')
    active = fields.Boolean(default=True)
    keterangan = fields.Text(string='Keterangan')


class AlfaRefLokasi(models.Model):
    _name = 'alfa.ref.lokasi'
    _description = 'Referensi Lokasi'
    _order = 'name asc'

    name = fields.Char(string='Nama Lokasi', required=True)
    kode = fields.Char(string='Kode')
    kota = fields.Char(string='Kota')
    provinsi = fields.Char(string='Provinsi')
    active = fields.Boolean(default=True)
    keterangan = fields.Text(string='Keterangan')
