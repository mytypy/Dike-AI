# import asyncio
# import sys
# from pathlib import Path


# BASE_DIR = Path(__file__).resolve().parent.parent
# sys.path.append(str(BASE_DIR))
# import asyncpg
# from models.settings import DatabaseSettings
# from constants.constants import QuestionType


# class Database:
    
#     def __init__(self):
#         self.settings = DatabaseSettings()
#         self.pool = None
    
#     @property
#     def async_url(self):
#         env = self.settings
#         return f'postgresql://{env.USER}:{env.PASSWORD}@{env.HOST}:{env.PORT}/{env.DB}'
    
#     async def init_db(self):
#         if getattr(self, 'pool') is None:
#             self.pool = await asyncpg.create_pool(
#                 self.async_url,
#                 min_size=1,
#                 max_size=10
#             )
    
#     async def set_data(self, user_id: int, facts: list[dict] | str, expert: str, user_question: str, verdict: str, confidence: float) -> None:
#         async with self.pool.acquire() as connection:
#             async with connection.transaction():
                
#                 query_user = """
#                     INSERT INTO dike_user (user_id)
#                     VALUES ($1)
#                     ON CONFLICT (user_id) DO NOTHING;
#                 """
#                 await connection.execute(query_user, user_id)

#                 category_type = await self.get_enum_name(name=verdict)
                
#                 fetch_row = await connection.fetchrow('SELECT news_type.question_category_id FROM news_type WHERE news_type.name = $1', category_type)
#                 category_type_id = fetch_row['question_category_id']
                
#                 question_id = await connection.fetchval( #  Метод fetchval возваращает id нового объекта
#                     """
#                     INSERT INTO question(name, expert_response, question_category_id, confidence)
#                     VALUES ($1, $2, $3, $4)
#                     RETURNING question_id;
#                     """,
#                     user_question, expert, category_type_id, confidence
#                 )
                
#                 await connection.execute( # Закидываем запрос
#                     """
#                     INSERT INTO history(user_id, question_id)
#                     VALUES ($1, $2)
#                     """,
#                     user_id, question_id
#                 )
#                 if isinstance(facts, list) and facts:
#                     data = [(question_id, fact['text'], fact['link'], fact['source_number']) for fact in facts]
                
#                     await connection.executemany( # Множественное сохранение
#                     """
#                     INSERT INTO source(question_id, text, link, source_level)
#                     VALUES ($1, $2, $3, $4);
#                     """,
#                     data
#                     )
                    
#         return question_id # Тут не нужен коммит, т.к transactions сам его сделает, если все ок
    
#     async def get_enum_name(self, name: str):
#         return [i.name for i in QuestionType if i.value == name.upper()][0]


# database = Database()

# # async def main():

# #     await database.init_db()
# #     # await database.set_data(user_id=1124518724,
# #     #                   facts=[
# #     #                       {
# #     #                           'text': 'Круто, да?',
# #     #                           'link': 'https://t.me/mytypy'
# #     #                           },
# #     #                       {
# #     #                           'text': 'Круто?',
# #     #                           'link': 'https://t.me/mytypy'
# #     #                         }
# #     #                   ],
# #     #                   expert='ЭТО КРУТООООООООООООООООООО',
# #     #                   user_question='Что ты хочешь?',
# #     #                   verdict='ПРАВДА',
# #     #                   confidence=100.0
# #     #                   )
    


# # if __name__ == '__main__':
# #     asyncio.run(main())