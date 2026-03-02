{
    'name': 'Custom Website Export',
    'version': '1.0',
    'category': 'Website',
    'summary': 'Exported website from database to module.',
    'depends': ['website', 'website_sale'],
    'data': [
        'data/website_data.xml',
        'views/website_templates.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}
