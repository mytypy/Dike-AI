import axios from "axios";


const ERROR_MESSAGE = 'Неопознаная ошибка. Обратитесь к админу'

async function Auth(InitData, auth_url, registration_url) {
    const data = {
        'initData': InitData
    }
    try {
        const response = await axios.post(auth_url, data)
        return {'accessToken': response.data.accessToken}

    } catch (error) {
        try {
            const response = await axios.post(registration_url, data)
            return {'accessToken': response.data.accessToken}
        } catch (error) {
            return {'error': ERROR_MESSAGE}
        }
    }
}


async function GetCategories(url, token) {
    const headers = {
        'Authorization': `Bearer ${token.accessToken}`
    }
    
    try {
        const response = await axios.get(url, {
            headers: headers
        })
        return {'response': response.data}
    } catch (error) {
        console.log(error)

        return {'error': ERROR_MESSAGE}
    }
}


async function UserQuestions(url, token) {
    const headers = {
        'Authorization': `Bearer ${token.accessToken}`
    }

    try {
        const response = await axios.get(url, {
            headers: headers
        })
        return {'response': response.data}
    } catch (error) {
        console.log(error)

        return {'error': ERROR_MESSAGE}
    }
}


async function UserDetailQuestion(url, question_id, token) {
    const headers = {
        'Authorization': `Bearer ${token.accessToken}`
    }

    const full_url = url + `${question_id}/`
    try {
        const response = await axios.get(full_url, {
            headers: headers
        })
        return {'response': response.data}
    } catch (error) {
        console.log(error)

        return {'error': ERROR_MESSAGE}
    }
}


async function SendQuestion(url, query, token) {
    const headers = {
        'Authorization': `Bearer ${token.accessToken}`
    }
    
    try {
        const response = await axios.post(url, {
            'query': query
        },
        {
            headers: headers
        }
    )
        return {'response': response.data}
    } catch (error) {
        console.log(error)

        return {'error': ERROR_MESSAGE}
    }
}

const auth_data = await Auth('wqdqwd', 'http://127.0.0.1:8011/auth/login/')
console.log(auth_data)

// const categ = await GetCategories('http://127.0.0.1:8011/categories/', auth_data)
// console.log(categ)

// const user_questions = await UserQuestions('http://127.0.0.1:8011/user/questions/', auth_data)
// console.log(user_questions)

// const user_detail_question = await UserDetailQuestion(`http://127.0.0.1:8011/user/questions/`, 13, auth_data)
// console.log(user_detail_question.response)


const sended_query = await SendQuestion('http://127.0.0.1:8011/user/questions/query/', 'Гитлер убил Стива из маинкрафта в Чернобыле', auth_data)
console.log(sended_query)