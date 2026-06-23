import logging
import warnings
from contextlib import asynccontextmanager
from fastapi import FastAPI
from my_request.server.request_client import request


warnings.filterwarnings(
    "ignore", 
    category=UserWarning, 
    module="pydantic"
)


class MetricsFilter(logging.Filter):
    def filter(self, record):
        return "/health/" not in record.getMessage()
    
    
@asynccontextmanager
async def lifespan(app: FastAPI):
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [ %(filename)s:%(lineno)d ] %(levelname)s %(message)s")
    access_logger = logging.getLogger("uvicorn.access")
    access_logger.addFilter(MetricsFilter())
    
    for handler in access_logger.handlers:
            handler.setFormatter(
                logging.Formatter(
                    "%(asctime)s %(levelname)s %(message)s",
                    "%Y-%m-%d %H:%M:%S"
                )
            )
    
    await request.init()
        
    yield

    
app = FastAPI(lifespan=lifespan)


@app.get('/health/')
async def healtcheck():
    return 'ok'