import asyncio
import random
import time
from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import Message

from config import BOT_TOKEN, RP_COOLDOWN

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

rp_cooldowns: dict[tuple[int, int], float] = {}
known_users: dict[str, tuple[int, str]] = {}

RP_ACTIONS: dict[str, list[str]] = {
    "шлепнуть": [
        "🔥 {actor} сочно шлёпнул(а) {target} по ягодицам — эхо услышал весь чат.",
        "👋 {actor} оставил(а) горячий отпечаток ладони на {target}. {target} даже не успел(а) ойкнуть.",
    ],
    "раздеть": [
        "🔥 {actor} медленно расстегнул(а) всё лишнее на {target} — в чате резко стало душно.",
        "🔥 {actor} стянул(а) с {target} последний слой одежды одним движением.",
    ],
    "прижать": [
        "😈 {actor} жёстко прижал(а) {target} к стенке и прошептал(а) что-то неприлично громкое.",
        "🔥 {actor} зажал(а) {target} в углу, не оставив шансов на побег.",
    ],
    "лизануть": [
        "👅 {actor} нагло лизнул(а) {target} от шеи до ключиц — {target} завис(ла).",
        "💦 {actor} оставил(а) влажный след на {target} прямо на глазах у всех.",
    ],
    "отшлепать": [
        "🧨 {actor} устроил(а) {target} показательную порку через колено — счёт пошёл на десятки.",
        "🔥 {actor} отшлёпал(а) {target} так, что пришлось остужать филейную часть.",
    ],
    "соблазнить": [
        "💋 {actor} включил(а) режим максимального соблазнения рядом с {target}. Сопротивление бесполезно.",
        "🍷 {actor} одним взглядом и фразой заставил(а) {target} забыть про правила чата.",
    ],
    "связать": [
        "⛓️ {actor} аккуратно, но туго связал(а) {target} — теперь {target} полностью во власти чата.",
        "🪢 {actor} устроил(а) {target} связывание в лучших традициях закрытых вечеринок.",
    ],
    "засосать": [
        "👄 {actor} впечатался(ась) в губы {target} так, что на память остался жирный засос.",
        "🔥 {actor} устроил(а) с {target} страстный засос на всю ленту.",
    ],
    "наказать": [
        "⚡ {actor} сурово наказал(а) {target} за плохое поведение в чате.",
        "😈 {actor} выписал(а) {target} жёсткое наказание — остальные притихли.",
    ],
    "трахнуть_рп": [
        "💥 {actor} устроил(а) с {target} максимально откровенный РП-марафон до утра.",
        "🔥 {actor} и {target} превратили чат в съёмочную площадку 18+.",
    ],
    "укусить": [
        "🦷 {actor} больно, но сладко укусил(а) {target} за мочку уха.",
        "😈 {actor} оставил(а) зубки на шее {target} — следы останутся надолго.",
    ],
    "повалить": [
        "💥 {actor} сбил(а) {target} с ног и накрыл(а) собой прямо посреди комнаты.",
        "🔥 {actor} повалил(а) {target} на диван без лишних прелюдий.",
    ],
    "залапать": [
        "👐 {actor} бесцеремонно залапал(а) {target} со всех сторон.",
        "🔥 Руки {actor} исследовали каждый сантиметр {target}.",
    ],
    "потрогать": [
        "✋ {actor} медленно провёл(а) ладонью по талии и бёдрам {target}.",
        "😏 {actor} проверил(а) {target} на чувствительность одним прикосновением.",
    ],
    "сжать": [
        "✊ {actor} крепко сжал(а) {target} за бёдра, притянув вплотную.",
        "🔥 {actor} сжал(а) {target} так, что перехватило дыхание.",
    ],
    "задушить_поцелуями": [
        "💋 {actor} буквально задушил(а) {target} горячими поцелуями.",
        "🔥 {actor} не дал(а) {target} перевести дух от серии поцелуев.",
    ],
    "поцеловать_в_шею": [
        "😘 {actor} горячо поцеловал(а) {target} в шею — по коже пробежали мурашки.",
        "🔥 {actor} оставил(а) цепочку поцелуев от уха до ключиц {target}.",
    ],
    "расстегнуть": [
        "🧷 {actor} одним ловким движением расстегнул(а) всё, что мешало на {target}.",
        "😏 {actor} медленно потянул(а) за молнию на {target}.",
    ],
    "сорвать": [
        "💥 {actor} сорвал(а) с {target} лишнее, будто на съёмках ночного кино.",
        "🔥 {actor} не стал(а) церемониться и сорвал(а) всё с {target}.",
    ],
    "заткнуть": [
        "🤫 {actor} прикрыл(а) рот {target} ладонью, прервав все возражения.",
        "😈 {actor} заткнул(а) {target} самым неприличным способом.",
    ],
    "приковать": [
        "⛓️ {actor} приковал(а) {target} наручниками к изголовью — побег отменяется.",
        "🔥 {actor} зафиксировал(а) {target} в самом неудобном и горячем положении.",
    ],
    "выпороть": [
        "🧨 {actor} устроил(а) {target} жёсткую порку ремнём — чат замер.",
        "🔥 {actor} выпорол(а) {target} за все прошлые грехи.",
    ],
    "оседлать": [
        "🏇 {actor} нагло оседлал(а) {target} прямо на глазах у всей беседы.",
        "🔥 {actor} взял(а) управление {target} полностью в свои руки.",
    ],
    "зажать": [
        "😈 {actor} зажал(а) {target} между собой и стеной — выходов ноль.",
        "🔥 {actor} плотно зажал(а) {target} в объятиях.",
    ],
    "облизать": [
        "👅 {actor} медленно облизал(а) губы, глядя прямо в глаза {target}.",
        "💦 {actor} провёл(а) языком по скуле и подбородку {target}.",
    ],
    "нашептать": [
        "🎙️ {actor} наклонился(ась) к уху {target} и нашептал(а) такую пошлость, что {target} покраснел(а).",
        "😈 Голос {actor} заставил(а) {target} дрожать от каждого слова.",
    ],
    "спровоцировать": [
        "😏 {actor} мастерски спровоцировал(а) {target} на откровенный ответ.",
        "🔥 {actor} бросил(а) {target} вызов, от которого невозможно отказаться.",
    ],
    "заманить": [
        "🕯️ {actor} заманил(а) {target} в тёмный угол — свет больше не нужен.",
        "🍷 {actor} одним жестом сманил(а) {target} за кулисы чата.",
    ],
    "уложить": [
        "🛏️ {actor} аккуратно, но властно уложил(а) {target} на спину.",
        "🔥 {actor} уложил(а) {target} и не собирается отпускать до утра.",
    ],
    "раззадорить": [
        "⚡ {actor} так раззадорил(а) {target}, что искры посыпались по всему чату.",
        "🔥 {actor} нажал(а) на все кнопки {target}.",
    ],
    "помассировать": [
        "💆 {actor} сделал(а) {target} слишком откровенный массаж с намёком на продолжение.",
        "🔥 Пальцы {actor} заставили {target} забыть обо всём.",
    ],
    "потянуть": [
        "🧲 {actor} резко потянул(а) {target} за ремень прямо к себе.",
        "🔥 {actor} притянул(а) {target} вплотную без единого слова.",
    ],
    "зацеловать": [
        "💋 {actor} зацеловал(а) {target} так, что кругом пошла голова.",
        "🔥 {actor} накрыл(а) {target} волной страстных поцелуев.",
    ],
    "испачкать": [
        "🎨 {actor} оставил(а) на {target} горячие следы помады и не только.",
        "💦 {actor} с головы до ног испачкал(а) {target} в страсти.",
    ],
    "подчинить": [
        "👑 {actor} полностью подчинил(а) себе {target} одним взглядом.",
        "😈 {actor} доказал(а), кто здесь главный — {target} сдался.",
    ],
}


def mention(user_id: int, name: str) -> str:
    safe = name.replace("<", "").replace(">", "")
    return f'<a href="tg://user?id={user_id}">{safe}</a>'


def remember_user(user_id: int, username: str | None, full_name: str) -> None:
    if username:
        known_users[username.lstrip("@").lower()] = (user_id, full_name)


async def resolve_target(message: Message, arg: str | None) -> tuple[int, str] | None:
    if message.reply_to_message and message.reply_to_message.from_user:
        u = message.reply_to_message.from_user
        if u.is_bot:
            return None
        remember_user(u.id, u.username, u.full_name)
        return u.id, u.full_name

    if arg:
        clean = arg.strip()
        if clean.startswith("@"):
            key = clean.lstrip("@").lower()
            if key in known_users:
                return known_users[key]
        elif clean.isdigit():
            uid = int(clean)
            return uid, f"Игрок {uid}"
    return None


@dp.message(Command("start", "help", "rp_list"))
async def cmd_help(message: Message) -> None:
    u = message.from_user
    if u:
        remember_user(u.id, u.username, u.full_name)

    cmds = sorted(RP_ACTIONS.keys())
    formatted = ", ".join(f"<code>/{c}</code>" for c in cmds)
    text = (
        "<b>18+ РП-команды</b> (ответом на сообщение или <code>/команда @юзер</code>):\n\n"
        f"{formatted}"
    )
    await message.answer(text, parse_mode="HTML")


@dp.message(Command(*RP_ACTIONS.keys()))
async def cmd_rp(message: Message) -> None:
    actor = message.from_user
    if not actor or not message.text:
        return
    remember_user(actor.id, actor.username, actor.full_name)

    cmd = message.text.split()[0].lstrip("/").split("@")[0].lower()
    parts = message.text.split(maxsplit=1)
    arg = parts[1] if len(parts) > 1 else None

    target = await resolve_target(message, arg)
    if not target:
        await message.answer("Ответь на сообщение игрока или укажи <code>@username</code>.", parse_mode="HTML")
        return

    target_id, target_name = target
    key = (message.chat.id, actor.id)
    now = time.monotonic()
    left = RP_COOLDOWN - (now - rp_cooldowns.get(key, 0.0))
    if left > 0:
        await message.answer(f"Подожди {left:.1f} сек.")
        return
    rp_cooldowns[key] = now

    template = random.choice(RP_ACTIONS[cmd])
    line = template.format(
        actor=mention(actor.id, actor.full_name),
        target=mention(target_id, target_name),
    )
    await message.answer(line, parse_mode="HTML")


async def main() -> None:
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
