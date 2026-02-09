# KIT Server

## Quick start

```bash
KIT_MODEL_DIR=/path/to/local/model ./run.sh
```

Optional environment variables:

- `HOST` (default: `0.0.0.0`)
- `PORT` (default: `8000`)

Example:

```bash
KIT_MODEL_DIR=/path/to/local/model HOST=127.0.0.1 PORT=9000 ./run.sh
```

## API

- `GET /` - health response
- `POST /convert` - convert input text

Example request:

```bash
curl -X POST http://localhost:8000/convert \
  -H "Content-Type: application/json" \
  -d '{"text":"אדם"}'
```


## Troubleshooting

If FastAPI reports `Form data requires "python-multipart" to be installed`, install/update dependencies again:

```bash
pip install -r requirements.txt
```
