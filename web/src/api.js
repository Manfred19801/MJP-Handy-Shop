import axios from 'axios'

const API = axios.create({ baseURL: (import.meta.env.VITE_API_URL || '/'), timeout: 5000 })

// attach token from localStorage if present
API.interceptors.request.use((config)=>{
  const token = localStorage.getItem('token')
  if(token){
    config.headers = config.headers || {}
    if(!config.headers.Authorization) config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

export const listAuctions = () => API.get('/auctions/')
export const getAuction = (id) => API.get(`/auctions/${id}`)
export const createBid = (id, amount) => API.post(`/auctions/${id}/bids`, null, { params: { amount } })
export const login = (form) => API.post('/auth/token', form)
export const register = (body) => API.post('/auth/register', body)
export default API
