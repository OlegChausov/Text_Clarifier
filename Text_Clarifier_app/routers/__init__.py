from .ping import router as ping_router
from .register import router as register_router
from .login import router as login_router
from .user import router as user_router


all_routers = [
ping_router,
register_router,
login_router,
user_router,


]

