"""Billetera digital básica para gestionar ALGO y Algorand Standard Assets (ASA).

Requisitos:
- pip install py-algorand-sdk
- Configurar variables de entorno:
    ALGOD_ADDRESS (ej. https://testnet-api.algonode.cloud)
    ALGOD_TOKEN   (vacío para nodos públicos como algonode)

Uso rápido:
    python wallet_algorand.py create
    python wallet_algorand.py balance --address <DIRECCION>
"""

from __future__ import annotations

import argparse
import base64
import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from algosdk import account, mnemonic
from algosdk.transaction import AssetTransferTxn, PaymentTxn, wait_for_confirmation
from algosdk.v2client import algod


WALLET_FILE = Path("wallet.json")


@dataclass
class Wallet:
    address: str
    private_key: str
    mnemonic_phrase: str

    def as_dict(self) -> dict[str, str]:
        return {
            "address": self.address,
            "private_key_b64": base64.b64encode(self.private_key.encode()).decode(),
            "mnemonic": self.mnemonic_phrase,
        }

    @staticmethod
    def from_dict(data: dict[str, Any]) -> "Wallet":
        private_key = base64.b64decode(data["private_key_b64"]).decode()
        return Wallet(
            address=data["address"],
            private_key=private_key,
            mnemonic_phrase=data["mnemonic"],
        )


def algod_client() -> algod.AlgodClient:
    address = os.getenv("ALGOD_ADDRESS", "https://testnet-api.algonode.cloud")
    token = os.getenv("ALGOD_TOKEN", "")
    headers = {"X-API-Key": token} if token else None
    return algod.AlgodClient(token=token, algod_address=address, headers=headers)


def create_wallet(file_path: Path = WALLET_FILE) -> Wallet:
    private_key, address = account.generate_account()
    phrase = mnemonic.from_private_key(private_key)
    wallet = Wallet(address=address, private_key=private_key, mnemonic_phrase=phrase)
    file_path.write_text(json.dumps(wallet.as_dict(), indent=2), encoding="utf-8")
    return wallet


def load_wallet(file_path: Path = WALLET_FILE) -> Wallet:
    if not file_path.exists():
        raise FileNotFoundError(
            f"No existe {file_path}. Ejecuta primero: python wallet_algorand.py create"
        )
    return Wallet.from_dict(json.loads(file_path.read_text(encoding="utf-8")))


def get_account_balance(client: algod.AlgodClient, address: str) -> dict[str, Any]:
    info = client.account_info(address)
    return {
        "address": address,
        "algo_micro": info.get("amount", 0),
        "assets": info.get("assets", []),
    }


def send_algo(
    client: algod.AlgodClient,
    sender: Wallet,
    receiver: str,
    amount_microalgos: int,
) -> str:
    params = client.suggested_params()
    txn = PaymentTxn(
        sender=sender.address,
        sp=params,
        receiver=receiver,
        amt=amount_microalgos,
    )
    signed = txn.sign(sender.private_key)
    txid = client.send_transaction(signed)
    wait_for_confirmation(client, txid, 4)
    return txid


def opt_in_asset(client: algod.AlgodClient, wallet: Wallet, asset_id: int) -> str:
    params = client.suggested_params()
    txn = AssetTransferTxn(
        sender=wallet.address,
        sp=params,
        receiver=wallet.address,
        amt=0,
        index=asset_id,
    )
    signed = txn.sign(wallet.private_key)
    txid = client.send_transaction(signed)
    wait_for_confirmation(client, txid, 4)
    return txid


def send_asset(
    client: algod.AlgodClient,
    sender: Wallet,
    receiver: str,
    asset_id: int,
    amount: int,
) -> str:
    params = client.suggested_params()
    txn = AssetTransferTxn(
        sender=sender.address,
        sp=params,
        receiver=receiver,
        amt=amount,
        index=asset_id,
    )
    signed = txn.sign(sender.private_key)
    txid = client.send_transaction(signed)
    wait_for_confirmation(client, txid, 4)
    return txid


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Billetera digital de Algorand")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("create", help="Crea una nueva billetera local")

    balance_parser = sub.add_parser("balance", help="Consulta balance ALGO y ASAs")
    balance_parser.add_argument("--address", required=False, help="Dirección a consultar")

    send_algo_parser = sub.add_parser("send-algo", help="Envía ALGO")
    send_algo_parser.add_argument("--to", required=True, help="Dirección destino")
    send_algo_parser.add_argument("--amount", required=True, type=int, help="Monto en microALGOs")

    optin_parser = sub.add_parser("opt-in", help="Opt-in a un asset")
    optin_parser.add_argument("--asset-id", required=True, type=int, help="ID del asset ASA")

    send_asset_parser = sub.add_parser("send-asset", help="Envía un ASA")
    send_asset_parser.add_argument("--to", required=True, help="Dirección destino")
    send_asset_parser.add_argument("--asset-id", required=True, type=int, help="ID del asset ASA")
    send_asset_parser.add_argument("--amount", required=True, type=int, help="Cantidad del asset")

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    client = algod_client()

    if args.command == "create":
        wallet = create_wallet()
        print("Billetera creada en wallet.json")
        print(f"Dirección: {wallet.address}")
        print("Guarda tu frase mnemónica en un lugar seguro:")
        print(wallet.mnemonic_phrase)
        return

    if args.command == "balance":
        address = args.address
        if not address:
            address = load_wallet().address
        print(json.dumps(get_account_balance(client, address), indent=2))
        return

    wallet = load_wallet()

    if args.command == "send-algo":
        txid = send_algo(client, wallet, args.to, args.amount)
        print(f"ALGO enviado. txid={txid}")
    elif args.command == "opt-in":
        txid = opt_in_asset(client, wallet, args.asset_id)
        print(f"Opt-in realizado. txid={txid}")
    elif args.command == "send-asset":
        txid = send_asset(client, wallet, args.to, args.asset_id, args.amount)
        print(f"Asset enviado. txid={txid}")


if __name__ == "__main__":
    main()
