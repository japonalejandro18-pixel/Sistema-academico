import os

# Gunicorn carga esta configuración automáticamente desde gunicorn.conf.py.
bind = f"0.0.0.0:{os.environ.get('PORT', '8000')}"
workers = 2
