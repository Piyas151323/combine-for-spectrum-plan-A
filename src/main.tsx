import { useState } from 'react'
import { createRoot } from 'react-dom/client'
import { entryFor, products, type Product } from './products'
import './style.css'

const directory = document.body.dataset.page === 'directory'
const subjects = [...new Set(products.map(product => product.subject))]

function Header() {
  return <header><a className="skip" href="#main">Skip to content</a><div className="bar">
    <a className="brand" href="/"><span className="symbol" aria-hidden="true">Ⅲ</span>Study Library</a>
    <nav aria-label="Main navigation"><a aria-current={!directory ? 'page' : undefined} href="/">Home</a><a aria-current={directory ? 'page' : undefined} href="/tools/">Directory</a></nav>
  </div></header>
}

function Bookshelf() {
  return <div className="shelf" aria-hidden="true">{products.slice(0,3).map(product =>
    <div className={'book '+product.tone} key={product.id}><span>{product.mark}</span><b>{product.name}</b><i /></div>
  )}</div>
}

function ProductCard({ product }: { product: Product }) {
  return <article className={'card '+product.tone}><div className="cardhead"><span className="mark" aria-hidden="true">{product.mark}</span><small>{product.subject}</small></div>
    <h3>{product.name}</h3><p>{product.description}</p>
    <div className="meta"><span>{product.chapters} chapters</span>
    {product.availability === 'available' ? <a aria-label={`Open ${product.name}`} href={entryFor(product)}>Open tool ↗</a> : <span>Planned · Phase {product.phase}</span>}</div>
  </article>
}

function App() {
  const [subject, setSubject] = useState(() => {
    const initial = new URL(window.location.href).searchParams.get('subject') ?? ''
    return directory && subjects.includes(initial) ? initial : ''
  })
  function selectSubject(value: string) {
    const url = new URL(window.location.href)
    if (value) url.searchParams.set('subject', value)
    else url.searchParams.delete('subject')
    window.history.replaceState(window.history.state, '', url)
    setSubject(value)
  }
  const visible = products.filter(product => !subject || subject === product.subject)
  return <><Header/><main id="main" tabIndex={-1}>
    {directory ? <section className="intro"><p className="kicker">HSC learning tools</p><h1>Product directory</h1><p>Choose a subject and open its learning tool.</p></section> :
    <section className="hero"><div><p className="kicker">HSC learning tools</p><h1>Your study<br/><em>library.</em></h1><p>Explore independent tools for higher mathematics, Bangla, and English in one place.</p><a className="button" href="/tools/">Browse the directory <span aria-hidden="true">→</span></a></div><Bookshelf/></section>}
    <section className="collection" aria-labelledby="collection-title"><div className="sectionhead"><h2 id="collection-title">{directory ? 'Learning tools' : 'In the collection'}</h2>
    {directory && <label>Subject <select value={subject} onChange={event=>selectSubject(event.target.value)}><option value="">All subjects</option>{subjects.map(name=><option key={name}>{name}</option>)}</select></label>}</div>
    {directory && <p className="count" role="status">{visible.length} {visible.length === 1 ? 'tool' : 'tools'}</p>}
    <div className="cards">{visible.map(product=><ProductCard key={product.id} product={product}/>)}</div></section>
  </main><footer>Study Library <span>HSC learning collection</span></footer></>
}
createRoot(document.getElementById('root')!).render(<App/>)
