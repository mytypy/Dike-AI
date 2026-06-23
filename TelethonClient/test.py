import logging
import asyncio
from datetime import datetime, timezone
from FlagEmbedding import BGEM3FlagModel
from qdrant.main import qdrant
from my_request.server.request_client import request


model = BGEM3FlagModel('BAAI/bge-m3',  
                       use_bf16=True)

initial_news = """
Главное из заявлений Путина:

📍Дополнительные угрозы, которые пытается создать РФ киевский режим, должны сводиться к минимуму, это "абсолютно решаемая задача";

📍Киев пытается только создать впечатление сильных позиций для переговоров, реалии на поле боя совсем другие;

📍Киевский режим можно обозначить только как неонацистский, ничего подобного не было со времен Второй мировой войны;

📍Путин потребовал от чиновников самым внимательным образом относиться к зонам своей ответственности на фоне атак ВСУ на гражданские объекты;

📍Удары ВСУ по РФ, в том числе по детям, только стимулируют бойцов СВО выполнять боевые задачи;

📍Россия продолжит уверенно двигаться по всем направлениям развития, обеспечивая безопасность граждан, решая вопросы экономического характера;

📍Путин обозначил в качестве позиций РФ для переговоров принципы Стамбула, Анкориджа, реалии на земле и свое выступление в МИД в 2024 году.
⚡️Правительство рассматривает введение полного запрета на экспорт дизельного топлива, сообщил вице-премьер РФ Александр Новак. 

Нефтеперерабатывающие заводы загружены на полную мощность. Сроки ремонтов на предприятиях сокращены, а несколько плановых ремонтов перенесено на более поздний срок, отметил Новак. 

«Что касается текущей ситуации на топливном рынке, она действительно непростая, но контролируемая», – сказал он​​​.
"""


def get_embeddings(user_query: str):
    embedding = model.encode(user_query, 
                                batch_size=1, 
                                max_length=8192,
                                return_dense=True, 
                                return_sparse=True,
                                return_colbert_vecs=False
                                )

    dense = embedding['dense_vecs']
    weights = embedding["lexical_weights"]

    indices = list(map(int, weights.keys()))
    values = list(weights.values())

    data_to_sparse = {
        'indices': indices,
        'values': values
    }
    
    return dense, data_to_sparse


async def main():
    logging.basicConfig(level=logging.INFO)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    await request.init()
    await qdrant.init(retries=10)
    
    utc_now = datetime.now(timezone.utc)

    date_str = utc_now.strftime("%Y-%m-%dT%H:%M:%SZ")
    dense_vec, data_sparse = await asyncio.to_thread(get_embeddings, user_query=initial_news)
    
    await qdrant.set_news(text=initial_news, channel='Раньше всех. Ну почти', date=date_str, dense_embeddings=dense_vec, sparse_data=data_sparse)
    logging.info('Успешно загрузили новость в Qdrant!')
    
    await asyncio.sleep(3)
    
    dense_vec, data_sparse = await asyncio.to_thread(get_embeddings, user_query='Путин полетел в Пекин')
    news = await qdrant.search_news(dense=dense_vec, sparse=data_sparse)
    
    logging.info(news)
    
    
    await request.session.close()


if __name__ == '__main__':
    asyncio.run(main())