# Billetera digital con Algorand (ALGO + ASA)

Este proyecto crea una **billetera digital simple** en Python para:

- Crear una cuenta Algorand.
- Consultar balance de ALGO y assets (ASA).
- Hacer opt-in a un ASA.
- Enviar ALGO o ASA.

## Instalación

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Configuración de red

Por defecto usa TestNet con Algonode:

- `ALGOD_ADDRESS=https://testnet-api.algonode.cloud`
- `ALGOD_TOKEN=` (vacío)

Si usas otro proveedor, exporta variables:

```bash
export ALGOD_ADDRESS="https://<tu_nodo_algod>"
export ALGOD_TOKEN="<tu_token>"
```

## Uso

### 1) Crear billetera

```bash
python wallet_algorand.py create
```

Se genera `wallet.json` con la dirección y credenciales de la cuenta.

> ⚠️ Guarda la frase mnemónica fuera de línea y no compartas `wallet.json`.

### 2) Consultar balance

```bash
python wallet_algorand.py balance
```

O de otra cuenta:

```bash
python wallet_algorand.py balance --address <DIRECCION>
```

### 3) Opt-in a un asset (ASA)

```bash
python wallet_algorand.py opt-in --asset-id <ASSET_ID>
```

### 4) Enviar ALGO

```bash
python wallet_algorand.py send-algo --to <DIRECCION> --amount 100000
```

`100000` microALGOs = `0.1 ALGO`.

### 5) Enviar ASA

```bash
python wallet_algorand.py send-asset --to <DIRECCION> --asset-id <ASSET_ID> --amount 10
```

## Notas

- Para operar en MainNet cambia el `ALGOD_ADDRESS` a un endpoint de MainNet.
- La cuenta debe tener fondos para comisiones de red.
- Este ejemplo es educativo. Para producción: cifrado fuerte, gestión segura de claves y HSM/KMS.
