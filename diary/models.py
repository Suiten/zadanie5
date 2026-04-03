from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse
from django.conf import settings
import os # For checking file existence

class Travel(models.Model):
    """
    Модель для хранения информации о путешествии.
    """
    RATING_CHOICES = [
        (1, '1 - Ужасно'),
        (2, '2 - Плохо'),
        (3, '3 - Удовлетворительно'),
        (4, '4 - Хорошо'),
        (5, '5 - Отлично'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='travels', verbose_name="Пользователь")
    title = models.CharField(max_length=200, verbose_name="Название путешествия")
    description = models.TextField(verbose_name="Описание")
    location = models.CharField(max_length=255, verbose_name="Местоположение (город, страна или адрес)")
    cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name="Стоимость путешествия")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")

    mobility_rating = models.IntegerField(
        choices=RATING_CHOICES, 
        null=True, blank=True, 
        verbose_name="Оценка удобства передвижения"
    )
    safety_rating = models.IntegerField(
        choices=RATING_CHOICES, 
        null=True, blank=True, 
        verbose_name="Оценка безопасности"
    )
    # Add more ratings here if needed following the same pattern

    class Meta:
        verbose_name = "Путешествие"
        verbose_name_plural = "Путешествия"
        ordering = ['-created_at']

    def __str__(self) -> str:
        return str(self.title)

    def get_absolute_url(self) -> str:
        """Возвращает URL для доступа к конкретному экземпляру путешествия."""
        return reverse('travel_detail', kwargs={'pk': self.pk})


class TravelImage(models.Model):
    """
    Модель для хранения изображений, связанных с путешествием.
    """
    travel = models.ForeignKey(Travel, on_delete=models.CASCADE, related_name='images', verbose_name="Путешествие")
    image = models.ImageField(upload_to='travel_images/', verbose_name="Изображение")
    caption = models.CharField(max_length=255, blank=True, null=True, verbose_name="Подпись к изображению")
    uploaded_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата загрузки")

    class Meta:
        verbose_name = "Изображение путешествия"
        verbose_name_plural = "Изображения путешествий"
        ordering = ['-uploaded_at']

    def __str__(self) -> str:
        return f"Изображение для {self.travel.title}" if self.travel else "Изображение без путешествия"

    def get_display_url(self) -> str:
        """
        Возвращает URL изображения или URL плейсхолдера, если файл не существует.
        """
        try:
            if self.image and hasattr(self.image, 'url') and self.image.storage.exists(self.image.name):
                return self.image.url
        except Exception:
            # If any error occurs (e.g., storage not available, file missing), return placeholder
            pass # Fall through to placeholder
        
        # You can customize the placeholder size and text
        # e.g., https://placehold.co/600x400/EEE/31343C?text=Фото+нет
        return f"https://placehold.co/400x300/E0E0E0/757575?text=Фото+недоступно&font=roboto"
