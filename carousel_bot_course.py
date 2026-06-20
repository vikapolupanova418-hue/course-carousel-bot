#!/usr/bin/env python3
"""
🎨 Telegram Carousel Bot - БЕСПЛАТНАЯ ВЕРСИЯ
Генерирует карусели из 7 слайдов специально для продажи курса
о контент-маркетинге и создании контента с ИИ
"""

import os
import json
import time
import requests
import anthropic
from datetime import datetime

# API Keys
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY")
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")

# Initialize Anthropic client
anthropic_client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)


def generate_carousel_for_course() -> list[dict]:
    """
    Генерирует 7-слайдную карусель для продажи курса
    Темы: контент, ИИ, батчинг, автоматизация, продажи через контент
    """
    
    # Темы для карусели (по дням недели)
    course_topics = [
        "Почему ты тратишь 7 часов в неделю на контент (когда можно 2 часа)",
        "5 ошибок в создании контента, которые убивают продажи",
        "Как ИИ генерирует контент-план на месяц за час",
        "Батчинг контента: система, которая экономит 10 часов в неделю",
        "Как из никому неизвестного человека стать экспертом в нише",
        "3 шага к карусели, которая продаёт (не просто красивой, а продающей)",
        "Почему без исследования аудитории контент не работает",
        "Сценарий Reels, который цепляет в первые 3 секунды",
        "Как контент становится воронкой продаж",
        "Разница между контентом для галочки и контентом для результата",
    ]
    
    import random
    chosen_topic = random.choice(course_topics)
    
    prompt = f"""
    Создай карусель для Instagram/Telegram из 7 слайдов для продажи онлайн-курса.
    
    Курс: "Контент на неделю за 2 часа" - система создания контента через ИИ за 2 часа вместо 7 часов
    Что учит курс:
    - Исследование ниши и аудитории через ИИ
    - Генерация 50 вирусных идей за 15 минут
    - Батчинг контента (создание недельного плана за один раз)
    - Личный генератор каруселей и рилс в Claude
    - Контент-план на месяц вперед
    
    Тема карусели: "{chosen_topic}"
    
    ВАЖНО:
    - Карусель должна решать боль целевой аудитории (контент-мейкеры, блогеры, фрилансеры, коучи)
    - Слайд 1-2: покажи проблему/боль
    - Слайд 3-5: дай инсайты и мысли, которые резко откликаются
    - Слайд 6: намек на решение (то, что даёт курс)
    - Слайд 7: финал с призывом (ссылка на курс / ДМ / лист ожидания)
    
    Требования к каждому слайду:
    - title: Короткий, цепляющий (до 6 слов)
    - text: 1-2 предложения, живой язык, говори с аудиторией
    - emoji: Подходящий эмодзи
    - image_prompt: Описание для картинки (на английском, 10-12 слов)
    
    Ответь ТОЛЬКО валидным JSON без комментариев:
    [
        {{
            "slide": 1,
            "title": "Заголовок",
            "text": "Текст на русском",
            "emoji": "📌",
            "image_prompt": "description for image"
        }},
        ...
    ]
    
    Всего: 7 слайдов
    """
    
    print("📝 Генерирую карусель для продажи курса...")
    print(f"   Тема: {chosen_topic}")
    
    message = anthropic_client.messages.create(
        model="claude-opus-4-6",
        max_tokens=2500,
        messages=[
            {"role": "user", "content": prompt}
        ]
    )
    
    response_text = message.content[0].text
    
    # Extract JSON
    json_start = response_text.find('[')
    json_end = response_text.rfind(']') + 1
    
    if json_start == -1 or json_end == 0:
        print("❌ Ошибка парсинга JSON")
        return []
    
    slides = json.loads(response_text[json_start:json_end])
    print(f"✅ Создано {len(slides)} слайдов")
    
    return slides


def generate_image_simple(prompt: str, slide_num: int) -> str:
    """
    Генерирует цветную плашку с текстом (полностью бесплатно)
    Цвета для курса: тёплые оттенки (мотивирующие)
    """
    
    print(f"🎨 Создаю картинку для слайда {slide_num}...")
    
    # Мотивирующие цвета для курса о контенте
    colors = [
        "FF6B6B",  # Красный (энергия)
        "FF8C42",  # Оранжевый (вдохновение)
        "FFB347",  # Оранжевый светлый
        "FF6B9D",  # Розовый (успех)
        "C44569",  # Бордовый (сила)
        "F4A460",  # Коралловый (тепло)
        "FF5722",  # Красный оранжевый (динамика)
    ]
    
    color = colors[slide_num % len(colors)]
    text = prompt[:35].replace(" ", "+")
    
    url = f"https://via.placeholder.com/1080x1920/{color}/FFFFFF?text={text}"
    print(f"  ✅ Плашка готова")
    return url


def send_carousel_to_telegram(slides: list[dict]) -> bool:
    """
    Отправляет карусель в Telegram
    """
    
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMediaGroup"
    
    media = []
    
    for i, slide in enumerate(slides):
        image_url = generate_image_simple(slide.get("image_prompt", ""), i + 1)
        
        caption = f"{slide.get('emoji', '📌')} <b>{slide.get('title', '')}</b>\n\n{slide.get('text', '')}"
        
        media.append({
            "type": "photo",
            "media": image_url,
            "caption": caption,
            "parse_mode": "HTML"
        })
        
        time.sleep(0.3)
    
    print("\n📤 Отправляю карусель в Telegram...")
    
    data = {
        "chat_id": TELEGRAM_CHAT_ID,
        "media": json.dumps(media)
    }
    
    response = requests.post(url, data=data)
    
    if response.status_code == 200:
        print("✅ Карусель успешно отправлена!")
        return True
    else:
        print(f"❌ Ошибка отправки: {response.text}")
        return False


def main():
    """Main execution"""
    
    print("=" * 70)
    print("🚀 TELEGRAM CAROUSEL BOT - Для продажи твоего курса")
    print("=" * 70)
    print(f"⏰ Время: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Проверяем ключи
    if not all([ANTHROPIC_API_KEY, TELEGRAM_TOKEN, TELEGRAM_CHAT_ID]):
        print("❌ Ошибка: Не установлены необходимые переменные окружения")
        print("   Нужны:")
        print("   - ANTHROPIC_API_KEY")
        print("   - TELEGRAM_TOKEN")
        print("   - TELEGRAM_CHAT_ID")
        return False
    
    try:
        # Генерируем контент
        slides = generate_carousel_for_course()
        
        if not slides:
            print("❌ Не удалось сгенерировать слайды")
            return False
        
        # Показываем что генерировалось
        print("\n📋 Содержимое карусели:")
        for slide in slides:
            print(f"  [{slide['slide']}] {slide['emoji']} {slide['title']}")
        
        # Отправляем в Telegram
        success = send_carousel_to_telegram(slides)
        
        print("\n" + "=" * 70)
        if success:
            print("✅ КАРУСЕЛЬ ДЛЯ ПРОДАЖИ КУРСА ОТПРАВЛЕНА!")
            print("   Следующая карусель: завтра в 10:00 UTC")
        else:
            print("❌ Что-то пошло не так при отправке")
        print("=" * 70)
        
        return success
        
    except Exception as e:
        print(f"❌ Критическая ошибка: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    main()
