import axios from "axios"
import { ERROR_MESSAGE } from '../requests/auth'


export async function getUserStats(token, url) {
    const headers = {
        'Authorization': `Bearer ${token}`
    }
    
    try {
        const response = await axios.get(url, {
            headers: headers
        }, {
            withCredentials: true
        })

        return response.data

    } catch (error) {
        console.log(error)

        return {'error': ERROR_MESSAGE}
    }
}


export async function getUserQuestions(token, url) {
    const headers = {
        'Authorization': `Bearer ${token}`
    }
    
    try {
        const response = await axios.get(url, {
            headers: headers
        }, {
            withCredentials: true
        })

        return response.data

    } catch (error) {
        console.log(error)

        return {'error': ERROR_MESSAGE}
    }
}


export async function getCategories(token, url) {
    const headers = {
        'Authorization': `Bearer ${token}`
    }
    
    try {
        const response = await axios.get(url, {
            headers: headers
        }, {
            withCredentials: true
        })

        return response.data

    } catch (error) {
        console.log(error)

        return {'error': ERROR_MESSAGE}
    }
}


export async function getQuestionDetail(token, url) {
    const headers = {
        'Authorization': `Bearer ${token}`
    }
    
    try {
        const response = await axios.get(url, {
            headers: headers
        }, {
            withCredentials: true
        })

        return response.data

    } catch (error) {
        console.log(error)

        return {'error': ERROR_MESSAGE}
    }
}