import asyncio
import random
from config import MIN_DELAY, MAX_DELAY
from logger import logger


class Dispatcher:
    def __init__(self, account_manager, targets: list):
        self.account_manager = account_manager
        self.targets = targets
        self.queue = asyncio.Queue()
        self.running = False

    async def enqueue(self, message_data: dict):
        await self.queue.put(message_data)
        logger.info(f"📥 Message queued. Queue size: {self.queue.qsize()}")

    async def run(self):
        self.running = True
        logger.info("🚀 Dispatcher started. Waiting for messages...")

        while self.running:
            try:
                message_data = await self.queue.get()

                logger.info(f"📤 Starting dispatch to {len(self.targets)} targets...")
                for i, target in enumerate(self.targets, 1):
                    if not self.running: break
                    await self.account_manager.send_message(
                        target=target,
                        from_chat_id=message_data.get("from_chat_id"),
                        message_id=message_data.get("message_id"),
                    )
                    if i < len(self.targets):
                        delay = random.randint(MIN_DELAY, MAX_DELAY)
                        logger.info(f"  ⏳ Waiting {delay}s before next target...")
                        await asyncio.sleep(delay)

                logger.info("✅ Dispatch round complete.")
                self.queue.task_done()

            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"System Error: {e}")
                await asyncio.sleep(5)

    def stop(self):
        self.running = False
