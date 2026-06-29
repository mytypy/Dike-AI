import logging
import asyncio
from datetime import datetime, timezone
from qdrant.main import qdrant
from my_request.request_client import request
from model_client.client import embed_and_rerank


initial_news = [
    {
        'news': 'Президент России Владимир Путин заявил, что дополнительные угрозы, создаваемые киевским режимом, должны быть сведены к минимуму. По его словам, Россия продолжит обеспечивать безопасность граждан и последовательно двигаться по всем направлениям развития страны.',
        'channel': 'RT на русском'
    },
    {
        'news': 'Вице-премьер РФ Александр Новак сообщил, что правительство рассматривает возможность введения полного запрета на экспорт дизельного топлива. Такая мера обсуждается на фоне сложной, но контролируемой ситуации на внутреннем топливном рынке.',
        'channel': 'РИА Новости'
    },
    {
        'news': 'Министерство финансов подготовило пакет мер по дополнительной поддержке малого и среднего бизнеса. Предполагается расширение программ льготного кредитования и налоговых послаблений для технологических компаний.',
        'channel': 'Коммерсантъ'
    },
    {
        'news': 'Банк России принял решение сохранить ключевую ставку на прежнем уровне. Регулятор отметил, что инфляционное давление остается высоким, однако текущая денежно-кредитная политика позволяет контролировать ситуацию.',
        'channel': 'РБК'
    },
    {
        'news': 'Министерство цифрового развития объявило о запуске пилотного проекта по внедрению цифрового удостоверения личности. В ведомстве рассчитывают, что новый сервис позволит гражданам быстрее получать государственные услуги.',
        'channel': 'ТАСС'
    },
    {
        'news': 'Синоптики предупредили жителей нескольких регионов России об аномально жаркой погоде в ближайшие дни. Температура воздуха в отдельных субъектах может превысить климатическую норму на 6–8 градусов.',
        'channel': 'Погода и климат'
    },
    {
        'news': 'Российские специалисты представили новую отечественную платформу для обучения и развертывания нейросетевых моделей. Разработчики отмечают, что решение ориентировано как на научные организации, так и на бизнес.',
        'channel': 'Хайтек+'
    },
    {
        'news': 'Правительство России рассматривает возможность расширения программы льготной ипотеки для семей с детьми. Инициатива направлена на повышение доступности жилья и поддержку строительной отрасли.',
        'channel': 'Известия'
    },
    {
        'news': 'По данным профильных ведомств, объем экспорта российской сельскохозяйственной продукции по итогам первого полугодия вырос на 12% по сравнению с аналогичным периодом прошлого года. Основной рост обеспечили поставки зерна и масличных культур.',
        'channel': 'АгроВестник'
    },
    {
        'news': 'Министерство транспорта сообщило о планах по модернизации транспортной инфраструктуры на ключевых федеральных направлениях. Проект предусматривает реконструкцию автомобильных дорог, железнодорожных узлов и логистических центров.',
        'channel': 'Российская газета'
    }
]


async def set_news_in_qdrant():
    for new in initial_news:
        utc_now = datetime.now(timezone.utc)
        date_str = utc_now.strftime("%Y-%m-%dT%H:%M:%SZ")
            
        dense_vec, data_sparse = await embed_and_rerank.create_embeddings(query=new['news'])
            
        await qdrant.set_news(text=new['news'], channel=new['channel'], date=date_str, dense_embeddings=dense_vec, sparse_data=data_sparse)
            
    logging.info('Успешно загрузили новость в Qdrant!')
        

async def main():
    USER_QUERY = 'Путин полетел в Пекин'
    
    logging.basicConfig(level=logging.INFO)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    
    await request.init()
    await qdrant.init(retries=10)
    # await set_news_in_qdrant()
    
    # await asyncio.sleep(3)
    
    dense_vec, data_sparse = await embed_and_rerank.create_embeddings(query=USER_QUERY)
    news = await qdrant.search_news(dense=dense_vec, sparse=data_sparse, count=15)
    
    channels: list[str] = [point.payload['channel'] for point in news]
    for_reranker_news: list[str] = [point.payload['text'] for point in news]
    
    from_reranker = await embed_and_rerank.compute_score_from_reranker(query=USER_QUERY, news=for_reranker_news)
    
    for score in from_reranker:
        score: dict = score
        score['channel'] = channels[score['index']]
    
    logging.info(from_reranker)
        
    await request.session.close()


if __name__ == '__main__':
    asyncio.run(main())