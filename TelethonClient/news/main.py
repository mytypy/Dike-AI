import logging
from qdrant.main import qdrant
from model_client.client import embed_and_rerank


async def set_new_in_qdrant(channel: str, text: str, datetm: str, link: str):      
    dense_vec, data_sparse = await embed_and_rerank.create_embeddings(query=text)
    
    if dense_vec is None and data_sparse is None:
        raise RuntimeError('Эмбеддинг вернул None')
            
    await qdrant.set_news(text=text, channel=channel, date=datetm, link=link, dense_embeddings=dense_vec, sparse_data=data_sparse)
            
    logging.info(f'Успешно загрузили новость из канала {channel} |{text[:50]}...| в Qdrant!')
        

async def get_news_from_qdrant(user_query: str):
    dense_vec, data_sparse = await embed_and_rerank.create_embeddings(query=user_query)
    
    if dense_vec is None and data_sparse is None:
        raise RuntimeError('Эмбеддинг вернул None')
        
    news = await qdrant.search_news(dense=dense_vec, sparse=data_sparse, count=20)
    
    return news
    

async def goto_rerank(user_query: str, news: dict):
    if not news:
        logging.warning('Qdrant вернул пустой результат')
        return []
    
    channels: list[str] = [point.payload['channel'] for point in news]
    date: list[str] = [point.payload['date'] for point in news]
    links: list[str] = [point.payload['link'] for point in news]
    for_reranker_news: list[str] = [point.payload['text'] for point in news]
        
    from_reranker = await embed_and_rerank.compute_score_from_reranker(query=user_query, news=for_reranker_news)
    
    if from_reranker is None:
        raise RuntimeError('Реранкер не вернул data_to_sparse')
    
    for score in from_reranker:
        score: dict = score
        score['channel'] = channels[score['index']]
        score['date'] = date[score['index']]
        score['link'] = links[score['index']]
        
    return from_reranker


async def get_news_from_qdrant_and_rerank(user_query: str):
    from_qdrant = await get_news_from_qdrant(user_query=user_query)
    rerank = await goto_rerank(user_query=user_query, news=from_qdrant)
    
    for i in rerank: # удаляем не нужное поле
        i.pop('index')
    
    return rerank