# ParkiLite API

API REST para gestión de sesiones de estacionamiento por zona.

## Stack

- FastAPI
- SQLite
- Python 3.10+

## Instalación

1. Instalar dependencias:
```bash
pip install -r requirements.txt
```

2. Iniciar el servidor:
```bash
fastapi dev 
```

El servidor se ejecutará en `http://localhost:8000`

## Autenticación

Todas las peticiones requieren el header `x-api-key` con el valor `testkey`

Usuario demo:
- Email: demo@iberopuebla.mx
- API Key: testkey
- Saldo inicial: 300

## Zonas disponibles

- Zona A: 1.5 por minuto, máximo 120 minutos
- Zona B: 1.0 por minuto, máximo 180 minutos

## Endpoints

### Zones

#### GET /zones/

Lista todas las zonas disponibles.

```bash
curl -X GET "http://localhost:8000/zones/" -H "x-api-key: testkey"
```

### Vehicles

#### POST /vehicles/

Crea un nuevo vehículo para el usuario.

```bash
curl -X POST "http://localhost:8000/vehicles/" -H "x-api-key: testkey" -H "Content-Type: application/json" -d "{\"plate\":\"ABC123\"}"
```

#### GET /vehicles/

Lista los vehículos del usuario.

```bash
curl -X GET "http://localhost:8000/vehicles/" -H "x-api-key: testkey"
```

### Parking Sessions

#### POST /sessions/start

Inicia una sesión de estacionamiento.

```bash
curl -X POST "http://localhost:8000/sessions/start" -H "x-api-key: testkey" -H "Content-Type: application/json" -d "{\"plate\":\"ABC123\",\"zone_id\":1}"
```

#### POST /sessions/stop

Detiene una sesión de estacionamiento.

```bash
curl -X POST "http://localhost:8000/sessions/stop" -H "x-api-key: testkey" -H "Content-Type: application/json" -d "{\"session_id\":1}"
```

#### GET /sessions/{id}

Obtiene el detalle de una sesión.

```bash
curl -X GET "http://localhost:8000/sessions/1" -H "x-api-key: testkey"
```

### Wallet

#### POST /wallet/deposit

Aumenta el saldo del usuario.

```bash
curl -X POST "http://localhost:8000/wallet/deposit" -H "x-api-key: testkey" -H "Content-Type: application/json" -d "{\"amount\":100}"
```

## Reglas de negocio

1. Un vehículo solo puede tener una sesión activa a la vez
2. Periodo de gracia: sesiones de 3 minutos o menos tienen costo 0
3. Saldo insuficiente: si el saldo es menor al costo, la sesión queda en estado "pending_payment" y no se descuenta el saldo
4. Multa por exceso: si se excede el tiempo máximo de la zona, la sesión queda en estado "fined" y se aplica una multa fija de 100 adicional al costo

## Estados de sesión

- `active`: sesión en curso
- `completed`: sesión finalizada correctamente
- `pending_payment`: sesión finalizada pero con saldo insuficiente
- `fined`: sesión finalizada con multa por exceder el tiempo máximo

## Ejemplos de flujo completo

### Flujo básico exitoso

1. Listar zonas:
```bash
curl -X GET "http://localhost:8000/zones/" -H "x-api-key: testkey"
```

2. Crear vehículo:
```bash
curl -X POST "http://localhost:8000/vehicles/" -H "x-api-key: testkey" -H "Content-Type: application/json" -d "{\"plate\":\"XYZ789\"}"
```

3. Iniciar sesión en zona A:
```bash
curl -X POST "http://localhost:8000/sessions/start" -H "x-api-key: testkey" -H "Content-Type: application/json" -d "{\"plate\":\"XYZ789\",\"zone_id\":1}"
```

4. Esperar unos minutos

5. Detener sesión:
```bash
curl -X POST "http://localhost:8000/sessions/stop" -H "x-api-key: testkey" -H "Content-Type: application/json" -d "{\"session_id\":1}"
```

6. Consultar detalle de sesión:
```bash
curl -X GET "http://localhost:8000/sessions/1" -H "x-api-key: testkey"
```

### Flujo con depósito de saldo

```bash
curl -X POST "http://localhost:8000/wallet/deposit" -H "x-api-key: testkey" -H "Content-Type: application/json" -d "{\"amount\":500}"
```

## Códigos de error

- `401`: API key requerida o inválida
- `403`: Recurso no pertenece al usuario
- `404`: Recurso no encontrado
- `409`: Conflicto (vehículo duplicado o sesión activa existente)
- `422`: Validación fallida
