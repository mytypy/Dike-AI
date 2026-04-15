import { request } from "./mainRequest"


export const getUserStatsDa = async (url) =>
  request({ method: "get", url })

export const getUserQuestions = async (url) =>
  request({ method: "get", url })

export const getCategories = async (url) =>
  request({ method: "get", url })

export const getQuestionDetail = async (url) =>
  request({ method: "get", url })

export const sendQuery = async (url, query) =>
  request({
    method: "post",
    url,
    data: { query }
  })

export const taskCheck = async (url) =>
  request({ method: "get", url })