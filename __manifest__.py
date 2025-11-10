# -*- coding: utf-8 -*-
{
    "name": "strategimmo2",
    "summary": """Personnalisation de Flectra pour Strategimmo""",
    "author": "Uplinkteam",
    "website": "http://uplinkteam.com",
    "application": False,
    "installable": True,
    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/14.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    "category": 'Customizations',
    "version": '0.1',
    # any module necessary for this one to work correctly
    "depends": ['base', 'crm', 'contacts', 'website', 'mail', 'mass_mailing', 'link_tracker'],
    "external_dependencies": {
        'python': ['bs4'],
    },
    # always loaded
    "data": [
        'security/ir.model.access.csv',
        'views/views.xml',
        'views/templates.xml',
        'views/templates2.xml',
        'views/sector_views.xml',
        'views/res_config_settings_views.xml',
        'views/lead_analysis_views.xml',
        'views/vendor_view.xml',
        'views/mailing_followup_views.xml',
        'views/mailing_mailing_views.xml',
    ],
    # only loaded in demonstration mode
    "demo": [
        'demo/demo.xml',
    ],
}
