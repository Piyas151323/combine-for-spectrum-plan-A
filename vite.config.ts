import { cp, mkdir, readFile, rm, writeFile } from 'node:fs/promises'
import { resolve } from 'node:path'
import { defineConfig, type Connect } from 'vite'
import { entryFor, products } from './src/products'

const active = products.filter(product => product.availability === 'available')
const routes = active.flatMap(product => {
  const entry = entryFor(product)
  return (product.routes ?? []).map(route => ({
    path: entry + route,
    target: entry + 'index.html',
  }))
})

const productNavigation: Connect.NextHandleFunction = (req, _res, next) => {
  if (req.method === 'GET' || req.method === 'HEAD') {
    const path = (req.url ?? '').split('?')[0].replace(/\/$/, '')
    const product = active.find(item => entryFor(item) === path + '/')
    if (product) req.url = entryFor(product) + 'index.html'
    else if (req.headers.accept?.includes('text/html')) {
      const segments = path.split('/')
      const match = routes.find(route => {
        const pattern = route.path.split('/')
        return pattern.length === segments.length && pattern.every((part, i) =>
          part.startsWith(':') ? /^[^./]+$/.test(segments[i]) : part === segments[i])
      })
      if (match) req.url = match.target
    }
  }
  next()
}

async function stageProducts() {
  const generated = resolve('.generated')
  await rm(generated, { recursive: true, force: true })
  await mkdir(resolve(generated, 'tools'), { recursive: true })
  for (const product of active) {
    const source = resolve('products', product.id, product.output === 'dist' ? 'dist' : '.')
    await readFile(resolve(source, 'index.html'))
    await cp(source, resolve(generated, 'tools', product.id), { recursive: true })
  }
  const rewrites = routes.map(route => `${route.path} ${route.target} 200`)
  await writeFile(resolve(generated, '_redirects'), rewrites.join('\n') + '\n')
}

export default defineConfig(async ({ isPreview }) => {
  if (!isPreview) await stageProducts()
  return {
    appType: 'mpa',
    publicDir: '.generated',
    plugins: [{
      name: 'product-navigation',
      configureServer(server) { server.middlewares.use(productNavigation) },
      configurePreviewServer(server) { server.middlewares.use(productNavigation) },
    }],
    build: { rollupOptions: { input: ['index.html', 'tools/index.html'] } },
  }
})
