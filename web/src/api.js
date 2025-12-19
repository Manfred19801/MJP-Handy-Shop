import axios from 'axios'

const API = axios.create({ baseURL: (import.meta.env.VITE_API_URL || '/'), timeout: 5000 })

export const listAuctions = () => API.get('/auctions/')
export const getAuction = (id) => API.get(`/auctions/${id}`)
export const createBid = (id, amount, token) => API.post(`/auctions/${id}/bids`, null, { params: { amount }, headers: token ? { Authorization: `Bearer ${token}` } : {} })
export const login = (form) => API.post('/auth/token', form)
export const register = (body) => API.post('/auth/register', body)
