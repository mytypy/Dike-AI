import '../style.css'
import { useEffect, useState } from 'react'
import NavBar from '../components/NavBar/navbar'
import TextForm from '../components/requestForm/reqForm'
import Statistic from '../components/Statistic/statistic'
import CategoryList from '../components/CategoryList/catList'
import SkeletonRequest from '../components/Skeleton/skelet'
import { SuccessNotflication, ErrorNotfilcation } from '../components/Notflications/notflications'
import { Footer } from '../components/Footer/footer'
import { useUser } from '../provider/userprovider'
import { getUserStats, getUserQuestions, getCategories, getQuestionDetail } from '../requests/user'
import { normalizeUserStats } from '../utils/utils'
import { defaultCategories } from '../utils/constants'
import QuestionTemplate from '../components/Question/question'
import { capitalize } from '../utils/utils'


export default function Page() {  
  const [ questionForm, setQuestionForm ] = useState({
    'query': ''
  })
  const [ filter, setFilter ] = useState('Все')
  const [ isLoading, setLoading ] = useState(false)
  const [ isError, setError ] = useState(false)
  const [ isSuccess, setSuccess ] = useState(false)
  const [ userData, setUserData ] = useState({
      userStats: normalizeUserStats(null),
      userQuestions: [],
      categories: []
    })
  const { user, url } = useUser()

  const dismissSuccess = (prev) => setSuccess(!prev)
  const dismissError = (prev) => setError(!prev)

  function formChange(event) {
    setQuestionForm((prev) => ({
    ...prev,
    query: event.target.value
    }))
  }

  function sendForm() {
    console.log(questionForm)
  }

  useEffect(() => {
    async function getInfo() {
      try {
        const RawUserStats = await getUserStats(user.token, url + '/user/statistic/')
        const RawUserQuestions = await getUserQuestions(user.token, url + '/user/questions/')
        const RawCategories = await getCategories(user.token, url + '/categories/')

        const userQuestions = RawUserQuestions ?? [];
        const userStats = normalizeUserStats(RawUserStats)
        const categories = RawCategories ?? defaultCategories

        setUserData({userStats, userQuestions, categories})
      } catch (error) {
        setError(error)
        
        setUserData({
          userStats: normalizeUserStats(null),
          userQuestions: [],
        });
      }
    }
    
    getInfo()
  }, [])
  return (
    <>
      {/* Навигационная панель */}
      <NavBar sendForm={sendForm}/>
      {/* ── Главные компоненты ──────────────────────────────────────────── */}
      <main className="main">
        <div className="main-inner">
          <TextForm formText={questionForm} onChange={formChange} sendForm={sendForm}/>
          {/* Карточки с статистикой */}
          {userData.userStats && (
            <Statistic stats={userData.userStats}/>
      )}

          {/* ── Краткая сводка о кол-ве новостей/фактов ──────────────────────────────────────── */}
          <section className="feed-section">
            <div className="feed-top">
              <h2 className="feed-title">
                История валидаций
                <span className="feed-count">{userData.userStats.question_count}</span>
              </h2>
            </div>

            <CategoryList categories={userData.categories} active={filter} onClick={setFilter}/>

            <ul className="news-feed" role="list">
              
              <SkeletonRequest loadingtype={isLoading} />

              {/* ── Пример новости ── */}
              <li className="news-item">
                {userData.userQuestions.map((data) => {
                  const main_type = capitalize(data.question_category)

                  if (filter === 'Все'){
                    return <QuestionTemplate
                  question_id={data.question_id}
                    confidence={data.confidence}
                     timestamp={data.asked_at}
                      question={data.name}
                       expert_response={data.expert_response}
                        sources={data.sources}
                         onExpand={(id, url) => getQuestionDetail(user?.token, url, id)}
                          main_type={main_type}
                           url={url}/>
                  } else if (filter === main_type) {
                    return <QuestionTemplate
                  question_id={data.question_id}
                    confidence={data.confidence}
                     timestamp={data.asked_at}
                      question={data.name}
                       expert_response={data.expert_response}
                        sources={data.sources}
                         onExpand={(id, url) => getQuestionDetail(user?.token, url, id)}
                          main_type={main_type}
                           url={url}/>
                  }
                })}
              </li>
            </ul>
          </section>
        </div>
      </main>

      {/* ── Футер ────────────────────────────────────────── */}
      <Footer />

      {/* ── Уведомления ───────────────────────────── */}
      <SuccessNotflication success={isSuccess} dismissSuccess={dismissSuccess}/>
      <ErrorNotfilcation error={isError} dismissError={dismissError}/>
    </>
  )
}