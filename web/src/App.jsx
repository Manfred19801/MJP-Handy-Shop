import React from 'react'
import AuctionList from './components/AuctionList'
import Login from './components/Login'

export default function App(){
  return (
    <div style={{padding:20,fontFamily:'Arial, sans-serif'}}>
      <h1>MJP Handy Shop</h1>
      <Login />
      <AuctionList />
    </div>
  )
}
