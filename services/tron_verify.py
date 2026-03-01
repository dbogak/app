"""
Проверка TRC20 USDT платежа по хэшу транзакции через TronScan API.
"""
import logging
from typing import Any

import aiohttp

logger = logging.getLogger(__name__)

TRONSCAN_TX_INFO = "https://apilist.tronscanapi.com/api/transaction-info?hash={hash}"
TRONSCAN_TRC20_TRANSFERS = (
    "https://apilist.tronscanapi.com/api/token_trc20/transfers"
    "?toAddress={to_address}&limit=20&start=0"
)
USDT_TRC20_CONTRACT = "TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t"
USDT_DECIMALS = 6


async def verify_trc20_usdt(
    tx_hash: str,
    to_address: str,
    min_amount_usdt: float,
) -> tuple[bool, str]:
    """
    Проверяет, что транзакция — успешный перевод USDT-TRC20 на наш адрес не меньше суммы.

    Возвращает (True, "") при успехе, (False, "причина") при ошибке.
    """
    tx_hash = (tx_hash or "").strip()
    if len(tx_hash) < 10 or not all(c in "0123456789abcdefABCDEF" for c in tx_hash):
        return False, "Некорректный формат хэша транзакции."

    to_address = (to_address or "").strip()
    if not to_address:
        return False, "Не указан адрес получателя."

    async with aiohttp.ClientSession() as session:
        # 1) Проверяем, что транзакция существует и успешна
        url_tx = TRONSCAN_TX_INFO.format(hash=tx_hash)
        try:
            async with session.get(url_tx, timeout=aiohttp.ClientTimeout(total=15)) as resp:
                if resp.status != 200:
                    return False, "Транзакция не найдена или сервис недоступен."
                data: dict[str, Any] = await resp.json()
        except aiohttp.ClientError as e:
            logger.warning("TronScan request failed: %s", e)
            return False, "Не удалось проверить транзакцию. Попробуй позже."

        if not data.get("hash"):
            return False, "Транзакция не найдена в сети."

        if not data.get("confirmed", True):
            return False, "Транзакция ещё не подтверждена. Подожди несколько минут."

        if data.get("revert") or (data.get("contractRet") or "").upper() != "SUCCESS":
            return False, "Транзакция не прошла (revert или ошибка)."

        # 2) Ищем TRC20-перевод на наш адрес: в trc20TransferInfo или через список переводов
        trc20_list = data.get("trc20TransferInfo") or []
        our_transfer = None
        for t in trc20_list:
            if not isinstance(t, dict):
                continue
            to_addr = (t.get("to_address") or t.get("toAddress") or "").strip()
            if to_addr != to_address:
                continue
            contract = (t.get("contract_address") or t.get("contractAddress") or "").strip()
            if contract != USDT_TRC20_CONTRACT:
                continue
            our_transfer = t
            break

        if our_transfer is None:
            # Альтернатива: запрос списка переводов на наш адрес и поиск по хэшу
            url_transfers = TRONSCAN_TRC20_TRANSFERS.format(to_address=to_address)
            try:
                async with session.get(
                    url_transfers, timeout=aiohttp.ClientTimeout(total=15)
                ) as resp:
                    if resp.status != 200:
                        return False, "Не удалось загрузить данные перевода."
                    body = await resp.json()
            except aiohttp.ClientError as e:
                logger.warning("TronScan transfers request failed: %s", e)
                return False, "Не удалось проверить перевод. Попробуй позже."

            for item in (body.get("token_transfers") or body.get("data") or []):
                if not isinstance(item, dict):
                    continue
                if (item.get("transaction_id") or item.get("hash") or "").strip() != tx_hash:
                    continue
                to_addr = (item.get("to_address") or item.get("to") or "").strip()
                if to_addr != to_address:
                    continue
                contract = (item.get("contract_address") or item.get("id") or "").strip()
                if contract != USDT_TRC20_CONTRACT:
                    continue
                our_transfer = item
                break

        if our_transfer is None:
            return False, "В этой транзакции нет перевода USDT на наш кошелёк."

        # Сумма: amount_str / quant в минимальных единицах (6 знаков для USDT)
        amount_raw = our_transfer.get("amount_str") or our_transfer.get("quant") or our_transfer.get("amount") or "0"
        if isinstance(amount_raw, (int, float)):
            amount_raw = str(int(amount_raw))
        try:
            amount_smallest = int(amount_raw)
        except (ValueError, TypeError):
            return False, "Не удалось прочитать сумму перевода."

        amount_usdt = amount_smallest / (10**USDT_DECIMALS)
        if amount_usdt < min_amount_usdt - 0.01:
            return False, f"Сумма перевода {amount_usdt:.2f} USDT меньше требуемой {min_amount_usdt:.2f} USDT."

    return True, ""
