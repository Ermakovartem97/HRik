# answer_enhancer.py
"""
Модуль для улучшения качества ответов AI-ассистента.
Добавляет контекст, инсайты и рекомендации к сухим данным.
"""
import re
from typing import Dict, Any, Optional
from database import DatabaseManager


class AnswerEnhancer:
    """Класс для обогащения ответов контекстом и инсайтами"""
    
    def __init__(self, db_path: str):
        self.db = DatabaseManager(db_path)
        self._company_stats_cache = None
    
    def enhance_answer(self, raw_answer: str, command: Dict[str, Any], user_query: str) -> str:
        """
        Обогащает сырой ответ дополнительным контекстом и анализом.
        
        Args:
            raw_answer: Исходный ответ от инструментов
            command: Команда, которая была выполнена
            user_query: Исходный запрос пользователя
            
        Returns:
            Улучшенный ответ с контекстом и инсайтами
        """
        if raw_answer.startswith("❌"):
            return raw_answer
        
        action = command.get('action', '')
        parameters = command.get('parameters', {})
        
        # Добавляем заголовок с контекстом вопроса
        enhanced = self._add_contextual_header(user_query, raw_answer)
        
        # Добавляем основной ответ
        enhanced += raw_answer
        
        # Добавляем инсайты в зависимости от типа запроса
        if action == 'calculate':
            enhanced = self._enhance_calculation(enhanced, parameters, raw_answer)
        elif action == 'compare':
            enhanced = self._enhance_comparison(enhanced, parameters, raw_answer)
        elif action == 'get_stats':
            enhanced = self._enhance_statistics(enhanced, parameters, raw_answer)
        elif action == 'time_series':
            enhanced = self._enhance_time_series(enhanced, parameters, raw_answer)
        
        # Добавляем footer с подсказками
        enhanced = self._add_helpful_footer(enhanced, action, parameters)
        
        return enhanced
    
    def _add_contextual_header(self, user_query: str, raw_answer: str) -> str:
        """Добавляет контекстный заголовок к ответу"""
        # Извлекаем числа из ответа для более информативного заголовка
        numbers = re.findall(r'(\d[\d\s]*)', raw_answer)
        
        if 'сколько' in user_query.lower() or 'численность' in user_query.lower():
            return "👥 **Информация о численности:**\n\n"
        elif 'текучест' in user_query.lower():
            return "📉 **Анализ текучести:**\n\n"
        elif 'средн' in user_query.lower():
            return "📊 **Средние показатели:**\n\n"
        elif 'сравн' in user_query.lower():
            return "🔍 **Сравнительный анализ:**\n\n"
        elif 'топ' in user_query.lower():
            return "🏆 **Топ показателей:**\n\n"
        elif 'динамик' in user_query.lower() or 'тренд' in user_query.lower():
            return "📈 **Анализ динамики:**\n\n"
        
        return ""
    
    def _enhance_calculation(self, answer: str, parameters: Dict, raw_answer: str) -> str:
        """Обогащает ответы с расчетами"""
        metric = parameters.get('metric', '')
        filters = parameters.get('filters', {})
        
        # Извлекаем числовое значение из ответа
        number_match = re.search(r'(\d[\d\s]+)', raw_answer)
        if not number_match:
            return answer
        
        value_str = number_match.group(1).replace(' ', '')
        try:
            value = float(value_str)
        except:
            return answer
        
        insights = []
        
        # Добавляем контекст в зависимости от метрики
        if metric == 'headcount':
            company_total = self._get_company_total()
            if company_total and filters:
                percentage = (value / company_total) * 100
                insights.append(f"📊 Это составляет **{percentage:.1f}%** от общей численности компании ({company_total:,.0f} чел.)".replace(',', ' '))
            
            # Анализ размера
            if value > 1000:
                insights.append("💼 Крупное подразделение с высокой организационной сложностью")
            elif value > 500:
                insights.append("🏢 Среднее подразделение со стабильной структурой")
            elif value > 100:
                insights.append("👥 Небольшое подразделение с гибкой структурой")
            else:
                insights.append("🔸 Компактная команда")
        
        elif metric == 'turnover_rate':
            if value > 15:
                insights.append("⚠️ **Высокий уровень текучести** - требуется срочное внимание!")
                insights.append("💡 Рекомендация: провести exit-интервью и анализ причин увольнений")
            elif value > 10:
                insights.append("⚡ **Повышенная текучесть** - рекомендуется мониторинг")
                insights.append("💡 Рекомендация: усилить программы удержания персонала")
            elif value > 5:
                insights.append("✅ **Умеренная текучесть** - в пределах нормы")
            else:
                insights.append("🌟 **Низкая текучесть** - отличный показатель!")
        
        elif metric == 'average_experience':
            if value < 6:
                insights.append("🆕 Преобладают новички - команда требует усиленного онбординга")
            elif value < 12:
                insights.append("📚 Младшая команда - фокус на развитие и обучение")
            elif value < 36:
                insights.append("💪 Опытная команда - сбалансированный состав")
            else:
                insights.append("🎓 Очень опытная команда - высокая экспертиза")
        
        elif metric == 'average_age':
            if value < 30:
                insights.append("🚀 Молодая динамичная команда")
            elif value < 40:
                insights.append("⚖️ Сбалансированный возрастной состав")
            else:
                insights.append("🎯 Опытная зрелая команда")
        
        elif metric == 'full_time_ratio':
            if value > 80:
                insights.append("✅ Высокая доля полных ставок - стабильная занятость")
            elif value > 50:
                insights.append("📊 Умеренная доля полных ставок")
            else:
                insights.append("⚠️ Низкая доля полных ставок - много частичной занятости")
        
        if insights:
            answer += "\n\n" + "\n".join(insights)
        
        return answer
    
    def _enhance_comparison(self, answer: str, parameters: Dict, raw_answer: str) -> str:
        """Обогащает сравнительные ответы"""
        metric = parameters.get('metric', '')
        dimension = parameters.get('dimension', '')
        
        insights = []
        
        # Извлекаем топ-3 значения из ответа
        lines = raw_answer.split('\n')
        values = []
        for line in lines:
            match = re.search(r':\s*(\d+\.?\d*)\s*%?', line)
            if match:
                values.append(float(match.group(1)))
        
        if len(values) >= 3:
            highest = values[0]
            lowest = values[-1]
            
            if highest > 0 and lowest > 0:
                diff_percent = ((highest - lowest) / lowest) * 100
                
                insights.append(f"\n📈 **Аналитика:**")
                insights.append(f"• Разброс показателей: {diff_percent:.1f}%")
                
                if metric == 'turnover_rate' and highest > 10:
                    insights.append(f"• ⚠️ Критический разрыв в текучести - требуется выравнивание")
                elif metric == 'headcount':
                    insights.append(f"• 📊 Значительная разница в размерах подразделений")
        
        if insights:
            answer += "\n" + "\n".join(insights)
        
        return answer
    
    def _enhance_statistics(self, answer: str, parameters: Dict, raw_answer: str) -> str:
        """Обогащает статистические ответы"""
        column = parameters.get('column', '')
        
        insights = []
        
        if column == 'sex':
            # Анализ гендерного баланса
            female_match = re.search(r'Женщины:\s*(\d+)', raw_answer)
            male_match = re.search(r'Мужчины:\s*(\d+)', raw_answer)
            
            if female_match and male_match:
                female = int(female_match.group(1))
                male = int(male_match.group(1))
                total = female + male
                
                female_percent = (female / total) * 100
                male_percent = (male / total) * 100
                
                insights.append(f"\n📊 **Гендерный баланс:**")
                insights.append(f"• Женщины: {female_percent:.1f}%")
                insights.append(f"• Мужчины: {male_percent:.1f}%")
                
                if abs(female_percent - 50) < 10:
                    insights.append("✅ Хороший гендерный баланс")
                else:
                    insights.append("⚖️ Присутствует гендерный дисбаланс")
        
        elif column == 'age_category':
            insights.append("\n💡 **Insight:** Анализ возрастной структуры помогает планировать:")
            insights.append("• Программы развития и обучения")
            insights.append("• Политику компенсаций и льгот")
            insights.append("• Стратегию преемственности")
        
        elif column == 'experience_category':
            insights.append("\n💡 **Insight:** Распределение по опыту показывает:")
            insights.append("• Потребность в наставничестве")
            insights.append("• Риски потери знаний")
            insights.append("• Баланс между новичками и экспертами")
        
        if insights:
            answer += "\n" + "\n".join(insights)
        
        return answer
    
    def _enhance_time_series(self, answer: str, parameters: Dict, raw_answer: str) -> str:
        """Обогащает временные ряды"""
        metric = parameters.get('metric', '')
        
        # Извлекаем значения из временного ряда
        values = []
        lines = raw_answer.split('\n')
        for line in lines:
            match = re.search(r':\s*(\d+)', line)
            if match:
                values.append(int(match.group(1)))
        
        if len(values) >= 2:
            insights = []
            
            # Расчет тренда
            first = values[0]
            last = values[-1]
            change = last - first
            change_percent = (change / first * 100) if first > 0 else 0
            
            insights.append(f"\n📈 **Анализ тренда:**")
            
            if change > 0:
                insights.append(f"• 📈 Рост: +{change} ({change_percent:+.1f}%)")
                if metric == 'total_hired':
                    insights.append("✅ Позитивная динамика наймов")
                elif metric == 'total_fired':
                    insights.append("⚠️ Увеличение увольнений - требует внимания")
            elif change < 0:
                insights.append(f"• 📉 Снижение: {change} ({change_percent:.1f}%)")
                if metric == 'total_hired':
                    insights.append("⚠️ Снижение интенсивности найма")
                elif metric == 'total_fired':
                    insights.append("✅ Позитивное снижение увольнений")
            else:
                insights.append("• ➡️ Стабильные показатели")
            
            if insights:
                answer += "\n" + "\n".join(insights)
        
        return answer
    
    def _add_helpful_footer(self, answer: str, action: str, parameters: Dict) -> str:
        """Добавляет полезные подсказки в конце ответа"""
        footer_hints = {
            'calculate': [
                "\n💡 **Что еще можно узнать:**",
                "• Сравните с другими сервисами",
                "• Посмотрите динамику по месяцам",
                "• Проанализируйте демографию"
            ],
            'compare': [
                "\n💡 **Дополнительный анализ:**",
                "• Углубитесь в детали лидеров",
                "• Изучите причины отставания",
                "• Проверьте тренды изменений"
            ],
            'get_stats': [
                "\n💡 **Следующие шаги:**",
                "• Проанализируйте каждую категорию отдельно",
                "• Сравните с прошлыми периодами",
                "• Выявите аномалии"
            ]
        }
        
        hints = footer_hints.get(action, [])
        if hints and len(answer) < 1000:  # Не добавляем для длинных ответов
            return answer + "\n" + "\n".join(hints)
        
        return answer
    
    def _get_company_total(self) -> Optional[int]:
        """Получает общую численность компании (с кешированием)"""
        if self._company_stats_cache is None:
            try:
                query = """
                SELECT COUNT(*) as total 
                FROM hr_data_clean 
                WHERE report_date = '2025-08-31' 
                AND fire_from_company = '1970-01-01'
                """
                result = self.db.execute_query(query)
                self._company_stats_cache = result['total'].iloc[0] if len(result) > 0 else None
            except:
                return None
        
        return self._company_stats_cache
    
    def add_emoji_indicators(self, answer: str) -> str:
        """Добавляет эмодзи-индикаторы для лучшей читаемости"""
        # Замена текстовых маркеров на эмодзи
        emoji_map = {
            'Высок': '🔴',
            'Средн': '🟡',
            'Низк': '🟢',
            'Критич': '🚨',
            'Отлично': '🌟',
            'Хорошо': '✅',
            'Внимание': '⚠️',
            'Проблема': '❗'
        }
        
        for text, emoji in emoji_map.items():
            if text in answer and emoji not in answer:
                answer = answer.replace(text, f"{emoji} {text}")
        
        return answer



