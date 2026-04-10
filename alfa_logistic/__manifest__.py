# -*- coding: utf-8 -*-
{
    'name': 'Alfa Logistic',
    'version': '18.0.1.0.0',
    'summary': 'Custom Logistic Management System for Alfa',
    'description': """
        Alfa Logistic Module
        ====================
        Complete logistic management system including:
        - Master Data (Customer, Investor, References)
        - Marketing (Biaya Modal, Kontrak/PO, Job Order)
        - Finance (Investor Funding, Invoice, Payment)
        - Operation (Voucher Biaya, Surat Jalan)
    """,
    'author': 'Alfa Logistic',
    'category': 'Logistics',
    'depends': ['base', 'mail'],
    'data': [
        # Security
        'security/security.xml',
        'security/ir.model.access.csv',
        # Data (Sequences)
        'data/ir_sequence_data.xml',
        # Views - Master Data
        'views/alfa_customer_views.xml',
        'views/alfa_investor_views.xml',
        'views/alfa_ref_views.xml',
        # Views - Marketing
        'views/alfa_biaya_modal_views.xml',
        'views/alfa_order_views.xml',
        'views/alfa_job_order_views.xml',
        # Views - Finance
        'views/alfa_investor_funding_views.xml',
        'views/alfa_invoice_views.xml',
        'views/alfa_payment_views.xml',
        # Views - Operation
        'views/alfa_voucher_biaya_views.xml',
        'views/alfa_surat_jalan_views.xml',
        # Menu
        'views/menu_views.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
}
