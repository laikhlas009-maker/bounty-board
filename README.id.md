# Fastify – Dokumentasi Bahasa Indonesia

Fastify adalah framework web Node.js yang cepat dan ringan, dirancang untuk memberikan performa tinggi dengan overhead yang sangat rendah. Fastify memanfaatkan **schema validation**, **hooks**, dan **plugins** untuk memudahkan pembuatan aplikasi web yang skalabel.

## Fitur Utama

- **Kecepatan Tinggi** – Fastify dirancang untuk menjadi salah satu framework Node.js tercepat.
- **Schema‑based Validation** – Validasi otomatis request/response menggunakan JSON Schema.
- **Plugin Architecture** – Mudah menambahkan fungsionalitas melalui plugin yang dapat dipasang ulang.
- **Hooks** – Hook lifecycle yang fleksibel untuk mengontrol alur request.
- **Logging Terintegrasi** – Menggunakan Pino untuk logging yang cepat dan terstruktur.

## Instalasi

```bash
npm i fastify
```

atau dengan Yarn:

```bash
yarn add fastify
```

## Contoh Penggunaan

```js
const fastify = require('fastify')({ logger: true })

fastify.get('/', async (request, reply) => {
  return { hello: 'world' }
})

const start = async () => {
  try {
    await fastify.listen({ port: 3000 })
    fastify.log.info(`Server berjalan pada ${fastify.server.address().port}`)
  } catch (err) {
    fastify.log.error(err)
    process.exit(1)
  }
}
start()
```

## Dokumentasi Lengkap

Untuk dokumentasi lengkap, kunjungi: https://www.fastify.io/docs/latest/

## Kontribusi

Kami menyambut kontribusi dari komunitas. Silakan baca [CONTRIBUTING.md](CONTRIBUTING.md) untuk panduan berkontribusi.

---

*Terjemahan ini disediakan untuk membantu pengguna berbahasa Indonesia memahami Fastify dengan lebih baik.*