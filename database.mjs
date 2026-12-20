import { PGlite } from '@electric-sql/pglite'
import { vector } from '@electric-sql/pglite-pgvector'
import { readFileSync } from 'node:fs'
import { randomUUID } from 'node:crypto'
import { fileURLToPath } from 'node:url'

const directory = process.env.DOCUMIND_DB_DIR || fileURLToPath(new URL('./.documind-db', import.meta.url))
const open = () => new PGlite(directory, { extensions: { vector } })
const schema = readFileSync(new URL('./schema.sql', import.meta.url), 'utf8')

async function save(db, doc) {
  await db.transaction(async tx => {
    await tx.query('INSERT INTO documents(id,name,model) VALUES ($1,$2,$3) ON CONFLICT (id) DO UPDATE SET model=excluded.model',
      [doc.id, doc.name, doc.model])
    await tx.query('DELETE FROM passages WHERE document_id=$1', [doc.id])
    for (const [i, row] of doc.rows.entries()) {
      await tx.query('INSERT INTO passages(document_id,position,page,content,embedding) VALUES ($1,$2,$3,$4,$5::vector)',
        [doc.id, i+1, row.page, row.text, JSON.stringify(row.vector)])
    }
  })
}

async function search(db, query) {
  const result = await db.query(
    `SELECT d.id, d.name, p.page, p.content, 1 - (p.embedding <=> $1::vector) AS score
     FROM passages p JOIN documents d ON d.id=p.document_id
     WHERE d.model=$2 AND ($3::text IS NULL OR d.id=$3)
     ORDER BY p.embedding <=> $1::vector, d.id, p.position LIMIT 3`,
    [JSON.stringify(query.vector), query.model, query.document_id ?? null])
  return result.rows
}

const command = process.argv[2]
let db = open()
try {
  await db.exec(schema)
  if (command === 'check') {
    const id = randomUUID()
    const v = Array(384).fill(0)
    v[0] = 1
    await save(db, {id, name:'test', model:id, rows:[
      {page:1, text:'opposite', vector:v.map(x=>-x)},
      {page:2, text:'match', vector:v}
    ]})
    await db.close()
    db = open()
    try {
      const results = await search(db, {model:id, vector:v})
      if (results.length !== 2 || results[0].page !== 2 || results[0].score < 0.999)
        throw Error('Persistence or similarity check failed')
      console.log('PASS: pgvector saved, reopened and ranked 384-dimensional vectors.')
    } finally {
      await db.query('DELETE FROM documents WHERE id=$1', [id])
    }
  } else if (command === 'list') {
    const {rows} = await db.query(`SELECT d.id, d.name, count(*)::int AS passages
      FROM documents d JOIN passages p ON d.id=p.document_id
      GROUP BY d.id ORDER BY d.created_at DESC`)
    console.log(JSON.stringify(rows))
  } else if (command === 'save') {
    await save(db, JSON.parse(readFileSync(0,'utf8')))
    console.log('Saved.')
  } else if (command === 'search') {
    console.log(JSON.stringify(await search(db, JSON.parse(readFileSync(0,'utf8')))))
  } else throw Error('Expected check, list, save or search')
} finally {
  await db.close()
}
