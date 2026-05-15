import os
import sys
import json
import argparse
import locale

def get_resource_path(relative_path):
    if getattr(sys, 'frozen', False):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)

def load_messages(lang):
    locales_dir = get_resource_path('locales')
    lang_file = os.path.join(locales_dir, f'{lang}.json')
    fallback_file = os.path.join(locales_dir, 'en.json')
    
    for file_path in [lang_file, fallback_file]:
        if os.path.exists(file_path):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                continue
    return {}

def get_system_language():
    try:
        lang = os.getenv('LANG') or os.getenv('LC_ALL')
        if not lang:
            lang = locale.getdefaultlocale()[0]
        if lang and ('zh_CN' in lang or 'zh-' in lang):
            return 'zh'
    except Exception:
        pass
    return 'en'

LANG = get_system_language()
MESSAGES = load_messages(LANG)

def msg(key, **kwargs):
    text = MESSAGES.get(key, key)
    return text.format(**kwargs)

def get_config_path(filename):
    home = os.path.expanduser("~")
    claude_dir = os.path.join(home, ".claude")
    return os.path.join(claude_dir, filename)

def load_json_file(filepath):
    if not os.path.exists(filepath):
        return None
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except json.JSONDecodeError:
        return None

def save_json_file(filepath, data):
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception:
        return False

def validate_models(models):
    if not isinstance(models, list):
        return False, msg('validation_models_array')
    
    names = []
    orders = []
    
    for model in models:
        if 'name' not in model and 'order' not in model:
            return False, msg('validation_missing_field')
        
        if 'name' in model:
            if model['name'] in names:
                return False, msg('validation_duplicate_name', name=model['name'])
            names.append(model['name'])
        
        if 'order' in model:
            if not isinstance(model['order'], int):
                return False, msg('validation_order_integer', order=model['order'])
            if model['order'] in orders:
                return False, msg('validation_duplicate_order', order=model['order'])
            orders.append(model['order'])
    
    return True, ""

def find_model(models, name=None, order=None):
    for model in models:
        if name is not None and 'name' in model and model['name'] == name:
            return model
        if order is not None and 'order' in model and model['order'] == order:
            return model
    return None

def main():
    parser = argparse.ArgumentParser(description=msg('description'))
    parser.add_argument('-n', '--name', help=msg('help_name'))
    parser.add_argument('-o', '--order', type=int, help=msg('help_order'))
    parser.add_argument('input', nargs='?', help=msg('help_input'))
    
    args = parser.parse_args()
    
    name = args.name
    order = args.order
    direct_input = args.input
    
    if direct_input:
        if direct_input.isdigit():
            order = int(direct_input)
        else:
            name = direct_input
    
    if not name and order is None:
        print(msg('error_provide_input'))
        print(msg('usage'))
        print("  ccl -n <name>")
        print("  ccl -o <order>")
        print("  ccl <name_or_order>")
        sys.exit(1)
    
    config_path = get_config_path('mymodel.json')
    
    if not os.path.exists(config_path):
        print(msg('error_config_not_exist', path=config_path))
        print(msg('please_create_config'))
        print(msg('example_config'))
        print(json.dumps({
            "models": [{
                "name": "auto",
                "order": 1,
                "desc": "ark coding plan - default model",
                "model": "ark-code-latest",
                "base_url": "https://ark.cn-beijing.volces.com/api/coding",
                "token": "sk-xxxx"
            }]
        }, indent=2, ensure_ascii=False))
        sys.exit(1)
    
    config_data = load_json_file(config_path)
    
    if config_data is None:
        print(msg('error_invalid_config', path=config_path))
        sys.exit(1)
    
    if 'models' not in config_data:
        print(msg('error_missing_models', path=config_path))
        print(msg('please_update_config'))
        print(msg('example_config'))
        print(json.dumps({
            "models": [{
                "name": "auto",
                "order": 1,
                "desc": "ark coding plan - default model",
                "model": "ark-code-latest",
                "base_url": "https://ark.cn-beijing.volces.com/api/coding",
                "token": "sk-xxxx"
            }]
        }, indent=2, ensure_ascii=False))
        sys.exit(1)
    
    models = config_data['models']
    
    valid, msg_str = validate_models(models)
    if not valid:
        print(msg('error_validation_failed', msg=msg_str))
        sys.exit(1)
    
    target_model = find_model(models, name, order)
    
    if not target_model:
        print(msg('error_no_matching_model'))
        print(msg('available_models'))
        for model in sorted(models, key=lambda x: x.get('order', 999)):
            name_str = f"{msg('name_label')}: {model.get('name', '-')}"
            order_str = f"{msg('order_label')}: {model.get('order', '-')}"
            desc_str = f"{msg('desc_label')}: {model.get('desc', '-')}"
            print(f"  - {name_str}, {order_str}, {desc_str}")
        sys.exit(1)
    
    settings_path = get_config_path('settings.json')
    settings_data = load_json_file(settings_path)
    
    if settings_data is None:
        settings_data = {}
    
    if 'env' not in settings_data:
        settings_data['env'] = {}
    
    changes = []
    
    if 'model' in target_model:
        old_value = settings_data['env'].get('ANTHROPIC_MODEL', '')
        settings_data['env']['ANTHROPIC_MODEL'] = target_model['model']
        changes.append(f"ANTHROPIC_MODEL: {old_value} -> {target_model['model']}")
    
    if 'base_url' in target_model:
        old_value = settings_data['env'].get('ANTHROPIC_BASE_URL', '')
        settings_data['env']['ANTHROPIC_BASE_URL'] = target_model['base_url']
        changes.append(f"ANTHROPIC_BASE_URL: {old_value} -> {target_model['base_url']}")
    
    if 'token' in target_model:
        old_value = settings_data['env'].get('ANTHROPIC_AUTH_TOKEN', '')
        settings_data['env']['ANTHROPIC_AUTH_TOKEN'] = target_model['token']
        masked_old = '***' if old_value else ''
        masked_new = '***' if target_model['token'] else ''
        changes.append(f"ANTHROPIC_AUTH_TOKEN: {masked_old} -> {masked_new}")
    
    if save_json_file(settings_path, settings_data):
        print(msg('success_switched', name=target_model.get('name', '')))
        if 'desc' in target_model:
            print(f"{msg('description_label')}: {target_model['desc']}")
        print(msg('changes_made'))
        for change in changes:
            print(f"  - {change}")
    else:
        print(msg('error_write_failed', path=settings_path))
        sys.exit(1)

if __name__ == '__main__':
    main()