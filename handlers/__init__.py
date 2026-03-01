from aiogram import Router

from .start import router as start_router
from .menu_callback import router as menu_callback_router

routers: list[Router] = [
    start_router,
    menu_callback_router,
]

__all__ = ("routers",)
