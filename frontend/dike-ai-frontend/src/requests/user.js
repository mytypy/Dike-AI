import axios from "axios"


export async function Auth(InitData, auth_url, registration_url) {
    const data = {
        'initData': InitData
    }
    try {
        const response = await axios.post(auth_url, data, {
            withCredential: true
        })
        console.log(response)
        return {'accessToken': response.data.accessToken}

    } catch (error) {
        console.log(error)

        return {'error': ERROR_MESSAGE}
    }
}