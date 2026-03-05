from .start import register_start
from .deadlines import register_deadlines

def register_handlers(application):
    register_start(application)
    register_deadlines(application)
