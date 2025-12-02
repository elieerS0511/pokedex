{
    'name': 'Conector PokéAPI',
    'version': '18.0.0.1',
    'summary': 'Obtener datos de Pokémon desde Odoo 18',
    'description': 'Módulo de integración con PokeAPI.co',
    'category': 'Tools',
    'author': 'ESGD',
    'depends': ['base'],
    'data': [
        'data/ir_model_data.xml',
        'wizard/pokemon_wizard_views.xml',
        'report/pokemon_report.xml',
        'security/ir.model.access.csv',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
    'external_dependencies': {'python': ['requests']},
}
