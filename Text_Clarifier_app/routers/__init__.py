from .ping import router as ping_router
from .register import router as register_router
from .login import router as login_router
from .user_page import router as user_router
from .logout import router as logout_router
from .delete_account import router as delete_account_router

all_routers = [
ping_router,
register_router,
login_router,
user_router,
logout_router,
delete_account_router,


]

