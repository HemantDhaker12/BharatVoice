from routes.transcribe import router as transcribe_router
from routes.classify import router as classify_router
from routes.process import router as process_router

__all__ = [
    "transcribe_router",
    "classify_router",
    "process_router"
]
