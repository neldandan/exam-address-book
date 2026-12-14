# Address Book API

## How to Run Application

Requirements: Python 3.12+. Developed and tested on 3.12; newer versions should work. Older versions are untested.

```bash
python -m venv venv
venv\Scripts\activate          # Windows (source venv/bin/activate else Linux/Mac)
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Testing the application 
Navigate to the swagger endpoint: http://localhost:8000/docs. 

Fill in request details according to API operation.

## Sample operations

### Create an address

```bash
curl -X POST http://localhost:8000/addresses \
  -H "Content-Type: application/json" \
  -d '{"name": "Rizal Park", "latitude": 14.5831, "longitude": 120.9794}'
```

```json
{"id": 1, "name": "Rizal Park", "latitude": 14.5831, "longitude": 120.9794}
```


### Update an address (200)

Specify address ID. Send only the fields to change.

```bash
curl -X PATCH http://localhost:8000/addresses/2 \
  -H "Content-Type: application/json" \
  -d '{"name": "Ayala Triangle"}'
```

```json
{"id": 2, "name": "Ayala Triangle", "latitude": 14.5547, "longitude": 121.0244}
```

### Search nearby (200)

Addresses within 10 km of central Manila.

```bash
curl "http://localhost:8000/addresses?lat=14.5995&lon=120.9842&distance_km=10"
```

```json
[
  {"id": 1, "name": "Rizal Park", "latitude": 14.5831, "longitude": 120.9794, "distance_km": 1.895},
  {"id": 2, "name": "Ayala Triangle", "latitude": 14.5547, "longitude": 121.0244, "distance_km": 6.598}
]
```

### Delete an address

```bash
curl -X DELETE http://localhost:8000/addresses/3  
```


