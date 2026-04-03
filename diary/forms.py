from django import forms
from django.contrib.auth.forms import UserCreationForm as DjangoUserCreationForm
from django.contrib.auth.models import User
from .models import Travel, TravelImage

class UserCreationForm(DjangoUserCreationForm):
    """
    Кастомная форма для регистрации пользователя, чтобы можно было добавить поля,
    например, email, если потребуется, или изменить поведение.
    Пока что полностью наследует стандартную.
    """
    class Meta(DjangoUserCreationForm.Meta):
        model = User
        fields = ('username', 'email') # Добавляем email в форму регистрации

class TravelForm(forms.ModelForm):
    """
    Форма для создания и редактирования путешествий.
    """
    class Meta:
        model = Travel
        fields = ['title', 'description', 'location', 'cost', 'mobility_rating', 'safety_rating']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Название вашего путешествия'}),
            'description': forms.Textarea(attrs={'rows': 5, 'placeholder': 'Опишите ваше путешествие'}),
            'location': forms.TextInput(attrs={'placeholder': 'Город, Страна'}),
            'cost': forms.NumberInput(attrs={'placeholder': 'Примерная стоимость'}),
            'mobility_rating': forms.Select(),
            'safety_rating': forms.Select(),
        }
        labels = {
            'title': 'Название',
            'description': 'Описание',
            'location': 'Местоположение',
            'cost': 'Стоимость',
            'mobility_rating': 'Удобство передвижения (1-5)',
            'safety_rating': 'Безопасность (1-5)',
        }

class TravelImageForm(forms.ModelForm):
    """
    Форма для загрузки одного изображения.
    """
    class Meta:
        model = TravelImage
        fields = ['image', 'caption']
        widgets = {
            'image': forms.ClearableFileInput(),
            'caption': forms.TextInput(attrs={'placeholder': 'Подпись к фото (необязательно)'}),
        }
        labels = {
            'image': 'Фотография',
            'caption': 'Подпись',
        }

# Для загрузки нескольких изображений будем использовать формсет
TravelImageFormSet = forms.inlineformset_factory(
    Travel, 
    TravelImage, 
    form=TravelImageForm, 
    extra=3, # Количество дополнительных пустых форм для загрузки изображений
    can_delete=True, # Разрешить удаление существующих изображений
    # min_num=0, # Минимальное количество форм (можно 0, если фото не обязательны)
    # validate_min=False,
) 