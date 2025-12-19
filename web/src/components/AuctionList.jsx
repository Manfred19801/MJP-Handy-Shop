import React, {useEffect, useState} from 'react'
import { listAuctions, createBid } from '../api'

export default function AuctionList(){
  const [auctions, setAuctions] = useState([])
  const [token, setToken] = useState(null)

  useEffect(()=>{
    fetchList()
  },[])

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
      await createBid(id, amount, token)
      fetchList()
      alert('Bid placed')
    }catch(e){
      alert('Error: '+(e.response?.data?.detail || e.message))
    }
  }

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
            </div>
          </li>
        ))}
      </ul>
    </div>
  )
}
