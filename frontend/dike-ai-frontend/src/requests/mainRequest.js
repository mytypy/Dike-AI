import api from "./apiClient"
import { ERROR_MESSAGE } from "../utils/constants"


export async function request({ method = "get", url, data = null }) {
  try {
    const response = await api({
      method,
      url,
      data
    })

    return response.data

  } catch (error) {
    console.log(error)

    return { error: ERROR_MESSAGE }
  }
}