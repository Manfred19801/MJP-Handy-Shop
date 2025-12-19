import React, {useEffect, useState} from 'react'
import { listAuctions, createBid } from '../api'
import useWebSocket from '../hooks/useWebSocket'

export default function AuctionList(){
  const [auctions, setAuctions] = useState([])
  const [subscribed, setSubscribed] = useState({})

  useEffect(()=>{ fetchList() },[])

  async function fetchList(){
    try{
      const r = await listAuctions()
      setAuctions(r.data)
    }catch(e){ console.error(e) }
  }

  async function bid(id){
    const amount = parseFloat(prompt('Bid amount in EUR'))
    if(!amount) return
    try{
      await createBid(id, amount)
      fetchList()
      alert('Bid placed')
    }catch(e){
      alert('Error: '+(e.response?.data?.detail || e.message))
    }
  }

  function subscribe(id){
    // open a websocket for this auction (toggle)
    setSubscribed(prev=>({ ...prev, [id]: !prev[id]}))
  }

  // create one websocket per subscribed auction
  auctions.forEach(a=>{
    if(subscribed[a.id] && !a._ws){
      const urlBase = (import.meta.env.VITE_API_URL || '')
      const wsUrl = (urlBase ? urlBase.replace(/^http/, 'ws') : '') + `/auctions/ws/${a.id}`
      const ws = new WebSocket(wsUrl)
      ws.onmessage = (ev)=>{
        try{
          const msg = JSON.parse(ev.data)
          if(msg.type === 'bid'){
            setAuctions(old => old.map(x => x.id === a.id ? { ...x, highest: msg.amount } : x))
          }
          if(msg.type === 'extended'){
            setAuctions(old => old.map(x => x.id === a.id ? { ...x, end_time: msg.new_end_time } : x))
          }
          if(msg.type === 'closed'){
            setAuctions(old => old.map(x => x.id === a.id ? { ...x, status: 'closed' } : x))
          }
        }catch(e){}
      }
      a._ws = ws
    }
  })

  return (
    <div>
      <div style={{marginBottom:12}}>
        <button onClick={fetchList}>Refresh</button>
      </div>
      <ul>
        {auctions.map(a=> (
          <li key={a.id} style={{marginBottom:8}}>
            <strong>{a.title}</strong> — ends: {new Date(a.end_time).toLocaleString()} — status: {a.status}
            <div>{a.description}</div>
            <div style={{marginTop:6}}>
              <button onClick={()=>bid(a.id)} disabled={a.status !== 'open'}>Bid</button>
              <button onClick={()=>subscribe(a.id)} style={{marginLeft:8}}>{subscribed[a.id] ? 'Unsubscribe' : 'Subscribe'}</button>
            </div>
          </li>
        ))}
      </ul>
    </div>
  )
}
