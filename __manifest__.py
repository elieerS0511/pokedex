{
    'name': 'Conector PokéAPI',
    'version': '18.0.0.1',
    'summary': 'Obtener datos de Pokémon desde Odoo 18',
    'description': 'Módulo de integración con PokeAPI.co',
    'category': 'Tools',
    'author': 'ESGD',
    'depends': ['base'],
    'data': [
        'security/ir.model.access.csv',
        'wizard/pokemon_wizard_views.xml',
        'report/pokemon_report.xml',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
    'external_dependencies': {'python': ['requests']},
}
