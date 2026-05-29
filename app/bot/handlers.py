from aiogram import Router
from aiogram.filters import Command, CommandObject
from aiogram.types import Message
from sqlalchemy import select

from app.bot.keyboards import main_keyboard
from app.core.config import get_settings
from app.db.session import AsyncSessionLocal
from app.models.report import Report
from app.services.pipeline_service import PipelineService
from app.services.telegram_service import split_message

router = Router()


def _has_access(message: Message) -> bool:
    settings = get_settings()
    return bool(message.chat and message.chat.id in settings.allowed_chat_ids)


async def _send_long(message: Message, text: str) -> None:
    for chunk in split_message(text):
        await message.answer(chunk)


@router.message(Command("start"))
async def start(message: Message) -> None:
    await message.answer(
        "Привет. Я бот для AI-мониторинга инфоповодов по GEO. Используй /help, чтобы посмотреть команды.",
        reply_markup=main_keyboard(),
    )


@router.message(Command("help"))
async def help_command(message: Message) -> None:
    await message.answer(
        "/latest — последний отчёт\n"
        "/run_all — запустить мониторинг по всем активным GEO\n"
        "/run_geo <geo_id> — запустить мониторинг по конкретному GEO"
    )


@router.message(Command("latest"))
async def latest(message: Message) -> None:
    if not _has_access(message):
        await message.answer("Нет доступа")
        return
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Report).order_by(Report.generated_at.desc(), Report.id.desc()).limit(1))
        report = result.scalar_one_or_none()
    if not report:
        await message.answer("Отчётов пока нет")
        return
    await _send_long(message, report.markdown_content)


@router.message(Command("run_all"))
async def run_all(message: Message) -> None:
    if not _has_access(message):
        await message.answer("Нет доступа")
        return
    await message.answer("Запускаю мониторинг по всем активным GEO")
    async with AsyncSessionLocal() as session:
        results = await PipelineService(session).run_all(notify_telegram=False)
    lines = ["Результат запуска:"]
    for item in results:
        if item.status == "completed":
            lines.append(f"- GEO {item.geo_id}: отчёт {item.report_id}")
        else:
            lines.append(f"- GEO {item.geo_id}: ошибка {item.error}")
    await message.answer("\n".join(lines))


@router.message(Command("run_geo"))
async def run_geo(message: Message, command: CommandObject) -> None:
    if not _has_access(message):
        await message.answer("Нет доступа")
        return
    if not command.args:
        await message.answer("Использование: /run_geo 1")
        return
    if not command.args.strip().isdigit():
        await message.answer("geo_id должен быть числом")
        return
    geo_id = int(command.args.strip())
    async with AsyncSessionLocal() as session:
        result = await PipelineService(session).run_for_geo(geo_id, notify_telegram=False)
        report = await session.get(Report, result.report_id)
    await message.answer(
        f"Готово: GEO {result.geo_id}, отчёт {result.report_id}, инфоповодов {result.info_reasons_count}, идей {result.angles_count}."
    )
    if report:
        await _send_long(message, report.markdown_content)
