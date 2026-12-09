{
    'name': 'Serichai Project Weekly AI Summary',
    'summary': 'Weekly AI-analysed project status email to selected recipients',
    'version': '19.0.1.0.0',
    'category': 'Services/Project',
    'license': 'LGPL-3',
    'author': 'Serichai',
    'depends': ['project', 'mail', 'serichai_ai_connector'],
    'data': [
        'data/ai_tool_data.xml',
        'data/mail_template_data.xml',
        'data/ir_cron_data.xml',
        'views/project_project_views.xml',
        'views/project_task_views.xml',
        'views/res_config_settings_views.xml',
    ],
    'installable': True,
}
