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
import { getUserStats, getUserQuestions, getCategories, getQuestionDetail, sendQuery, taskCheck } from '../requests/user'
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
  const [ taskId, setTaskId ] = useState(() => {
    return localStorage.getItem('taskId')
  })
  const [ currentQuery, setCurrentQuery ] = useState(() => {
    return localStorage.getItem('currentTaskName')
  })
  const [ search, setSearch ] = useState('')
  const [ isError, setError ] = useState({})
  const [ isSuccess, setSuccess ] = useState({})
  const [ userData, setUserData ] = useState({
      userStats: normalizeUserStats(null),
      userQuestions: [],
      categories: []
    })
  const { user, url } = useUser()
  const dismissSuccess = () => setSuccess({})
  const dismissError = () => setError({})

  function formChange(event) {
    setQuestionForm((prev) => ({
    ...prev,
    query: event.target.value
    }))
  }

  async function sendForm() {
    if (questionForm.query.length < 10) {
      setError({
        'title': 'Недостаточная длина',
        'message': 'Минимальная длина запроса -> 10 символов',
        'id': Date.now()
      })
      return
    }

    setCurrentQuery(questionForm.query)
    setQuestionForm({'query': ''})
    const response = await sendQuery('/user/questions/query/', questionForm.query)
    setLoading(true)

    if (response?.task_id) {
      setTaskId(response.task_id)

      setSuccess({
        'title': 'Успех запроса',
        'message': response.response,
        'id': Date.now()
      })
    } else {
      setError({
        'title': 'Ошибка запроса',
        'message': response.error,
        'id': Date.now()
      })
    }
  }
  useEffect(() => {
    if (taskId) {
      localStorage.setItem('taskId', taskId)
    } else {
      localStorage.removeItem('taskId')
    }
  }, [taskId])

  useEffect(() => {
    if (currentQuery) {
      localStorage.setItem('currentTaskName', currentQuery)
    } else {
      localStorage.removeItem('currentTaskName')
    }
  }, [currentQuery])

  useEffect(() => {
    async function getInfo() {
      try {
        const RawUserStats = await getUserStats('/user/statistic/')
        const RawUserQuestions = await getUserQuestions('/user/questions/')
        const RawCategories = await getCategories('/categories/')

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

  useEffect(() => {
  if (!taskId) return

  let isActive = true

  async function poll() {
    try {
      if (isLoading === false) {
        setLoading(true)
      }
      const result = await taskCheck(`/status/${taskId}/`)
      if ((result?.status !== 'processing') & (typeof result?.status === 'string')) {
        const detail = await getQuestionDetail(`/user/questions/${result.status}/`)
        setUserData((prev) => ({
          ...prev,
          userStats: {
            ...prev.userStats,
            question_count: prev.userStats.question_count + 1
          },
          userQuestions: [detail, ...(prev.userQuestions || [])]
        }))

        setSuccess({
          id: Date.now(),
          title: 'Готово',
          message: 'Ваш запрос выполнен'
        })
        setLoading(false)
        
        setCurrentQuery(null)
        setTaskId(null)
        return 

      } else if (result?.status === null) {
        setCurrentQuery(null)
        setTaskId(null)
        return
      }
    } catch (err) {
      if (!isActive) return

      setError({
        id: Date.now(),
        title: 'Ошибка',
        message: 'Ошибка при получении результата'
      })
      
      setCurrentQuery(null)
      setTaskId(null)
      return
    }
    setTimeout(poll, 10000)
  }

  poll()

  return () => {
    isActive = false
  }
  }, [taskId, user.token, url])

  return (
    <>
      {/* Навигационная панель */}
      <NavBar sendForm={sendForm} setSearch={setSearch} search={search}/>
      {/* ── Главные компоненты ──────────────────────────────────────────── */}
      <main className="main">
        <div className="main-inner">
          <section className="hero">
            <span className="hero-eyebrow">Мультиагентная верификация</span>
            <h1 className="hero-title">
              Семантическая оценка <span className="hero-title-accent">достоверности</span> медиаконтента
            </h1>
            <p className="hero-sub">
              Введите утверждение, новость или факт — система агентов проведёт проверку по источникам и вынесет вердикт.
            </p>
          </section>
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
              
              <SkeletonRequest loadingtype={isLoading} curretQueryName={currentQuery}/>

              {/* ── Пример новости ── */}
              <li className="news-item">
                {userData.userQuestions.map((data) => {
                  const main_type = capitalize(data.question_category)

                  if (filter === 'Все'){
                    return data.name.includes(search) ? <QuestionTemplate
                    key={data.question_id}
                  question_id={data.question_id}
                    confidence={data.confidence}
                     timestamp={data.asked_at}
                      question={data.name}
                       expert_response={data.expert_response}
                        sources={data.sources}
                         onExpand={(url) => getQuestionDetail(url)}
                          main_type={main_type}
                           url={url}/> : null
                  } else if (filter === main_type) {
                    return data.name.includes(search) ? <QuestionTemplate
                    key={data.question_id}
                  question_id={data.question_id}
                    confidence={data.confidence}
                     timestamp={data.asked_at}
                      question={data.name}
                       expert_response={data.expert_response}
                        sources={data.sources}
                         onExpand={(url) => getQuestionDetail(url)}
                          main_type={main_type}
                           url={url}/> : null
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
      <SuccessNotflication success={isSuccess} dismissSuccess={dismissSuccess} key={isSuccess.id}/>
      <ErrorNotfilcation error={isError} dismissError={dismissError} key={isError.id}/>
    </>
  )
}