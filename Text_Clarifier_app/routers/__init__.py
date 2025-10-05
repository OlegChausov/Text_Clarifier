from .ping import router as ping_router
from .register import router as register_router
from .login import router as login_router
from .user_page import router as user_router
from .logout import router as logout_router
from .delete_account import router as delete_account_router
from .edit_user_form import router as edit_user_form_router
from .update_user import router as update_user_router
from .upload_post import router as upload_post_router
from .view_and_edit_text import router as view_and_edit_text_router
from .delete_text import router as delete_text_router
from .user_list import router as user_list_router
from .role_list import router as role_list_router

all_routers = [
ping_router,
register_router,
login_router,
user_router,
logout_router,
delete_account_router,
edit_user_form_router,
update_user_router,
upload_post_router,
view_and_edit_text_router,
delete_text_router,
user_list_router,
role_list_router,




]

