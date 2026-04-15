import { request } from "./mainRequest";


export const HandShake = async (url) =>
  request({
    method: "post",
    url,
    data: {}
  })


export const Auth = async (url, initData) =>
    request({
        method: "post",
        url,
        data: {'initData': initData}
    })