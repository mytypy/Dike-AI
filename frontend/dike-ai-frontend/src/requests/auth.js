import axios from "axios";

export const ERROR_MESSAGE = 'Неопознаная ошибка. Обратитесь к админу'

export async function HandShake(access_token, auth_url) {
    const headers = {
        'Authorization': `Bearer ${access_token}`
    }
    try {
        const response = await axios.post(auth_url, {}, {
            headers: headers,
            withCredentials: true
        })
        return {'response': response.data.response}

    } catch (error) {
        console.log(error)

        return {'error': ERROR_MESSAGE}
    }
}

export async function Auth(InitData, auth_url) {
    const data = {
        'initData': InitData
    }
    try {
        const response = await axios.post(auth_url, data, {
            withCredentials: true
        })

        return {'accessToken': response.data.accessToken}

    } catch (error) {
        console.log(error)

        return {'error': ERROR_MESSAGE}
    }
}

export async function RefreshTokens(url_path) {
    try {
        const response = await axios.post(url_path, {}, {
            withCredentials: true
        })

        return {'accessToken': response.data.accessToken}

    } catch (error) {
        console.log(error)

        return {'error': ERROR_MESSAGE}
    }
}