import { useEffect, useRef, useState } from 'react'

export default function useWebSocket(url){
  const wsRef = useRef(null)
  const [messages, setMessages] = useState([])

  useEffect(()=>{
    if(!url) return
    const ws = new WebSocket(url)
    wsRef.current = ws
    ws.onmessage = (ev)=>{
      try{ setMessages(prev => [...prev, JSON.parse(ev.data)]) }catch(e){}
    }
    ws.onclose = ()=>{ wsRef.current = null }
    return ()=>{ ws.close() }
  },[url])

  return { messages, ws: wsRef.current }
}
