"""Facade for the hot-reloadable PoserBridge API.  Every public function here is callable through the
bridge `call` op (and therefore from the MCP server)."""
from api_util import ToolError  # noqa: F401
from api_ui import *  # noqa: F401,F403
from api_scene import *  # noqa: F401,F403
from api_mesh import *  # noqa: F401,F403
from api_materials import *  # noqa: F401,F403
from api_render import *  # noqa: F401,F403
from api_misc import *  # noqa: F401,F403
from api_extra import *  # noqa: F401,F403


def hello():
    return "api ok"
