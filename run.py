import os

from app import create_app

app = create_app()

if __name__ == '__main__':
    if os.environ.get("WERKZEUG_RUN_MAIN") == "true" or os.environ.get("FLASK_DEBUG") != "1":
        print("\n=== DAFTAR ENDPOINT SCHEMA MARSHMALLOW TERSEDIA ===")
        for rule in app.url_map.iter_rules():
            if rule.endpoint != 'static':
                methods = ','.join(sorted(rule.methods - {'HEAD', 'OPTIONS'}))
                print(f"[{methods}] http://127.0.0.1:5000{rule.rule}")
        print("==================================================\n")

    app.run()
