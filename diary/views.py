from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy, reverse
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.views import LoginView as DjangoLoginView, LogoutView as DjangoLogoutView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import HttpResponseForbidden
from django.db import transaction # For atomic operations with formsets

from .models import Travel, TravelImage
from .forms import UserCreationForm, TravelForm, TravelImageFormSet

class SignUpView(CreateView):
    """Представление для регистрации нового пользователя."""
    form_class = UserCreationForm
    success_url = reverse_lazy('login')
    template_name = 'registration/signup.html'

    def form_valid(self, form: UserCreationForm) -> render:
        messages.success(self.request, "Регистрация прошла успешно! Теперь вы можете войти.")
        return super().form_valid(form)

class LoginView(DjangoLoginView):
    """Представление для входа пользователя в систему."""
    template_name = 'registration/login.html'
    redirect_authenticated_user = True # Если пользователь уже вошел, перенаправить его

    def get_success_url(self) -> str:
        messages.success(self.request, "Вход выполнен успешно!")
        return reverse_lazy('user_travels') # Или любая другая страница по умолчанию

class LogoutView(LoginRequiredMixin, DjangoLogoutView):
    """Представление для выхода пользователя из системы."""
    def get_next_page(self) -> str:
        messages.success(self.request, "Вы успешно вышли из системы.")
        return reverse_lazy('travel_list')


class TravelListView(ListView):
    """Представление для отображения списка всех путешествий (публичных)."""
    model = Travel
    template_name = 'diary/travel_list.html'
    context_object_name = 'travels'
    paginate_by = 10 # По сколько путешествий выводить на страницу

class UserTravelListView(LoginRequiredMixin, ListView):
    """Представление для отображения списка путешествий текущего пользователя."""
    model = Travel
    template_name = 'diary/user_travels.html'
    context_object_name = 'travels'
    paginate_by = 10

    def get_queryset(self):
        return Travel.objects.filter(user=self.request.user).order_by('-created_at')

class TravelDetailView(DetailView):
    """Представление для детального отображения одного путешествия."""
    model = Travel
    template_name = 'diary/travel_detail.html'
    context_object_name = 'travel'

    def get_context_data(self, **kwargs) -> dict:
        context = super().get_context_data(**kwargs)
        context['images'] = self.object.images.all()
        return context

class TravelCreateView(LoginRequiredMixin, CreateView):
    """Представление для создания новой записи о путешествии."""
    model = Travel
    form_class = TravelForm
    template_name = 'diary/travel_form.html'
    # success_url = reverse_lazy('user_travels') # Определим в form_valid

    def get_context_data(self, **kwargs) -> dict:
        data = super().get_context_data(**kwargs)
        if self.request.POST:
            data['image_formset'] = TravelImageFormSet(self.request.POST, self.request.FILES, prefix='images')
        else:
            data['image_formset'] = TravelImageFormSet(prefix='images')
        data['form_title'] = "Добавить новое путешествие"
        data['button_text'] = "Сохранить путешествие"
        return data

    def form_valid(self, form: TravelForm):
        context = self.get_context_data()
        image_formset = context['image_formset']
        with transaction.atomic():
            form.instance.user = self.request.user
            self.object = form.save()
            if image_formset.is_valid():
                image_formset.instance = self.object
                image_formset.save()
            else:
                # Если формсет не валиден, можно здесь обработать ошибки
                # или просто позволить странице перерендериться с ошибками формсета
                return self.form_invalid(form)
        messages.success(self.request, "Путешествие успешно создано!")
        return redirect(self.object.get_absolute_url())


class TravelUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """Представление для редактирования существующей записи о путешествии."""
    model = Travel
    form_class = TravelForm
    template_name = 'diary/travel_form.html'
    # success_url будет определен в get_success_url

    def test_func(self) -> bool:
        travel = self.get_object()
        return self.request.user == travel.user
    
    def handle_no_permission(self) -> HttpResponseForbidden:
        messages.error(self.request, "У вас нет прав для редактирования этой записи.")
        # Вместо 403 можно перенаправить на другую страницу
        if self.request.user.is_authenticated:
            return redirect('user_travels') 
        return redirect('login')

    def get_context_data(self, **kwargs) -> dict:
        data = super().get_context_data(**kwargs)
        if self.request.POST:
            data['image_formset'] = TravelImageFormSet(self.request.POST, self.request.FILES, instance=self.object, prefix='images')
        else:
            data['image_formset'] = TravelImageFormSet(instance=self.object, prefix='images')
        data['form_title'] = f"Редактировать: {self.object.title}"
        data['button_text'] = "Сохранить изменения"
        return data

    def form_valid(self, form: TravelForm):
        context = self.get_context_data()
        image_formset = context['image_formset']
        with transaction.atomic():
            self.object = form.save()
            if image_formset.is_valid():
                image_formset.save()
            else:
                return self.form_invalid(form) 
        messages.success(self.request, "Путешествие успешно обновлено!")
        return redirect(self.object.get_absolute_url())

    def get_success_url(self) -> str:
        return self.object.get_absolute_url()


class TravelDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """Представление для удаления записи о путешествии."""
    model = Travel
    template_name = 'diary/travel_confirm_delete.html'
    success_url = reverse_lazy('user_travels')
    context_object_name = 'travel'

    def test_func(self) -> bool:
        travel = self.get_object()
        return self.request.user == travel.user

    def handle_no_permission(self) -> HttpResponseForbidden:
        messages.error(self.request, "У вас нет прав для удаления этой записи.")
        if self.request.user.is_authenticated:
            return redirect('user_travels') 
        return redirect('login')

    def form_valid(self, form):
        messages.success(self.request, f"Путешествие '{self.object.title}' было успешно удалено.")
        return super().form_valid(form)
