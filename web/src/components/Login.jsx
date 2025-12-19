import React, {useState} from 'react'
import { login, register } from '../api'

export default function Login(){
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [loggedIn, setLoggedIn] = useState(!!localStorage.getItem('token'))

  async function onRegister(e){
    e.preventDefault()
    try{
      await register({ username, password })
      alert('Registered, now login')
    }catch(e){ alert('Error: '+(e.response?.data?.detail || e.message)) }
  }

  async function onLogin(e){
    e.preventDefault()
    try{
      const form = new FormData()
      form.append('username', username)
      form.append('password', password)
      const r = await login(form)
      const token = r.data.access_token
      localStorage.setItem('token', token)
      setLoggedIn(true)
      alert('Logged in')
    }catch(e){ alert('Login failed: '+(e.response?.data?.detail || e.message)) }
  }

  function logout(){ localStorage.removeItem('token'); setLoggedIn(false); }

  if(loggedIn){
    return (<div style={{marginBottom:12}}>Logged in as <strong>{username || 'you'}</strong> <button onClick={logout}>Logout</button></div>)
  }

  return (
    <form onSubmit={onLogin} style={{marginBottom:12}}>
      <input placeholder="username" value={username} onChange={e=>setUsername(e.target.value)} />
      <input placeholder="password" type="password" value={password} onChange={e=>setPassword(e.target.value)} />
      <button type="submit">Login</button>
      <button type="button" onClick={onRegister} style={{marginLeft:6}}>Register</button>
    </form>
  )
}