document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('contactForm');
    const resultDiv = document.getElementById('resultMessage');
    const submitBtn = document.getElementById('submitBtn');

    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        // Собираем данные формы
        const formData = new FormData(form);
        const data = {
            name: formData.get('name'),
            phone: formData.get('phone'),
            email: formData.get('email'),
            comment: formData.get('comment')
        };

        // Блокируем кнопку на время запроса
        submitBtn.disabled = true;
        submitBtn.textContent = 'Отправка...';
        resultDiv.classList.add('hidden');

        try {
            const response = await fetch('/api/v1/contact', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(data)
            });

            const result = await response.json();

            if (response.ok) {
                // Успех
                resultDiv.className = 'success';
                let message = result.message || 'Ваше обращение отправлено!';
                if (result.analysis) {
                    const sentimentMap = {
                        'positive': '😊 позитивная',
                        'neutral': '😐 нейтральная',
                        'negative': '😞 негативная'
                    };
                    const categoryMap = {
                        'question': 'вопрос',
                        'complaint': 'жалоба',
                        'suggestion': 'предложение',
                        'other': 'другое'
                    };
                    const sentiment = sentimentMap[result.analysis.sentiment] || result.analysis.sentiment;
                    const category = categoryMap[result.analysis.category] || result.analysis.category;
                    message += `<br><small>AI-анализ: тональность <strong>${sentiment}</strong>, тип: <strong>${category}</strong></small>`;
                }
                resultDiv.innerHTML = message;
                form.reset(); // очищаем форму
            } else {
                // Ошибка от сервера
                resultDiv.className = 'error';
                const errorMsg = result.detail || 'Произошла ошибка. Попробуйте позже.';
                if (result.errors) {
                    const fieldErrors = result.errors.map(e => `${e.field}: ${e.message}`).join('<br>');
                    resultDiv.innerHTML = `${errorMsg}<br><small>${fieldErrors}</small>`;
                } else {
                    resultDiv.innerHTML = errorMsg;
                }
            }
        } catch (error) {
            // Сетевая ошибка (сервер не доступен)
            resultDiv.className = 'error';
            resultDiv.innerHTML = 'Не удалось соединиться с сервером. Проверьте соединение.';
            console.error('Fetch error:', error);
        } finally {
            submitBtn.disabled = false;
            submitBtn.textContent = 'Отправить';
            resultDiv.classList.remove('hidden');
        }
    });
});