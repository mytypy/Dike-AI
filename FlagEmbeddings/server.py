import logging
import asyncio
import hmac
import os
from fastapi import FastAPI, status, Request
from fastapi.responses import JSONResponse
from FlagEmbedding import BGEM3FlagModel
from manual_reranker import ManualReranker
from models import EmbeddingsRequest, RerankRequest
from contextlib import asynccontextmanager


WORKSPACE = os.getenv("WORKSPACE", "/workspace")

embedding_model = BGEM3FlagModel(model_name_or_path='BAAI/bge-m3', 
                                 use_bf16=True,
                                 cache_dir=f"{WORKSPACE}/models/embed"
                                 )
reranker = ManualReranker(
        model_path='BAAI/bge-reranker-v2-m3',
        cache_dir=f"{WORKSPACE}/models/rerank",
        use_fp16=True,
    )
          
         
class MetricsFilter(logging.Filter):
    def filter(self, record):
        return "/health/" not in record.getMessage()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [ %(filename)s:%(lineno)d ] %(levelname)s %(message)s")
    access_logger = logging.getLogger("gunicorn.access")
    access_logger.addFilter(MetricsFilter())
        
    for handler in access_logger.handlers:
        handler.setFormatter(
                logging.Formatter(
                    "%(asctime)s %(levelname)s %(message)s",
                    "%Y-%m-%d %H:%M:%S"
                )
            )
        
    password = os.getenv('PASSWORD')
       
    
    if password:
        app.state.password = password
    else:
        raise RuntimeError('В env не передан пароль или worspace!')
    
    yield


app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)


@app.get('/health/')
async def health():
    return 'ok'


@app.post('/embeddings/')
async def get_embeddings(request: Request, data: EmbeddingsRequest):
    headers = request.headers
    
    password = str(headers.get('PASSWORD', ''))
    app_password = request.app.state.password
    
    if not hmac.compare_digest(password, app_password):
        return JSONResponse(content={'error': 'Некорректный пароль'})
    
    try:
        embedding = await asyncio.to_thread(embedding_model.encode, sentences=data.query, 
                                    batch_size=1, 
                                    max_length=8192,
                                    return_dense=True, 
                                    return_sparse=True,
                                    return_colbert_vecs=False
                                    )
    except Exception as er:
        logging.error(f'Ошибка при создании эмбеддингов {er}')
        
        return JSONResponse(content={'error': str(er)}, status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

    dense = embedding['dense_vecs'].tolist()
    weights = embedding["lexical_weights"]

    indices = list(map(int, weights.keys()))
    values = list(map(float, weights.values()))

    return_data = {
        'data_to_sparse': {
            'indices': indices,
            'values': values
            },
        'dense': dense
    }
            
    return JSONResponse(content=return_data, status_code=status.HTTP_200_OK)


@app.post('/rerank/')
async def get_rerank(request: Request, data: RerankRequest):    
    headers = request.headers
        
    password = headers.get('PASSWORD', '')
    app_password = request.app.state.password
        
    if not hmac.compare_digest(password, app_password):
        return JSONResponse(content={'error': 'Некорректный пароль'})
    
    data_to_rerank = [(data.query, news) for news in data.condidates]
    
    try:
        response = await asyncio.to_thread(reranker.compute_score, data_to_rerank)
    except Exception as er:
        logging.error(f'Ошибка при попытке реранкинга {er}')
            
        return JSONResponse(content={'error': str(er)}, status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
    return_data = [{'score': score, 'index': index, 'news': data.condidates[index]} for index, score in enumerate(response)]
                    
    return JSONResponse(content=return_data, status_code=status.HTTP_200_OK)