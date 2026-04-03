from django.contrib import admin
from .models import Travel, TravelImage

class TravelImageInline(admin.TabularInline):
    """
    Позволяет редактировать изображения прямо на странице редактирования путешествия в админке.
    """
    model = TravelImage
    extra = 1 # Количество пустых форм для добавления новых изображений
    readonly_fields = ('uploaded_at',)

@admin.register(Travel)
class TravelAdmin(admin.ModelAdmin):
    """
    Конфигурация для модели Travel в админ-панели.
    """
    list_display = ('title', 'user', 'location', 'cost', 'mobility_rating', 'safety_rating', 'created_at', 'updated_at')
    list_filter = ('user', 'created_at', 'location', 'mobility_rating', 'safety_rating')
    search_fields = ('title', 'description', 'location', 'user__username')
    date_hierarchy = 'created_at'
    inlines = [TravelImageInline] # Включаем инлайн для изображений
    fieldsets = (
        (None, {
            'fields': ('user', 'title', 'description', 'location', 'cost')
        }),
        ('Оценки', {
            'fields': ('mobility_rating', 'safety_rating')
        }),
        ('Даты', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ('created_at', 'updated_at')

@admin.register(TravelImage)
class TravelImageAdmin(admin.ModelAdmin):
    """
    Конфигурация для модели TravelImage в админ-панели.
    """
    list_display = ('__str__', 'travel', 'caption', 'uploaded_at')
    list_filter = ('travel__user', 'uploaded_at')
    search_fields = ('caption', 'travel__title')
    readonly_fields = ('uploaded_at',)

    def get_queryset(self, request):
        # Оптимизация для загрузки связанных данных
        return super().get_queryset(request).select_related('travel', 'travel__user')
