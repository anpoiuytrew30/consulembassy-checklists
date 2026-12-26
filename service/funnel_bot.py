#!/usr/bin/env python3
"""@Consul111bot, 26.12.2026 (funnel-v1): «Цены» -> «В меню» открывает меню; вопрос о цене визы ведёт к проверке документов.
Код оплаты не меняется. Запуск: python3 -I funnel_bot.py <bot.py>"""
import sys
P = sys.argv[1]; s = open(P, encoding='utf-8').read()
def out(m): print(m)
A = [
 ('finish', '''    def _finish(self, conversation: Conversation) -> None:
        flow = self._flow(conversation)
        if flow is None:
            self._reset_to_menu(conversation)
            return
''', '''    def _finish(self, conversation: Conversation) -> None:
        flow = self._flow(conversation)
        if flow is None or flow.name == "prices":  # funnel-v1: у «Цен» кнопка «В меню» открывает меню
            self._reset_to_menu(conversation)
            return
'''),
 ('message', '''        if conversation is None:
            self.api.send_message(chat_id, t(DEFAULT_LANGUAGE, "error.no_active"))
            return

        if conversation.state != FLOW:
            self.api.send_message(conversation.chat_id, t(conversation.language, "error.use_buttons"))
''', '''        if self._visa_price_question(chat_id, user, conversation, text):
            return

        if conversation is None:
            self.api.send_message(chat_id, t(DEFAULT_LANGUAGE, "error.no_active"))
            return

        if conversation.state != FLOW:
            self.api.send_message(conversation.chat_id, t(conversation.language, "error.use_buttons"))
'''),
 ('method', '''    def _handle_command(
        self,
        command: str,
''', '''    # funnel-v1: «сколько стоит виза?» -> проверка документов. Ответы внутри анкеты не перехватываем.
    def _visa_price_question(self, chat_id: int, user: dict[str, Any], conversation: Conversation | None, text: str) -> bool:
        low = text.lower()
        language = None
        if re.search(r"\\bвиз", low) and re.search(r"сколько|сто[ия]т|стоимост|\\bцен|почем|почём|прайс", low):
            language = "ru"
        elif re.search(r"\\bvisa", low) and re.search(r"how much|price|cost|\\bfee", low):
            language = "en"
        elif re.search(r"تأشير|فيزا|تاشير", low) and re.search(r"كم|سعر|تكلف|رسوم|ثمن", low):
            language = "ar"
        if language is None or services.get("situation_check") is None:
            return False
        if conversation is not None and conversation.state == FLOW:
            step = self._current_step(conversation)
            if step is not None and step.kind in {TEXT, DATE}:
                return False
        if conversation is None:
            user_id = int(user["id"])
            conversation = Conversation(
                chat_id=chat_id,
                user_id=user_id,
                username=str(user.get("username") or ""),
                first_name=str(user.get("first_name") or ""),
                last_name=str(user.get("last_name") or ""),
                started_at=datetime.now().astimezone(),
                draft_dir=self._new_draft_dir(user_id),
            )
            conversation.language = language
            conversation.state = MENU
            self.conversations[self._key(chat_id, user_id)] = conversation
        language = conversation.language
        price = pricing.format_total("situation_check", {}, language) or ""
        words = {
            "ru": ("Стоимость самой визы зависит от её вида и страны подачи, её называет консульство.\\n\\n"
                   "Мы можем письменно проверить Ваши документы до подачи и подсказать, что исправить. Стоимость проверки: {price}",
                   "Проверить документы для визы", "Все цены на наши услуги"),
            "en": ("The cost of the visa itself depends on its type and on the country where you apply; the consulate names it.\\n\\n"
                   "We can review your documents in writing before you apply and tell you what to correct. Price of the review: {price}",
                   "Review my visa documents", "All our prices"),
            "ar": ("تعتمد تكلفة التأشيرة نفسها على نوعها وعلى بلد التقديم، والقنصلية هي التي تحددها.\\n\\n"
                   "يمكننا مراجعة مستنداتكم كتابيًا قبل التقديم وإخباركم بما يجب تصحيحه. سعر المراجعة: {price}",
                   "مراجعة مستندات التأشيرة", "جميع أسعار خدماتنا"),
        }
        body, check, prices = words.get(language, words["ru"])
        self.api.send_message(
            chat_id,
            body.replace("{price}", str(price)),
            inline_keyboard([[(check, "svc:situation_check")], [(prices, "svc:prices")]]),
        )
        return True

    def _handle_command(
        self,
        command: str,
'''),
]
if 'funnel-v1' in s: out('FUNNEL_BOT_OK already')
else:
    bad = [(n, s.count(o)) for n, o, _ in A if s.count(o) != 1]
    if bad: out('FUNNEL_BOT_FAIL %s' % bad)
    else:
        for _, o, w in A: s = s.replace(o, w)
        try: compile(s, P, 'exec'); open(P, 'w', encoding='utf-8').write(s); out('FUNNEL_BOT_OK')
        except SyntaxError as e: out('FUNNEL_BOT_FAIL %s' % e)
