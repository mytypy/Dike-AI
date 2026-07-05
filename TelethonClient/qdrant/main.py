import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

import uuid # noqa: E402
import asyncio # noqa: E402
import logging # noqa: E402
from typing import Literal # noqa: E402

from models.settings import QdrantSettings # noqa: E402
from qdrant_client import AsyncQdrantClient, models # noqa: E402
from my_request.request_client import request  # noqa: E402
from constants import DENSE_SIZE # noqa: E402


class Qdrant:

    def __init__(self):
        self.settings = QdrantSettings()
        self.url = f'http://{self.settings.HOST}:{self.settings.PORT}'
        self.collection_name: str | None = None
        self.exist_later: bool = False
        self.client = AsyncQdrantClient(url=self.url)
    
    async def check_connection(self, retries: int = 10) -> bool | None: 
        for i in range(1, retries + 1):
            logging.info(f'Пробуем пингануть Qdrant. Попытка №{i}')
            try:
                async with request.session.get(f'{self.url}/healthz') as response:
                    if response.ok:
                        return True
                    
            except Exception as er:
                logging.error(f'Ошибка при пинге Qdrant. Ошибка: {er}')
                        
            await asyncio.sleep(1)
        else:
            raise RuntimeError('Неудалось подключиться к Qdrant!')

    async def create_collection(self, collection_name: str) -> None:
        # await self.client.delete_collection(collection_name=collection_name)
        exists = await self.client.collection_exists(collection_name=collection_name)
        
        if not exists:
            logging.info(f'Создаем коллекцию {collection_name}')
            
            await self.client.create_collection(
                collection_name=collection_name,
                vectors_config={
                    'dense': models.VectorParams(size=DENSE_SIZE, distance=models.Distance.COSINE)
                    },
                sparse_vectors_config={
                    'sparse':models.SparseVectorParams()
                    }
                
            )
            logging.info(f'Успешно создали коллекцию {collection_name}')
        else:
            logging.info(f'Коллекция {collection_name} уже создана')
            self.exist_later = True
            
        self.collection_name = collection_name
    
    async def set_news(self, text: str, channel: str, date: str, link: str, dense_embeddings: list[float], sparse_data: dict[Literal['indices', 'values'], int|float]) -> None:
        sparse_embeddings = models.SparseVector(
            indices=sparse_data['indices'],
            values=sparse_data['values']
        )
        
        await self.client.upsert(
            collection_name=self.collection_name,
            points=[
                models.PointStruct(
                    id=str(uuid.uuid4()),
                    payload={
                        "text": text,
                        "channel": channel,
                        "date": date,
                        "link": link
                    },
                    vector={'dense': dense_embeddings, 'sparse': sparse_embeddings},
                )
            ]
        )

    async def search_news(self, dense: list[float], sparse: dict[Literal['indices', 'values'], int|float], count: int = 15) -> list[dict]:
        response = await self.client.query_points(
            collection_name=self.collection_name,
            prefetch=[
                models.Prefetch(
                    query=models.SparseVector(indices=sparse['indices'], values=sparse['values']),
                    using="sparse",
                    limit=count,
                ),
                models.Prefetch(
                    query=dense,  # <-- dense vector
                    using="dense",
                    limit=count,
                ),
            ],
            query=models.RrfQuery(rrf=models.Rrf()),
            limit=count,
            with_payload=True
        )
        
        return response.points
        
    async def init(self, retries: int = 10) -> None:
        await self.check_connection(retries=retries)
        await self.create_collection(collection_name='news')
        

qdrant = Qdrant()